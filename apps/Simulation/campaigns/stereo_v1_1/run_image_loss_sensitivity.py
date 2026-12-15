#!/usr/bin/env python3
"""Paired fresh-Huber-versus-squared sensitivity on frozen raw39 inputs.

The fresh raw39 route consumes Huber fits frozen under RUN_ROOT/analysis/primary
and the matching explicit detector-source manifest built from the replay freeze.
The legacy route remains available with --campaign-root/--analysis-root and its
own detector manifest. Neither route reruns detection, sensor generation,
training, or Simulation. Results belong to --output-root.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import csv
import hashlib
import json
import math
import os
import platform
import sys
import time
from pathlib import Path

# Avoid BLAS oversubscription when several independent calibration groups run.
for _name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_name] = "1"

SIM_ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN_ROOT = SIM_ROOT / "recordings/stereo_v1_1/paper1_v1_2_001"
ANALYSIS_ROOT = CAMPAIGN_ROOT / "analysis_versions/analysis_9cfd7c6cd10b"
OUTPUT_ROOT = SIM_ROOT / "outputs/paper_review_resolution_20261110/loss_sensitivity"
METHODS = ("A_rtk_independent", "B_rtk_joint", "C_no_drone_rtk_joint")
VARIANTS = ("RPY_IMU", "YAW_ONLY")
PATHS = ("P0", "P1", "P2", "P3", "P4")
REPETITIONS = (1, 2, 3, 4, 5)
MC_IDS = tuple(range(0, 100, 5))
SCOPE = "matched_200"

sys.path.insert(0, str(SIM_ROOT))

from campaigns.stereo_v1_1 import analyze_campaign as analysis  # noqa: E402
from campaigns.stereo_v1_1.analysis_inputs import (  # noqa: E402
    authoritative_gt_path,
    observation_directory as raw_observation_directory,
    require_separate_output,
    raw_source_slots,
)
from campaigns.stereo_v1_1.calibration_solver import solve_calibration  # noqa: E402
from campaigns.stereo_v1_1.gt_alignment import GroundTruthSeries  # noqa: E402


METHOD_CONTRACT = """# Paired image-loss sensitivity analysis

## Question and method

The fresh raw39 route compares the new raw39 primary's frozen component-wise
image Huber fits with ordinary squared image residuals. Before fitting squared
cases, it verifies the analysis contract and freeze, the fresh detector-source
manifest and every replay admission/output hash, Huber result checksums and
selected pair IDs, source conditions, and held-out V0 ground-truth policy. It
then holds the fresh camera and drone RTK/IMU realizations, initialization,
calibration pair IDs, and held-out V0 inputs fixed. The matrix uses five
calibration paths (P0-P4), five G0 repetitions (R01-R05), MC IDs 0,5,...,95,
methods A/B/C, and both RPY_IMU and YAW_ONLY variants: 3,000 paired cases.
The Huber baseline comes from the same fresh raw39 run and detector admission;
it never falls back to the legacy detector's Huber fits. Both arms are
evaluated on every synchronized, both-detected held-out V0 science pair using
the same frozen bag-derived GT views and existing stereo evaluator.

The legacy route remains available for its original frozen Huber source. It
requires its own manifest and does not supply a baseline to the fresh route.

This is a new loss-sensitivity analysis over the original G0 records. It is not
the recovered historical four-MC diagnostic in Supplementary Section S2 and
does not identify its missing MC IDs or selection rule.

## Criteria and reporting

Every planned case must be retained, including optimizer failures, rank
deficiency, nonfinite evaluation results, and large-error tails. Report fit
status/rank, held-out finite segment 3D RMSE, validity fraction, 2 m descriptive
attainment, and paired squared-minus-Huber differences. Attainment means
converged, validity >=0.99, and finite segment RMSE <=2 m; it is not a
pointwise guarantee. Monte Carlo draws are sensor realizations, not independent
flights. These descriptive paired outcomes do not establish that either loss
is universally superior.

## Coordinate contract

Image pairs are left/right optical RDF projections `[u,v]` in pixels. Camera
centers, drone RTK observations, latent points, and held-out position errors
use world ENU `[east,north,up]` in metres; covariances use the same axis order
in square metres. Attitude variables use the solver's optical roll,
pitch-correction, clockwise-from-North heading order in radians; angle
covariances use radians squared. The evaluator compares reconstructed ENU
positions with the recorded vehicle-reference-link truth in ENU. No coordinate
conversion or sensor-noise regeneration is part of the loss factor.

## Reproduction and fresh raw39 route

After raw39 replay and primary calibration have completed, build the explicit
fresh-detector source manifest from the replay freeze and per-attempt replay
admissions:

```bash
python3 -B campaigns/stereo_v1_1/run_image_loss_sensitivity.py \\
  --raw39-run-root <RUN_ROOT> --build-detector-source-manifest
```

Then run a bounded check or explicitly opt into all 3,000 squared fits. The
default manifest is `<RUN_ROOT>/analysis/detector_source_manifest.json`; output
may be placed at `outputs/reviewer_gate_runs/<RUN_ID>/supplemental/loss_sensitivity`.

```bash
python3 -B campaigns/stereo_v1_1/run_image_loss_sensitivity.py \\
  --raw39-run-root <RUN_ROOT> \\
  --detector-source-manifest <RUN_ROOT>/analysis/detector_source_manifest.json \\
  --output-root outputs/reviewer_gate_runs/<RUN_ID>/supplemental/loss_sensitivity \\
  --max-groups 1
```

Add `--run-full-mc20 --workers 4` only after review of the fresh preflight.
Raw39 held-out V0 evaluation uses all synchronized both-detected science pairs
and the frozen authoritative bag-derived GT views; it does not select a
matched_200 V0 subset.

## Legacy route and future detector reruns

From the Simulation directory, first package the detector observations using
their per-attempt `observation_summary.json` records and file hashes:

```bash
python3 -B campaigns/stereo_v1_1/run_image_loss_sensitivity.py \
  --campaign-root recordings/stereo_v1_1/paper1_v1_2_001 \
  --detector-observations-root recordings/stereo_v1_1/paper1_v1_2_001 \
  --output-root outputs/paper_review_resolution_20261110/loss_sensitivity \
  --build-detector-source-manifest
```

Then run the bounded smoke check (default one group) or explicitly opt into the
complete matrix by adding `--run-full-mc20 --workers 4`:

```bash
python3 -B campaigns/stereo_v1_1/run_image_loss_sensitivity.py \
  --campaign-root <CAMPAIGN_ROOT> --analysis-root <MATCHING_HUBER_ANALYSIS_ROOT> \
  --detector-observations-root <DETECTOR_OUTPUT_ROOT> \
  --detector-source-manifest <MANIFEST.json> \
  --output-root <OUTPUT_ROOT> --run-full-mc20 --workers 4
```

For a raw-only future capture campaign also pass `--ground-truth-root` pointing
to its verified bag-derived GT views. Every requested run/attempt, detector
summary, output observation file, and raw source image/pair index hash must
match the manifest before input selection. The selected 200 IDs must then
match the archived Huber case IDs. The runner resolves observation files only
from manifest locators under `--detector-observations-root`; it never falls
back to detections cached in the capture attempt. All result artifacts are
written under the declared output root.
"""


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _canonical_hash(value) -> str:
    data = json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _atomic_json(path: Path, payload) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True,
                         indent=2, allow_nan=False) + "\n"
    digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    if path.exists():
        if path.read_text(encoding="utf-8") != encoded:
            raise FileExistsError(f"refusing to replace different result: {path}")
        return digest
    temporary = path.with_name(path.name + f".tmp-{os.getpid()}")
    with temporary.open("x", encoding="utf-8") as stream:
        stream.write(encoded)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    return digest


def _atomic_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_text(encoding="utf-8") != text:
            raise FileExistsError(f"refusing to replace different artifact: {path}")
        return
    temporary = path.with_name(path.name + f".tmp-{os.getpid()}")
    with temporary.open("x", encoding="utf-8") as stream:
        stream.write(text)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def _replace_json(path: Path, payload) -> str:
    """Atomically replace a coordinator-owned summary or run-state record."""
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True,
                         indent=2, allow_nan=False) + "\n"
    digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    temporary = path.with_name(path.name + f".tmp-{os.getpid()}")
    with temporary.open("x", encoding="utf-8") as stream:
        stream.write(encoded)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    return digest


def _path_row(rows: list[dict], run_id: str) -> dict:
    found = [row for row in rows if row["run_id"] == run_id]
    if len(found) != 1:
        raise ValueError(f"expected one run slot for {run_id}; got {len(found)}")
    return found[0]


def _case_dir(analysis_root: Path, run_id: str, attempt_id: str, trial: int) -> Path:
    return (analysis_root / "derived" / run_id / attempt_id
            / f"trial_{trial:03d}" / "Y0" / SCOPE)


def _required_detector_runs() -> tuple[str, ...]:
    calibration = tuple(f"G0-{path}-R{rep:02d}" for path in PATHS for rep in REPETITIONS)
    validation = tuple(f"G0-V0-R{rep:02d}" for rep in REPETITIONS)
    return calibration + validation


def _build_detector_manifest(campaign_root: Path, detector_root: Path,
                             slots: list[dict],
                             required_run_ids: tuple[str, ...] | None = None) -> dict:
    """Bind one explicit detector-output root to raw source attempts and hashes."""
    slot_by_id = {row["run_id"]: row for row in slots}
    selected = {}
    common_detector = None
    required_files = ("observation_summary.json", "observations_left.jsonl",
                      "observations_right.jsonl", "paired_observations.jsonl")
    for run_id in (required_run_ids or _required_detector_runs()):
        slot = _path_row(slots, run_id)
        attempt_id = str(slot["attempts"][-1]["attempt_id"])
        raw_attempt = analysis._attempt_dir(campaign_root, slot)
        candidates = [detector_root / run_id / attempt_id,
                      detector_root / slot["attempts"][-1]["recording_path"]]
        directory = next((candidate.resolve() for candidate in candidates
                          if (candidate / "observation_summary.json").is_file()), None)
        if directory is None:
            raise FileNotFoundError(f"detector observation summary missing for {run_id}/{attempt_id}")
        if not directory.is_relative_to(detector_root.resolve()):
            raise ValueError(f"detector output escapes declared root: {directory}")
        summary_path = directory / "observation_summary.json"
        summary = _read_json(summary_path)
        if (summary.get("status") != "COMPLETE" or summary.get("run_id") != run_id
                or summary.get("attempt_id") != attempt_id):
            raise ValueError(f"detector summary identity/status mismatch: {summary_path}")
        detector_identity = {key: summary.get(key) for key in
                             ("model_sha256", "ultralytics_version", "pinned_ultralytics_version",
                              "confidence", "nms_iou", "inference_imgsz_px", "parameter_source")}
        if common_detector is None:
            common_detector = detector_identity
        elif detector_identity != common_detector:
            raise ValueError(f"detector settings differ inside selected run matrix: {run_id}")
        raw_image_hash = _sha256(raw_attempt / "image_index.jsonl")
        raw_pair_hash = _sha256(raw_attempt / "pair_index.jsonl")
        if summary.get("image_index_sha256") != raw_image_hash or summary.get("pair_index_sha256") != raw_pair_hash:
            raise ValueError(f"detector source-image/pair identity differs from raw attempt: {run_id}")
        file_hashes = {name: _sha256(directory / name) for name in required_files}
        selected[run_id] = {
            "attempt_id": attempt_id,
            "relative_observation_directory": str(directory.relative_to(detector_root.resolve())),
            "relative_raw_attempt_directory": str(raw_attempt.relative_to(campaign_root.resolve())),
            "source_image_index_sha256": raw_image_hash,
            "source_pair_index_sha256": raw_pair_hash,
            "files_sha256": file_hashes,
        }
    return {
        "schema_version": "stereo_v1_1_detector_source_manifest_v1",
        "source_id": "explicit-detector-observation-bundle",
        "source_campaign_status_sha256": _sha256(campaign_root / "run_status.json"),
        "observation_root_contract": "all relative_observation_directory values resolve only under --detector-observations-root",
        "detector": common_detector,
        "observation_files": list(required_files),
        "run_sources": selected,
    }


FRESH_MANIFEST_SCHEMA = "raw39_fresh_detector_source_manifest_v1"
FRESH_OBSERVATION_FILES = ("observation_summary.json", "observations_left.jsonl",
                           "observations_right.jsonl", "paired_observations.jsonl")


def _fresh_run_context(run_root: Path) -> dict:
    """Resolve one raw39 run and its contract-owned input roots."""
    run_root = Path(run_root).resolve()
    analysis_base = next((path for path in (run_root / "analysis", run_root)
                          if (path / "analysis_contract.json").is_file()), None)
    if analysis_base is None:
        raise FileNotFoundError(f"raw39 analysis_contract.json missing under {run_root}")
    contract_path = analysis_base / "analysis_contract.json"
    contract = _read_json(contract_path)
    primary_root = next((path for path in
                         (analysis_base / "primary", analysis_base / "analysis" / "primary")
                         if path.is_dir()), None)
    if primary_root is None:
        raise FileNotFoundError(f"raw39 primary results missing under {analysis_base}")
    replay_freeze_path = next((path for path in
                               (analysis_base / "replay_input_freeze.json",
                                run_root / "replay_input_freeze.json")
                               if path.is_file()), None)
    if replay_freeze_path is None:
        raise FileNotFoundError(f"raw39 replay_input_freeze.json missing under {run_root}")
    if contract.get("schema_version") != "raw39_supplemental_primary_contract_v1":
        raise ValueError("raw39 analysis contract has an unsupported schema")
    if (contract.get("purpose") != "supplemental_validation_only"
            or contract.get("replace_paper_primary_results") is not False):
        raise ValueError("raw39 contract is not a supplemental analysis")
    roots = {}
    for name, key in (("raw_root", "input_root_from_output_root"),
                      ("observations_root", "observations_root_from_output_root"),
                      ("gt_root", "ground_truth_root_from_output_root"),
                      ("gt_manifest_path", "ground_truth_manifest_from_output_root"),
                      ("protocol_path", "protocol_path_from_output_root")):
        value = contract.get(key)
        if not value:
            raise ValueError(f"raw39 contract does not declare {key}")
        roots[name] = (analysis_base / value).resolve()
    if not roots["observations_root"].is_dir():
        raise FileNotFoundError("raw39 replay observations root is missing")
    if not roots["gt_root"].is_dir() or not roots["gt_manifest_path"].is_file():
        raise FileNotFoundError("raw39 authoritative held-out GT views are missing")
    if not roots["protocol_path"].is_file() or not roots["raw_root"].is_dir():
        raise FileNotFoundError("raw39 raw source or frozen protocol is missing")
    return {"run_root": run_root, "analysis_base": analysis_base,
            "primary_root": primary_root, "contract_path": contract_path,
            "contract": contract, "replay_freeze_path": replay_freeze_path,
            "replay_freeze": _read_json(replay_freeze_path), **roots}


def _fresh_detector_manifest_payload(context: dict) -> dict:
    """Bind every replay output to the replay freeze and raw source attempt."""
    from campaigns.stereo_v1_1.analysis_inputs import read as read_raw_json

    raw_root, observations_root = context["raw_root"], context["observations_root"]
    freeze, contract = context["replay_freeze"], context["contract"]
    replay_sha = _sha256(context["replay_freeze_path"])
    frozen_raw_locator = freeze.get("raw_root_from_analysis_root")
    if (frozen_raw_locator is not None
            and (context["replay_freeze_path"].parent / frozen_raw_locator).resolve() != raw_root):
        raise ValueError("raw39 replay freeze points to a different raw campaign root")
    if (freeze.get("schema_version") != "raw39_supplemental_replay_input_freeze_v1"
            or freeze.get("purpose") != "supplemental_validation_only"
            or freeze.get("replace_paper_primary_results") is not False
            or freeze.get("analysis_status") != "NOT_RUN"
            or freeze.get("v0_position_errors_read") is not False
            or freeze.get("old_analysis_results_reused_as_new") is not False):
        raise ValueError("fresh manifest requires an unreused supplemental replay freeze")
    status_sha = _sha256(raw_root / "run_status.json")
    if status_sha != freeze.get("source_campaign_status_sha256"):
        raise ValueError("raw39 campaign status differs from replay freeze")
    _, slots = raw_source_slots(raw_root, fresh_qc=False)
    slot_by_id = {row["run_id"]: row for row in slots}
    selected = freeze.get("selected_runs") or []
    if len(selected) != 39 or len({row.get("run_id") for row in selected}) != 39:
        raise ValueError("fresh detector manifest requires exactly 39 replay-frozen attempts")
    frozen_detector = freeze.get("detector") or {}
    if not frozen_detector.get("model_sha256") or not frozen_detector.get("ultralytics_version"):
        raise ValueError("raw39 replay freeze lacks detector identity")
    common_detector, run_sources = None, {}
    for frozen in selected:
        run_id, attempt_id = str(frozen["run_id"]), str(frozen["attempt_id"])
        slot = slot_by_id.get(run_id)
        if slot is None or str(slot["attempts"][-1]["attempt_id"]) != attempt_id:
            raise ValueError(f"replay-frozen attempt differs from raw source slot: {run_id}")
        if frozen.get("recording_path") != slot["attempts"][-1]["recording_path"]:
            raise ValueError(f"replay-frozen source locator differs: {run_id}")
        raw_attempt = (raw_root / frozen["recording_path"]).resolve()
        directory = (observations_root / run_id / attempt_id).resolve()
        if not raw_attempt.is_relative_to(raw_root) or not directory.is_relative_to(observations_root):
            raise ValueError(f"fresh raw/detector locator escapes its owner: {run_id}")
        for name, expected in (frozen.get("source_sha256") or {}).items():
            path = raw_attempt / name
            if not path.is_file() or _sha256(path) != expected:
                raise ValueError(f"raw source hash differs from replay freeze: {run_id}/{name}")
        admission_path = directory / "replay_admission.json"
        admission = read_raw_json(admission_path)
        if (admission.get("status") != "REPLAY_COMPLETE_NO_INFERENCE_ERRORS"
                or admission.get("run_id") != run_id or admission.get("attempt_id") != attempt_id
                or admission.get("input_freeze_sha256") != replay_sha
                or admission.get("source_sha256") != frozen.get("source_sha256")
                or admission.get("detector") != frozen_detector):
            raise ValueError(f"fresh replay admission differs from source freeze: {run_id}")
        output_hashes = admission.get("output_sha256") or {}
        if set(output_hashes) != set(FRESH_OBSERVATION_FILES):
            raise ValueError(f"fresh replay output inventory differs: {run_id}")
        if any(not (directory / name).is_file()
               or _sha256(directory / name) != output_hashes[name]
               for name in FRESH_OBSERVATION_FILES):
            raise ValueError(f"fresh replay output hash differs from admission: {run_id}")
        summary = _read_json(directory / "observation_summary.json")
        detector = {key: summary.get(key) for key in
                    ("model_sha256", "ultralytics_version", "pinned_ultralytics_version",
                     "confidence", "nms_iou", "inference_imgsz_px", "requested_target_hz")}
        expected_settings = {"model_sha256": frozen_detector.get("model_sha256"),
                             "ultralytics_version": frozen_detector.get("ultralytics_version"),
                             "confidence": frozen_detector.get("confidence"),
                             "nms_iou": frozen_detector.get("nms_iou"),
                             "inference_imgsz_px": frozen_detector.get("imgsz"),
                             "requested_target_hz": frozen_detector.get("target_hz")}
        if (summary.get("status") != "COMPLETE" or summary.get("run_id") != run_id
                or summary.get("attempt_id") != attempt_id
                or summary.get("pinned_ultralytics_version") != summary.get("ultralytics_version")
                or any(detector.get(key) != value for key, value in expected_settings.items())):
            raise ValueError(f"fresh observation summary differs from replay settings: {run_id}")
        image_sha = _sha256(raw_attempt / "image_index.jsonl")
        pair_sha = _sha256(raw_attempt / "pair_index.jsonl")
        if (summary.get("image_index_sha256") != image_sha
                or summary.get("pair_index_sha256") != pair_sha
                or frozen.get("source_sha256", {}).get("image_index.jsonl") != image_sha
                or frozen.get("source_sha256", {}).get("pair_index.jsonl") != pair_sha):
            raise ValueError(f"fresh detector source image/pair hashes differ: {run_id}")
        if common_detector is None:
            common_detector = detector
        elif detector != common_detector:
            raise ValueError(f"fresh detector settings differ across attempts: {run_id}")
        run_sources[run_id] = {
            "attempt_id": attempt_id,
            "relative_observation_directory": str(directory.relative_to(observations_root)),
            "relative_raw_attempt_directory": str(raw_attempt.relative_to(raw_root)),
            "source_attempt_checksums_sha256": frozen["source_sha256"].get("checksums.sha256"),
            "source_image_index_sha256": image_sha, "source_pair_index_sha256": pair_sha,
            "replay_admission_sha256": _sha256(admission_path),
            "replay_output_sha256": dict(sorted(output_hashes.items())),
            "files_sha256": {name: output_hashes[name] for name in FRESH_OBSERVATION_FILES},
        }
    return {"schema_version": FRESH_MANIFEST_SCHEMA,
            "source_id": "raw39-replay-admitted-fresh-detector",
            "analysis_id": contract.get("analysis_id"),
            "analysis_contract_sha256": _sha256(context["contract_path"]),
            "replay_input_freeze_sha256": replay_sha,
            "source_campaign_status_sha256": status_sha,
            "observations_root_contract": "all relative_observation_directory values resolve only under analysis_contract.observations_root_from_output_root",
            "detector": common_detector,
            "observation_files": list(FRESH_OBSERVATION_FILES), "run_sources": run_sources}


def _build_fresh_detector_manifest(run_root: Path, target: Path | None = None) -> tuple[Path, dict]:
    context = _fresh_run_context(run_root)
    manifest = _fresh_detector_manifest_payload(context)
    target = (Path(target).resolve() if target is not None else
              (context["run_root"] / "analysis" / "detector_source_manifest.json").resolve())
    if not target.is_relative_to(context["run_root"]):
        raise ValueError("fresh detector manifest must be written under --raw39-run-root")
    _atomic_json(target, manifest)
    return target, manifest


def _validate_fresh_detector_manifest(context: dict, manifest_path: Path,
                                      required_run_ids: tuple[str, ...] | None = None) -> tuple[dict, dict[str, Path]]:
    from campaigns.stereo_v1_1.analysis_inputs import read as read_raw_json

    manifest = _read_json(Path(manifest_path).resolve())
    if manifest.get("schema_version") != FRESH_MANIFEST_SCHEMA:
        raise ValueError("fresh raw39 route requires a raw39 replay-admitted detector manifest")
    if (manifest.get("source_id") != "raw39-replay-admitted-fresh-detector"
            or set(manifest.get("observation_files", [])) != set(FRESH_OBSERVATION_FILES)):
        raise ValueError("fresh detector manifest identity/file inventory is unsupported")
    if (manifest.get("analysis_id") != context["contract"].get("analysis_id")
            or manifest.get("analysis_contract_sha256") != _sha256(context["contract_path"])
            or manifest.get("replay_input_freeze_sha256") != _sha256(context["replay_freeze_path"])
            or manifest.get("source_campaign_status_sha256") != _sha256(context["raw_root"] / "run_status.json")):
        raise ValueError("fresh detector manifest does not match this raw39 analysis/replay freeze")
    if manifest.get("observations_root_contract") != "all relative_observation_directory values resolve only under analysis_contract.observations_root_from_output_root":
        raise ValueError("fresh detector manifest lacks its explicit observation-root contract")
    expected = _fresh_detector_manifest_payload(context)
    if manifest.get("detector") != expected["detector"]:
        raise ValueError("fresh detector identity/settings differ from replay freeze")
    frozen = {row["run_id"]: row for row in context["replay_freeze"].get("selected_runs", [])}
    _, slots = raw_source_slots(context["raw_root"], fresh_qc=False)
    slot_ids = {row["run_id"]: row for row in slots}
    run_sources = manifest.get("run_sources") or {}
    if set(run_sources) != set(frozen):
        raise ValueError("fresh detector manifest attempt census differs from replay freeze")
    requested = required_run_ids or tuple(sorted(frozen))
    selected_dirs = {}
    for run_id in requested:
        source, entry = frozen.get(run_id), run_sources.get(run_id)
        if source is None or entry is None or run_id not in slot_ids:
            raise ValueError(f"fresh detector manifest lacks replay-frozen source {run_id}")
        if (entry.get("attempt_id") != source.get("attempt_id")
                or entry.get("relative_raw_attempt_directory") != source.get("recording_path")
                or entry.get("source_attempt_checksums_sha256")
                   != source.get("source_sha256", {}).get("checksums.sha256")):
            raise ValueError(f"fresh detector source attempt differs for {run_id}")
        relative = Path(entry.get("relative_observation_directory", ""))
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"fresh detector locator must be relative and contained: {run_id}")
        directory = (context["observations_root"] / relative).resolve()
        if not directory.is_relative_to(context["observations_root"]):
            raise ValueError(f"fresh detector output escapes observation root: {run_id}")
        admitted_directory = raw_observation_directory(
            context["raw_root"], slot_ids[run_id], context["observations_root"])
        if directory != admitted_directory.resolve():
            raise ValueError(f"fresh detector manifest locator differs from raw39 replay admission: {run_id}")
        admission_path = directory / "replay_admission.json"
        admission = read_raw_json(admission_path)
        if (_sha256(admission_path) != entry.get("replay_admission_sha256")
                or admission.get("input_freeze_sha256") != manifest.get("replay_input_freeze_sha256")
                or admission.get("run_id") != run_id
                or admission.get("attempt_id") != source.get("attempt_id")
                or admission.get("source_sha256") != source.get("source_sha256")
                or admission.get("output_sha256") != entry.get("replay_output_sha256")):
            raise ValueError(f"fresh replay admission differs from source manifest: {run_id}")
        for name in FRESH_OBSERVATION_FILES:
            path = directory / name
            digest = entry.get("files_sha256", {}).get(name)
            if (not path.is_file() or digest != admission.get("output_sha256", {}).get(name)
                    or _sha256(path) != digest):
                raise ValueError(f"fresh detector output hash mismatch: {run_id}/{name}")
        raw_attempt = (context["raw_root"] / source["recording_path"]).resolve()
        if (not raw_attempt.is_relative_to(context["raw_root"])
                or entry.get("source_image_index_sha256") != _sha256(raw_attempt / "image_index.jsonl")
                or entry.get("source_pair_index_sha256") != _sha256(raw_attempt / "pair_index.jsonl")):
            raise ValueError(f"fresh detector raw image/pair identity mismatch: {run_id}")
        selected_dirs[run_id] = directory
    return manifest, selected_dirs


def _validate_detector_manifest(manifest_path: Path, campaign_root: Path,
                                detector_root: Path, slots: list[dict],
                                required_run_ids: tuple[str, ...] | None = None) -> tuple[dict, dict[str, Path]]:
    manifest = _read_json(manifest_path)
    if manifest.get("schema_version") != "stereo_v1_1_detector_source_manifest_v1":
        raise ValueError("detector source manifest has an unsupported schema")
    if manifest.get("source_campaign_status_sha256") != _sha256(campaign_root / "run_status.json"):
        raise ValueError("detector source manifest is bound to a different campaign status")
    if manifest.get("observation_root_contract") != "all relative_observation_directory values resolve only under --detector-observations-root":
        raise ValueError("detector manifest does not declare the explicit observation-root contract")
    detector = manifest.get("detector") or {}
    if (not detector.get("model_sha256") or not detector.get("ultralytics_version")
            or not detector.get("confidence") or not detector.get("nms_iou")
            or not detector.get("inference_imgsz_px")):
        raise ValueError("detector manifest must identify model hash, runtime and inference settings")
    files = set(manifest.get("observation_files", []))
    required_files = {"observation_summary.json", "observations_left.jsonl",
                      "observations_right.jsonl", "paired_observations.jsonl"}
    if not required_files.issubset(files):
        raise ValueError("detector manifest observation file inventory is incomplete")
    runs = manifest.get("run_sources") or {}
    selected_dirs = {}
    for run_id in (required_run_ids or _required_detector_runs()):
        slot = _path_row(slots, run_id)
        attempt_id = str(slot["attempts"][-1]["attempt_id"])
        entry = runs.get(run_id)
        if not isinstance(entry, dict) or entry.get("attempt_id") != attempt_id:
            raise ValueError(f"detector manifest lacks matching attempt for {run_id}")
        relative = Path(entry.get("relative_observation_directory", ""))
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"detector observation locator must be relative and contained: {run_id}")
        directory = (detector_root / relative).resolve()
        if not directory.is_relative_to(detector_root.resolve()):
            raise ValueError(f"detector output escapes declared root: {run_id}")
        raw_attempt = analysis._attempt_dir(campaign_root, slot)
        expected_raw_rel = str(raw_attempt.relative_to(campaign_root.resolve()))
        if entry.get("relative_raw_attempt_directory") != expected_raw_rel:
            raise ValueError(f"detector manifest raw source path differs for {run_id}")
        if (entry.get("source_image_index_sha256") != _sha256(raw_attempt / "image_index.jsonl")
                or entry.get("source_pair_index_sha256") != _sha256(raw_attempt / "pair_index.jsonl")):
            raise ValueError(f"detector manifest source image/pair hash differs for {run_id}")
        summary = _read_json(directory / "observation_summary.json")
        if (summary.get("status") != "COMPLETE" or summary.get("run_id") != run_id
                or summary.get("attempt_id") != attempt_id
                or summary.get("model_sha256") != detector["model_sha256"]
                or summary.get("ultralytics_version") != detector["ultralytics_version"]
                or summary.get("pinned_ultralytics_version") != detector["pinned_ultralytics_version"]
                or summary.get("confidence") != detector["confidence"]
                or summary.get("nms_iou") != detector["nms_iou"]
                or summary.get("inference_imgsz_px") != detector["inference_imgsz_px"]
                or summary.get("image_index_sha256") != entry["source_image_index_sha256"]
                or summary.get("pair_index_sha256") != entry["source_pair_index_sha256"]):
            raise ValueError(f"detector output summary does not match manifest/source: {run_id}")
        for name in required_files:
            path = directory / name
            if not path.is_file() or _sha256(path) != entry.get("files_sha256", {}).get(name):
                raise ValueError(f"detector output hash mismatch for {run_id}/{name}")
        selected_dirs[run_id] = directory
    return manifest, selected_dirs


def _verify_huber_detector_provenance(campaign_root: Path, slots: list[dict],
                                     analysis_run_manifest: dict,
                                     detector_manifest: dict,
                                     detector_manifest_sha256: str,
                                     required_run_ids: tuple[str, ...] | None = None) -> str:
    """Require evidence that the reused Huber fit consumed this detector source."""
    observation_names = ("observation_summary.json", "observations_left.jsonl",
                         "observations_right.jsonl", "paired_observations.jsonl")
    recorded_attempt_hashes = analysis_run_manifest.get("source_attempt_checksums_sha256", {})
    all_raw_source_outputs_match = True
    for run_id in (required_run_ids or _required_detector_runs()):
        slot = _path_row(slots, run_id)
        attempt_id = str(slot["attempts"][-1]["attempt_id"])
        attempt_dir = analysis._attempt_dir(campaign_root, slot)
        key = f"{run_id}/{attempt_id}"
        checksum_file = attempt_dir / "checksums.sha256"
        if not checksum_file.is_file() or recorded_attempt_hashes.get(key) != _sha256(checksum_file):
            all_raw_source_outputs_match = False
            break
        checksum_rows = {}
        for line in checksum_file.read_text(encoding="utf-8").splitlines():
            if "  " in line:
                digest, name = line.split("  ", 1)
                checksum_rows[name] = digest
        source_entry = detector_manifest["run_sources"][run_id]
        if any(checksum_rows.get(name) != source_entry["files_sha256"].get(name)
               for name in observation_names):
            all_raw_source_outputs_match = False
            break
    if all_raw_source_outputs_match:
        return "MATCHED_HUBER_ATTEMPT_CHECKSUMS"

    explicit = (analysis_run_manifest.get("detector_source_manifest_sha256")
                or (analysis_run_manifest.get("detector_source") or {}).get("manifest_sha256"))
    if explicit == detector_manifest_sha256:
        return "MATCHED_HUBER_EXPLICIT_DETECTOR_MANIFEST_BINDING"
    raise ValueError(
        "cannot reuse archived Huber fits: detector manifest does not match the Huber analysis attempt checksums "
        "and the Huber analysis manifest has no matching detector_source_manifest_sha256 binding")


def _paired_input_hashes(image_pairs: list[dict], sensor: dict,
                         drone_rtk: list[dict], trial_config: dict) -> dict[str, str]:
    """Loss-independent fingerprint for one paired Huber/squared fit input."""
    return {"image_pairs": _canonical_hash(image_pairs),
            "camera_sensor": _canonical_hash(sensor),
            "drone_rtk": _canonical_hash(drone_rtk),
            "trial_config": _canonical_hash(trial_config)}


def _assert_huber_pair_identity(huber_result: dict, image_pairs: list[dict], *,
                                run_id: str, trial: int, method: str, variant: str) -> None:
    expected = [row["pair_id"] for row in image_pairs]
    if (huber_result.get("calibration_run_id") != run_id
            or huber_result.get("mc_seed") != trial
            or huber_result.get("method") != method
            or huber_result.get("attitude_variant") != variant
            or huber_result.get("data_scope") != SCOPE
            or huber_result.get("selected_pair_ids") != expected):
        raise ValueError(f"archived Huber input identity/pair IDs differ for {run_id}/MC{trial:03d}/{method}/{variant}")


def _image_pairs_from_detector_directory(campaign_root: Path, slot: dict,
                                         detector_directory: Path) -> tuple[list[dict], dict]:
    """Build observations only from the manifest-selected detector directory."""
    attempt_dir = analysis._attempt_dir(campaign_root, slot)
    left = {row["frame_id"]: row for row in analysis._read_jsonl(detector_directory / "observations_left.jsonl")}
    right = {row["frame_id"]: row for row in analysis._read_jsonl(detector_directory / "observations_right.jsonl")}
    indexed = analysis._read_jsonl(attempt_dir / "image_index.jsonl")
    if not indexed:
        return [], {"nominal_science_pair_count": 0, "both_detected_science_pair_count": 0}
    last_stamp = max(int(row["image_timestamp_ns"]) for row in indexed)
    start_ns, end_ns, epoch = analysis._science_window(attempt_dir, last_stamp)
    if start_ns is None or end_ns is None or epoch is None:
        return [], {"nominal_science_pair_count": 0, "both_detected_science_pair_count": 0}
    pairs, nominal, detected = [], 0, 0
    for pair in analysis._read_jsonl(detector_directory / "paired_observations.jsonl"):
        stamp = int(pair["pair_midpoint_timestamp_ns"])
        if pair.get("simulation_epoch") != epoch or not start_ns <= stamp <= end_ns:
            continue
        nominal += 1
        lrow, rrow = left.get(pair["left_frame_id"]), right.get(pair["right_frame_id"])
        if (lrow is None or rrow is None or lrow.get("detection_status") != "DETECTED"
                or rrow.get("detection_status") != "DETECTED"):
            continue
        left_uv, right_uv = lrow.get("bbox_center_uv_px"), rrow.get("bbox_center_uv_px")
        if left_uv is None or right_uv is None:
            continue
        detected += 1
        pairs.append({
            "pair_id": pair["pair_id"], "left_frame_id": pair["left_frame_id"],
            "right_frame_id": pair["right_frame_id"], "simulation_epoch": epoch,
            "timestamp_ns": stamp, "left_detection_status": "DETECTED",
            "right_detection_status": "DETECTED", "left_uv_px": left_uv,
            "right_uv_px": right_uv, "image_width_px": int(lrow["image_width_px"]),
            "image_height_px": int(lrow["image_height_px"]),
        })
    pairs.sort(key=lambda row: (row["simulation_epoch"], row["timestamp_ns"], row["pair_id"]))
    return pairs, {"science_start_ns": start_ns, "science_end_ns": end_ns,
                   "simulation_epoch": epoch, "nominal_science_pair_count": nominal,
                   "both_detected_science_pair_count": detected}


def _solver_config(config: dict) -> dict:
    keys = ("initial_yaw_rad", "pixel_sigma_px", "mc_seed", "calibration_run_id",
            "evaluation_run_id", "yaw_case", "trial_index", "sample_scope")
    return {key: config[key] for key in keys}


def _load_v0_data(campaign_root: Path, ground_truth_root: Path | None,
                  slots: list[dict], protocol: dict,
                  detector_dirs: dict[str, Path]) -> dict[str, dict]:
    result = {}
    for repetition in REPETITIONS:
        run_id = f"G0-V0-R{repetition:02d}"
        slot = _path_row(slots, run_id)
        attempt = analysis._attempt_dir(campaign_root, slot)
        pairs, pair_summary = _image_pairs_from_detector_directory(campaign_root, slot, detector_dirs[run_id])
        selected, selection = analysis._matched_pair_selection(pairs, {})
        if len(selected) != 200:
            raise ValueError(f"V0 matched_200 selection failed for {run_id}: {len(selected)}")
        pair_summary = {**pair_summary, "nominal_science_pair_count": 200,
                         "both_detected_science_pair_count": 200}
        gt_path = authoritative_gt_path(campaign_root, slot, ground_truth_root)
        gt_rows = analysis._read_jsonl(gt_path)
        truth = GroundTruthSeries(gt_rows)
        camera_truth_path = attempt / "camera_truth.json"
        camera_truth = analysis._camera_truth(attempt)
        result[run_id] = {
            "run_id": run_id, "slot": slot, "pairs": selected,
            "raw_attempt_locator": str(attempt.relative_to(campaign_root.resolve())),
            "pair_summary": pair_summary, "selection": selection,
            "pair_sha256": _canonical_hash(selected),
            "gt_path": gt_path, "gt_sha256": _sha256(gt_path),
            "gt_locator": (str(gt_path.relative_to(ground_truth_root.resolve()))
                           if ground_truth_root is not None and gt_path.is_relative_to(ground_truth_root.resolve())
                           else str(gt_path.relative_to(campaign_root.resolve()))
                           if gt_path.is_relative_to(campaign_root.resolve()) else "external-source-hash-only"),
            "truth_series": truth, "camera_truth": camera_truth,
            "camera_truth_path": camera_truth_path,
            "camera_truth_sha256": _sha256(camera_truth_path),
            "camera_truth_locator": str(camera_truth_path.relative_to(campaign_root.resolve())),
            "pair_source_files": {
                name: _sha256(attempt / name) for name in
                ("paired_observations.jsonl", "observations_left.jsonl",
                 "observations_right.jsonl", "image_index.jsonl", "events.jsonl")
            },
        }
    return result


def _verify_saved_case(case_dir: Path) -> None:
    analysis._verify_local_checksums(case_dir, "calibration_checksums.json")
    analysis._verify_local_checksums(case_dir, "evaluation_checksums.json")


def _prepare_groups(campaign_root: Path, analysis_root: Path, detector_root: Path,
                    slots: list[dict], protocol: dict, v0_data: dict,
                    detector_dirs: dict[str, Path], detector_manifest: dict,
                    detector_manifest_sha256: str) -> tuple[list[dict], dict]:
    groups, source_manifest = [], {}
    intrinsics = {key: float(protocol["camera"][key])
                  for key in ("fx_px", "fy_px", "cx_px", "cy_px")}

    for path_id in PATHS:
        for repetition in REPETITIONS:
            run_id = f"G0-{path_id}-R{repetition:02d}"
            slot = _path_row(slots, run_id)
            attempt_id = str(slot["attempts"][-1]["attempt_id"])
            attempt_dir = analysis._attempt_dir(campaign_root, slot)
            pairs, pair_summary = _image_pairs_from_detector_directory(
                campaign_root, slot, detector_dirs[run_id])
            pair_source_hashes = {name: _sha256(attempt_dir / name) for name in
                                  ("paired_observations.jsonl", "observations_left.jsonl",
                                   "observations_right.jsonl", "image_index.jsonl", "events.jsonl")}
            source_manifest[run_id] = {
                "attempt_id": attempt_id, "recording_path": str(attempt_dir.relative_to(campaign_root)),
                "pair_source_sha256": pair_source_hashes,
                "camera_truth_sha256": _sha256(attempt_dir / "camera_truth.json"),
            }

            for trial in MC_IDS:
                stored = _case_dir(analysis_root, run_id, attempt_id, trial)
                _verify_saved_case(stored)
                config_path = stored / "trial_config.json"
                sensor_path = stored / "sensor_observations.json"
                rtk_path = stored / "drone_rtk_observations.jsonl"
                config = _read_json(config_path)
                sensor = _read_json(sensor_path)
                rtk_raw = analysis._read_jsonl(rtk_path)
                if config.get("data_scope") not in (None, SCOPE) and config.get("sample_scope") != SCOPE:
                    raise ValueError(f"source trial is not matched_200: {config_path}")
                if config.get("sensor_observations_sha256") != _sha256(sensor_path):
                    raise ValueError(f"camera sensor input hash mismatch: {sensor_path}")
                if config.get("drone_rtk_observations_sha256") != _sha256(rtk_path):
                    raise ValueError(f"drone RTK input hash mismatch: {rtk_path}")
                if config.get("trial_index") != trial or config.get("calibration_run_id") != run_id:
                    raise ValueError(f"trial identity mismatch: {config_path}")

                aligned_pairs, aligned_rtk = [], []
                for pair in pairs:
                    measurement = analysis._interpolate_rtk(rtk_raw, pair)
                    if measurement is not None:
                        aligned_pairs.append(pair)
                        aligned_rtk.append(measurement)
                selected, selection = analysis._matched_pair_selection(aligned_pairs, {})
                if len(selected) != 200:
                    raise ValueError(f"calibration matched_200 selection failed: {run_id}/MC{trial:03d}")
                rtk_by_id = {row["pair_id"]: value for row, value in zip(aligned_pairs, aligned_rtk)}
                selected_rtk = [rtk_by_id[row["pair_id"]] for row in selected]
                detector_entry = detector_manifest["run_sources"][run_id]
                paired_hashes = {**_paired_input_hashes(selected, sensor, selected_rtk,
                                                         _solver_config(config)),
                                 "drone_rtk_aligned_to_image_pairs": _canonical_hash(selected_rtk),
                                 "camera_sensor_json": _sha256(sensor_path),
                                 "drone_rtk_source_jsonl": _sha256(rtk_path),
                                 "trial_config_json": _sha256(config_path),
                                 "detector_observation_summary": detector_entry["files_sha256"]["observation_summary.json"],
                                 "detector_observations_left": detector_entry["files_sha256"]["observations_left.jsonl"],
                                 "detector_observations_right": detector_entry["files_sha256"]["observations_right.jsonl"],
                                 "detector_paired_observations": detector_entry["files_sha256"]["paired_observations.jsonl"],
                                 "detector_source_image_index": detector_entry["source_image_index_sha256"],
                                 "detector_source_pair_index": detector_entry["source_pair_index_sha256"]}

                huber_results = {}
                archived_evaluation_bundle = _read_json(stored / "evaluation_results.json")
                archived_v0_selection = archived_evaluation_bundle.get("matched_200_selection")
                if archived_v0_selection != v0_data[f"G0-V0-R{repetition:02d}"]["selection"]:
                    raise ValueError(f"held-out V0 pair selection differs from archived identity: {stored}")
                for method in METHODS:
                    for variant in VARIANTS:
                        name = f"{method}__{variant}"
                        huber_path = stored / "calibration_results" / f"{name}.json"
                        eval_path = stored / "evaluation_results" / f"{name}.json"
                        huber_result = _read_json(huber_path)
                        _assert_huber_pair_identity(huber_result, selected, run_id=run_id,
                                                    trial=trial, method=method, variant=variant)
                        archived_eval = _read_json(eval_path)
                        if (archived_eval.get("method") != method
                                or archived_eval.get("attitude_variant") != variant
                                or archived_eval.get("calibration_run_id") != run_id
                                or archived_eval.get("evaluation_run_id") != f"G0-V0-R{repetition:02d}"
                                or archived_eval.get("mc_seed") != trial
                                or archived_eval.get("data_scope") != SCOPE):
                            raise ValueError(f"archived Huber evaluation identity differs: {eval_path}")
                        huber_results[(method, variant)] = {
                            "result": huber_result,
                            "calibration_sha256": _sha256(huber_path),
                            "evaluation_sha256": _sha256(eval_path),
                            "archived_evaluation": archived_eval,
                            "archived_v0_selection_sha256": _canonical_hash(archived_v0_selection),
                        }
                groups.append({
                    "run_id": run_id, "attempt_id": attempt_id, "trial": trial,
                    "slot": slot,
                    "input_locators": {
                        "source_case_relative_to_analysis_root": str(stored.relative_to(analysis_root)),
                        "source_raw_attempt_relative_to_campaign_root": str(attempt_dir.relative_to(campaign_root)),
                        "detector_observation_directory_relative_to_detector_root": str(detector_dirs[run_id].relative_to(detector_root.resolve())),
                        "camera_sensor_json": str((stored / "sensor_observations.json").relative_to(analysis_root)),
                        "drone_rtk_jsonl": str((stored / "drone_rtk_observations.jsonl").relative_to(analysis_root)),
                        "trial_config_json": str((stored / "trial_config.json").relative_to(analysis_root)),
                    },
                    "sensor": sensor, "trial_config": _solver_config(config),
                    "image_pairs": selected, "drone_rtk": selected_rtk,
                    "input_hashes": paired_hashes,
                    "paired_input_fingerprint": _canonical_hash({
                        key: paired_hashes[key] for key in
                        ("image_pairs", "camera_sensor", "drone_rtk", "trial_config")}),
                    "selected_pair_count": len(selected),
                    "pair_selection": selection,
                    "huber": huber_results,
                    "v0_run_id": f"G0-V0-R{repetition:02d}",
                    "intrinsics": intrinsics,
                    "detector_source_manifest": detector_manifest["detector"],
                    "detector_source_id": detector_manifest["source_id"],
                    "detector_source_manifest_sha256": detector_manifest_sha256,
                })
    return groups, source_manifest


def _verify_fresh_primary(context: dict, detector_manifest: dict) -> dict:
    """Verify raw39 freeze, primary admissions, result inventory and GT policy."""
    contract, primary = context["contract"], context["primary_root"]
    freeze_path = primary / "analysis_freeze.json"
    freeze = _read_json(freeze_path)
    contract_sha = _sha256(context["contract_path"])
    if (freeze.get("schema_version") != "raw39_primary_calibration_freeze_v1"
            or freeze.get("status") != "FROZEN_BEFORE_V0_POSITION_EVALUATION"
            or freeze.get("analysis_id") != contract.get("analysis_id")
            or freeze.get("analysis_contract_sha256") != contract_sha
            or freeze.get("v0_position_error_read_before_freeze") is not False):
        raise ValueError("raw39 primary analysis freeze is missing or mismatched")
    if (contract.get("input_freeze_sha256") != _sha256(context["replay_freeze_path"])
            or freeze.get("algorithm_sha256") != contract.get("algorithm_sha256")):
        raise ValueError("raw39 analysis contract/replay freeze/algorithm binding differs")
    relevant_sources = {
        "calibration_solver.py": Path(__file__).with_name("calibration_solver.py"),
        "analyze_campaign.py": Path(__file__).with_name("analyze_campaign.py"),
        "analysis_inputs.py": Path(__file__).with_name("analysis_inputs.py"),
        "gt_alignment.py": Path(__file__).with_name("gt_alignment.py"),
        "camera_frame_contract.py": Path(__file__).with_name("camera_frame_contract.py"),
    }
    for name, path in relevant_sources.items():
        if freeze.get("algorithm_sha256", {}).get(name) != _sha256(path):
            raise ValueError(f"fresh Huber handoff source differs from current paired-loss source: {name}")
    if (contract.get("planned_calibration_case_count") != 18600
            or contract.get("planned_evaluation_case_count") != 18600
            or contract.get("mc_identifiers") != list(range(100))
            or contract.get("methods") != list(METHODS)
            or contract.get("attitude_variants") != list(VARIANTS)
            or contract.get("calibration_pair_count") != 200
            or contract.get("calibration_pair_policy") != "unique chronological time-stratified fixed-bin-center matching"
            or contract.get("evaluation_pair_policy") != "all synchronized both-detected science pairs; never V0 subsampling"
            or contract.get("pixel_sigma_px") != analysis.PIXEL_SIGMA_PX
            or contract.get("huber_f_scale") != analysis.HUBER_F_SCALE
            or contract.get("initial_yaw_deg", {}).get("G0") != {"left": 0.0, "right": 0.0}):
        raise ValueError("raw39 source conditions differ from the paired-loss contract")
    expected_count = int(contract["planned_calibration_case_count"])
    if (freeze.get("calibration_result_count") != expected_count
            or freeze.get("actual_fit_attempted_count") != expected_count
            or freeze.get("optimizer_record_completed_count") != expected_count):
        raise ValueError("raw39 primary Huber fit census is incomplete")
    admission_path = primary / "calibration_input_admission.json"
    admission = _read_json(admission_path)
    if (admission.get("purpose") != "PRIMARY_MC100"
            or admission.get("analysis_contract_sha256") != contract_sha
            or admission.get("source_status_sha256") != context["replay_freeze"].get("source_campaign_status_sha256")
            or admission.get("v0_position_errors_read") is not False
            or _sha256(admission_path) != freeze.get("calibration_input_admission_sha256")):
        raise ValueError("raw39 calibration input admission is missing or mismatched")
    raw_runs = {row["run_id"]: row for row in context["replay_freeze"].get("selected_runs", [])}
    derived = admission.get("derived_observations") or []
    if len(derived) != len(raw_runs) or len({row.get("run_id") for row in derived}) != len(raw_runs):
        raise ValueError("raw39 primary admission does not cover all replay-frozen attempts")
    for record in derived:
        source = raw_runs.get(record.get("run_id"))
        detector = detector_manifest.get("run_sources", {}).get(record.get("run_id"), {})
        if (source is None or source.get("attempt_id") != record.get("attempt_id")
                or detector.get("attempt_id") != record.get("attempt_id")
                or detector.get("replay_admission_sha256") != record.get("replay_admission_sha256")):
            raise ValueError(f"raw39 calibration admission does not use the fresh detector replay: {record.get('run_id')}")
    calibration_manifest_path = primary / "calibration_freeze_manifest.json"
    if _sha256(calibration_manifest_path) != freeze.get("calibration_freeze_manifest_sha256"):
        raise ValueError("raw39 primary calibration freeze manifest hash differs")
    calibration_manifest = _read_json(calibration_manifest_path)
    if len(calibration_manifest) != 3100:
        raise ValueError("raw39 primary freeze does not bind all 31x100 Huber case directories")
    for relative, digest in calibration_manifest.items():
        rel = Path(relative)
        if rel.is_absolute() or ".." in rel.parts or rel.name != "calibration_checksums.json":
            raise ValueError("raw39 calibration freeze manifest has an invalid case locator")
        path = (primary / rel).resolve()
        if not path.is_relative_to(primary) or not path.is_file() or _sha256(path) != digest:
            raise ValueError(f"raw39 Huber case checksum index differs: {relative}")
    evaluation_admission_path = primary / "evaluation_admission.json"
    evaluation_admission = _read_json(evaluation_admission_path)
    if (evaluation_admission.get("status") != "PRE_V0_IDENTITY_CHECK_PASSED"
            or evaluation_admission.get("analysis_freeze_sha256") != _sha256(freeze_path)
            or evaluation_admission.get("v0_position_errors_read_before_admission") is not False):
        raise ValueError("raw39 held-out evaluation admission is missing or mismatched")
    reporting_admission_path = primary / "evaluation_reporting_admission.json"
    reporting_admission = _read_json(reporting_admission_path)
    if (reporting_admission.get("analysis_contract_sha256") != contract_sha
            or reporting_admission.get("analysis_freeze_sha256") != _sha256(freeze_path)
            or reporting_admission.get("v0_position_errors_read_before_reporting_admission") is not False):
        raise ValueError("raw39 held-out reporting admission is missing or mismatched")
    evaluation_complete = _read_json(primary / "evaluation_complete.json")
    if (evaluation_complete.get("analysis_id") != contract.get("analysis_id")
            or evaluation_complete.get("evaluation_case_count") != 18600
            or evaluation_complete.get("analysis_freeze_sha256") != _sha256(freeze_path)
            or evaluation_complete.get("v0_recalibration_performed") is not False):
        raise ValueError("raw39 primary held-out evaluation is incomplete or recalibrated V0")
    gt_manifest_path = context["gt_manifest_path"]
    if _sha256(gt_manifest_path) != contract.get("ground_truth_manifest_sha256"):
        raise ValueError("raw39 authoritative GT manifest hash differs from analysis contract")
    gt_manifest = _read_json(gt_manifest_path)
    if (gt_manifest.get("schema_version") != "raw39_authoritative_gt_view_manifest_v1"
            or gt_manifest.get("resampled") is not False
            or gt_manifest.get("coordinate_conversion") is not False
            or "raw_state_index" not in contract.get("ground_truth_authority", "")):
        raise ValueError("raw39 held-out GT policy is not authoritative unconverted bag-derived data")
    return {"contract": contract, "freeze": freeze, "freeze_path": freeze_path,
            "freeze_sha256": _sha256(freeze_path), "contract_sha256": contract_sha,
            "calibration_manifest": calibration_manifest, "admission": admission,
            "raw_runs": raw_runs, "gt_manifest": gt_manifest,
            "gt_manifest_sha256": _sha256(gt_manifest_path)}


def _fresh_gt_view(context: dict, primary_validation: dict, slot: dict) -> tuple[Path, dict]:
    run_id, attempt_id = slot["run_id"], str(slot["attempts"][-1]["attempt_id"])
    key = f"{run_id}/{attempt_id}"
    entry = primary_validation["gt_manifest"].get("runs", {}).get(key)
    frozen = primary_validation["raw_runs"].get(run_id)
    if entry is None or frozen is None or frozen.get("attempt_id") != attempt_id:
        raise ValueError(f"held-out GT view missing for raw39 attempt {key}")
    relative = Path(entry.get("path_from_gt_root", ""))
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"held-out GT locator escapes GT owner: {key}")
    path = (context["gt_root"] / relative).resolve()
    if not path.is_relative_to(context["gt_root"]):
        raise ValueError(f"held-out GT locator escapes GT owner: {key}")
    receipt_path = path.parent / "ground_truth_view.json"
    receipt = _read_json(receipt_path)
    if (not path.is_file() or _sha256(path) != entry.get("output_sha256")
            or entry.get("source_raw_state_index_sha256") != frozen.get("source_sha256", {}).get("raw_state_index.jsonl")
            or _sha256(receipt_path) != entry.get("receipt_sha256")
            or receipt.get("output_sha256") != entry.get("output_sha256")
            or receipt.get("source_raw_state_index_sha256") != entry.get("source_raw_state_index_sha256")
            or receipt.get("resampled") is not False or receipt.get("coordinate_conversion") is not False):
        raise ValueError(f"held-out GT view does not match its raw39 manifest receipt: {key}")
    return path, receipt


def _load_fresh_v0_data(context: dict, primary_validation: dict,
                        slots: list[dict], detector_dirs: dict[str, Path]) -> dict[str, dict]:
    result = {}
    for repetition in REPETITIONS:
        run_id = f"G0-V0-R{repetition:02d}"
        slot = _path_row(slots, run_id)
        attempt = analysis._attempt_dir(context["raw_root"], slot)
        pairs, pair_summary = _image_pairs_from_detector_directory(
            context["raw_root"], slot, detector_dirs[run_id])
        if not pairs:
            raise ValueError(f"fresh held-out V0 has no both-detected science pairs: {run_id}")
        gt_path, gt_receipt = _fresh_gt_view(context, primary_validation, slot)
        camera_truth_path = attempt / "camera_truth.json"
        pair_sources = {name: _sha256(attempt / name) for name in
                        ("paired_observations.jsonl", "observations_left.jsonl",
                         "observations_right.jsonl", "image_index.jsonl", "events.jsonl")}
        result[run_id] = {
            "run_id": run_id, "slot": slot,
            "pairs": pairs, "pair_summary": pair_summary,
            "pair_sha256": _canonical_hash(pairs),
            "selection": {"policy": "all synchronized both-detected science pairs; never V0 subsampling",
                           "selected_pair_count": len(pairs), "matched_200_selection": False},
            "raw_attempt_locator": str(attempt.relative_to(context["raw_root"])),
            "truth_series": GroundTruthSeries(analysis._read_jsonl(gt_path)),
            "gt_path": gt_path, "gt_sha256": _sha256(gt_path),
            "gt_locator": str(gt_path.relative_to(context["gt_root"])),
            "gt_receipt_sha256": _sha256(gt_path.parent / "ground_truth_view.json"),
            "gt_source_raw_state_index_sha256": gt_receipt["source_raw_state_index_sha256"],
            "camera_truth": analysis._camera_truth(attempt),
            "camera_truth_path": camera_truth_path,
            "camera_truth_sha256": _sha256(camera_truth_path),
            "camera_truth_locator": str(camera_truth_path.relative_to(context["raw_root"])),
            "pair_source_files": pair_sources,
        }
    return result


def _prepare_fresh_groups(context: dict, primary_validation: dict,
                          detector_manifest: dict, detector_dirs: dict[str, Path],
                          slots: list[dict], v0_data: dict[str, dict],
                          detector_manifest_sha256: str) -> tuple[list[dict], dict]:
    """Validate all 500 fresh Huber baselines before any squared solve starts."""
    contract = context["contract"]
    primary = context["primary_root"]
    protocol = _read_json(context["protocol_path"])
    if contract.get("protocol_sha256") != _sha256(context["protocol_path"]):
        raise ValueError("raw39 frozen protocol hash differs from analysis contract")
    expected_camera_imu_sigma = protocol["calibration_contract"]["imu_prior"]["main_sigma_deg"]
    expected_camera_rtk_sigma = protocol["calibration_contract"]["camera_centers"]["sigma_xyz_m"]
    expected_drone_sigma = protocol["reprocessing"]["rtk_sigma_xyz_m"][1]
    expected_drone_hz = protocol["reprocessing"]["rtk_sample_rate_hz"]
    if (contract.get("camera_imu_sigma_deg") != expected_camera_imu_sigma
            or contract.get("camera_rtk_sigma_enu_m") != expected_camera_rtk_sigma
            or contract.get("drone_rtk_sigma_enu_m") != expected_drone_sigma
            or contract.get("drone_rtk_hz") != expected_drone_hz):
        raise ValueError("raw39 sensor/RTK source conditions differ from frozen protocol")
    intrinsics = {key: float(protocol["camera"][key])
                  for key in ("fx_px", "fy_px", "cx_px", "cy_px")}
    run_records = {row["run_id"]: row for row in primary_validation["admission"]["derived_observations"]}
    frozen_camera_truth = {run_id: row.get("source_sha256", {}).get("camera_truth.json")
                           for run_id, row in primary_validation["raw_runs"].items()}
    raw_source_manifest, groups = {}, []
    for path_id in PATHS:
        for repetition in REPETITIONS:
            run_id = f"G0-{path_id}-R{repetition:02d}"
            slot = _path_row(slots, run_id)
            attempt_id = str(slot["attempts"][-1]["attempt_id"])
            attempt = analysis._attempt_dir(context["raw_root"], slot)
            pairs, _pair_summary = _image_pairs_from_detector_directory(
                context["raw_root"], slot, detector_dirs[run_id])
            raw_source_manifest[run_id] = {
                "attempt_id": attempt_id,
                "recording_path": str(attempt.relative_to(context["raw_root"])),
                "camera_truth_sha256": _sha256(attempt / "camera_truth.json"),
                "pair_source_sha256": {name: _sha256(attempt / name) for name in
                    ("paired_observations.jsonl", "observations_left.jsonl",
                     "observations_right.jsonl", "image_index.jsonl", "events.jsonl")},
                "fresh_detector_replay_admission_sha256": detector_manifest["run_sources"][run_id]["replay_admission_sha256"],
            }
            for trial in MC_IDS:
                stored = _case_dir(primary, run_id, attempt_id, trial)
                _verify_saved_case(stored)
                calibration_index_path = stored / "calibration_checksums.json"
                relative_index = str(calibration_index_path.relative_to(primary))
                if primary_validation["calibration_manifest"].get(relative_index) != _sha256(calibration_index_path):
                    raise ValueError(f"fresh Huber case is absent from analysis freeze: {run_id}/MC{trial:03d}")
                config_path = stored / "trial_config.json"
                sensor_path = stored / "sensor_observations.json"
                rtk_path = stored / "drone_rtk_observations.jsonl"
                config = _read_json(config_path)
                sensor = _read_json(sensor_path)
                rtk_rows = analysis._read_jsonl(rtk_path)
                sensor_prov = _read_json(stored / "sensor_generation_provenance.json")
                drone_prov = _read_json(stored / "drone_rtk_generation_provenance.json")
                case_admission_path = stored / "supplemental_case_admission.json"
                case_admission = _read_json(case_admission_path)
                detector_entry = detector_manifest["run_sources"][run_id]
                run_admission = run_records.get(run_id)
                if (case_admission.get("analysis_contract_sha256") != primary_validation["contract_sha256"]
                        or case_admission.get("run_id") != run_id
                        or case_admission.get("attempt_id") != attempt_id
                        or case_admission.get("trial_index") != trial
                        or case_admission.get("observation_replay_admission_sha256") != detector_entry["replay_admission_sha256"]
                        or case_admission.get("source_attempt_checksums_sha256") != detector_entry["source_attempt_checksums_sha256"]
                        or run_admission is None
                        or run_admission.get("replay_admission_sha256") != detector_entry["replay_admission_sha256"]):
                    raise ValueError(f"fresh Huber case admission differs from detector replay: {run_id}/MC{trial:03d}")
                if (config.get("calibration_run_id") != run_id
                        or config.get("evaluation_run_id") != f"G0-V0-R{repetition:02d}"
                        or config.get("trial_index") != trial
                        or config.get("sample_scope") != SCOPE
                        or config.get("yaw_case") != "Y0"
                        or config.get("mc_seed") != trial
                        or config.get("method_matrix") != list(METHODS)
                        or config.get("attitude_variants") != list(VARIANTS)
                        or config.get("matched_200_requirement_met") is not True
                        or config.get("pixel_sigma_px") != contract.get("pixel_sigma_px")
                        or config.get("initial_yaw_rad") != {side: math.radians(contract["initial_yaw_deg"]["G0"][side])
                                                               for side in ("left", "right")}
                        or config.get("sensor_observations_sha256") != _sha256(sensor_path)
                        or config.get("drone_rtk_observations_sha256") != _sha256(rtk_path)):
                    raise ValueError(f"fresh Huber source conditions differ: {run_id}/MC{trial:03d}")
                expected_camera_sources = {
                    **{f"G0-{path}-R{repetition:02d}": frozen_camera_truth[f"G0-{path}-R{repetition:02d}"]
                       for path in PATHS},
                    f"G0-V0-R{repetition:02d}": frozen_camera_truth[f"G0-V0-R{repetition:02d}"]}
                actual_camera_sources = {row.get("run_id"): row.get("camera_truth_sha256")
                                         for row in sensor_prov.get("offline_truth_sources", [])}
                gt_key = f"{run_id}/{attempt_id}"
                gt_entry = primary_validation["gt_manifest"].get("runs", {}).get(gt_key, {})
                if (sensor_prov.get("schema_version") != "stereo_v1_1_sensor_generation_provenance_v1"
                        or sensor_prov.get("observation_sha256") != _sha256(sensor_path)
                        or sensor_prov.get("estimator_input") is not False
                        or sensor_prov.get("source_protocol_sha256") != contract.get("protocol_sha256")
                        or sensor_prov.get("source_workbook_sha256") != contract.get("workbook_sha256")
                        or sensor_prov.get("source_status_sha256") != context["replay_freeze"].get("source_campaign_status_sha256")
                        or actual_camera_sources != expected_camera_sources
                        or drone_prov.get("schema_version") != "stereo_v1_1_drone_rtk_generation_provenance_v1"
                        or drone_prov.get("trial_index") != trial
                        or drone_prov.get("source_seed_requested") != primary_validation["raw_runs"][run_id].get("seed_requested")
                        or drone_prov.get("source_protocol_sha256") != contract.get("protocol_sha256")
                        or drone_prov.get("source_workbook_sha256") != contract.get("workbook_sha256")
                        or drone_prov.get("source_status_sha256") != context["replay_freeze"].get("source_campaign_status_sha256")
                        or drone_prov.get("source_ground_truth_sha256") != gt_entry.get("output_sha256")
                        or drone_prov.get("source_ground_truth_view_sha256") != gt_entry.get("receipt_sha256")
                        or drone_prov.get("ground_truth_authority") != "verified original bag-derived GT view"
                        or drone_prov.get("sample_rate_hz") != contract.get("drone_rtk_hz")
                        or drone_prov.get("sigma_xyz_m") != contract.get("drone_rtk_sigma_enu_m")
                        or drone_prov.get("estimator_input") is not False):
                    raise ValueError(f"fresh sensor/RTK generation provenance differs: {run_id}/MC{trial:03d}")
                aligned_pairs, aligned_rtk = [], []
                for pair in pairs:
                    measurement = analysis._interpolate_rtk(rtk_rows, pair)
                    if measurement is not None:
                        aligned_pairs.append(pair)
                        aligned_rtk.append(measurement)
                selected, selection = analysis._matched_pair_selection(aligned_pairs, {})
                if (len(selected) != 200 or config.get("matched_200_selection") != selection
                        or config.get("solver_pair_count") != 200):
                    raise ValueError(f"fresh calibration pair selection differs: {run_id}/MC{trial:03d}")
                rtk_by_id = {row["pair_id"]: value for row, value in zip(aligned_pairs, aligned_rtk)}
                selected_rtk = [rtk_by_id[row["pair_id"]] for row in selected]
                input_hashes = {**_paired_input_hashes(selected, sensor, selected_rtk,
                                                        _solver_config(config)),
                    "drone_rtk_aligned_to_image_pairs": _canonical_hash(selected_rtk),
                    "camera_sensor_json": _sha256(sensor_path),
                    "drone_rtk_source_jsonl": _sha256(rtk_path),
                    "trial_config_json": _sha256(config_path),
                    "fresh_huber_case_admission": _sha256(case_admission_path),
                    "fresh_detector_replay_admission": detector_entry["replay_admission_sha256"],
                    "detector_observation_summary": detector_entry["files_sha256"]["observation_summary.json"],
                    "detector_observations_left": detector_entry["files_sha256"]["observations_left.jsonl"],
                    "detector_observations_right": detector_entry["files_sha256"]["observations_right.jsonl"],
                    "detector_paired_observations": detector_entry["files_sha256"]["paired_observations.jsonl"],
                    "detector_source_image_index": detector_entry["source_image_index_sha256"],
                    "detector_source_pair_index": detector_entry["source_pair_index_sha256"]}
                huber = {}
                for method in METHODS:
                    for variant in VARIANTS:
                        name = f"{method}__{variant}"
                        huber_path = stored / "calibration_results" / f"{name}.json"
                        evaluation_path = stored / "evaluation_results" / f"{name}.json"
                        huber_result = _read_json(huber_path)
                        _assert_huber_pair_identity(huber_result, selected, run_id=run_id,
                                                    trial=trial, method=method, variant=variant)
                        policy = huber_result.get("optimizer_policy") or {}
                        if (policy.get("loss") != "Huber"
                                or policy.get("loss_scope") != "image residuals only"
                                or policy.get("f_scale_standardized_residual") != contract.get("huber_f_scale")
                                or policy.get("pixel_sigma_px") != contract.get("pixel_sigma_px")):
                            raise ValueError(f"fresh Huber objective/scale differs: {huber_path}")
                        evaluation_result = _read_json(evaluation_path)
                        if (evaluation_result.get("method") != method
                                or evaluation_result.get("attitude_variant") != variant
                                or evaluation_result.get("calibration_run_id") != run_id
                                or evaluation_result.get("evaluation_run_id") != f"G0-V0-R{repetition:02d}"
                                or evaluation_result.get("mc_seed") != trial
                                or evaluation_result.get("data_scope") != SCOPE):
                            raise ValueError(f"fresh Huber evaluation artifact identity differs: {evaluation_path}")
                        huber[(method, variant)] = {
                            "result": huber_result,
                            "calibration_sha256": _sha256(huber_path),
                            "evaluation_sha256": _sha256(evaluation_path),
                            "primary_evaluation": evaluation_result,
                            "primary_v0_evaluation_sha256": _sha256(stored / "evaluation_results.json"),
                        }
                v0 = v0_data[f"G0-V0-R{repetition:02d}"]
                groups.append({
                    "run_id": run_id, "attempt_id": attempt_id, "trial": trial, "slot": slot,
                    "huber_kind": "fresh_raw39_primary_huber",
                    "input_locators": {
                        "source_case_relative_to_primary_root": str(stored.relative_to(primary)),
                        "source_raw_attempt_relative_to_raw_root": str(attempt.relative_to(context["raw_root"])),
                        "detector_observation_directory_relative_to_observations_root": detector_entry["relative_observation_directory"],
                        "camera_sensor_json": str((stored / "sensor_observations.json").relative_to(primary)),
                        "drone_rtk_jsonl": str((stored / "drone_rtk_observations.jsonl").relative_to(primary)),
                        "trial_config_json": str((stored / "trial_config.json").relative_to(primary)),
                    },
                    "sensor": sensor, "trial_config": _solver_config(config),
                    "image_pairs": selected, "drone_rtk": selected_rtk,
                    "input_hashes": input_hashes,
                    "paired_input_fingerprint": _canonical_hash({key: input_hashes[key] for key in
                        ("image_pairs", "camera_sensor", "drone_rtk", "trial_config")}),
                    "selected_pair_count": len(selected), "pair_selection": selection,
                    "huber": huber, "v0_run_id": v0["run_id"], "intrinsics": intrinsics,
                    "detector_source_manifest": detector_manifest["detector"],
                    "detector_source_id": detector_manifest["source_id"],
                    "detector_source_manifest_sha256": detector_manifest_sha256,
                    "analysis_contract_sha256": primary_validation["contract_sha256"],
                    "analysis_freeze_sha256": primary_validation["freeze_sha256"],
                    "gt_root": context["gt_root"],
                    "v0": v0,
                })
    return groups, raw_source_manifest


def _worker(group: dict) -> list[dict]:
    """Solve six squared-loss cases for one frozen path/run/MC input group."""
    outputs = []
    for method in METHODS:
        for variant in VARIANTS:
            try:
                result = solve_calibration(
                    method=method, attitude_variant=variant,
                    sensor_observations=group["sensor"],
                    trial_config=group["trial_config"],
                    image_pairs=group["image_pairs"], intrinsics=group["intrinsics"],
                    drone_rtk_observations=(group["drone_rtk"]
                                            if method != "C_no_drone_rtk_joint" else None),
                    image_loss="squared",
                )
                result["data_scope"] = SCOPE
                result["matched_200_requirement_met"] = True
                outputs.append({"method": method, "variant": variant, "result": result,
                                "exception": None})
            except Exception as exc:  # preserve per-case failure and continue the matrix
                outputs.append({"method": method, "variant": variant, "result": None,
                                "exception": f"{type(exc).__name__}: {exc}"})
    return outputs


def _case_output_path(output_root: Path, group: dict, method: str, variant: str) -> Path:
    return (output_root / "cases" / group["run_id"] / f"MC{group['trial']:03d}"
            / f"{method}__{variant}.json")


def _case_payload(group: dict, method: str, variant: str, squared_item: dict,
                  v0: dict, protocol: dict) -> dict:
    baseline = group["huber"][(method, variant)]
    huber = baseline["result"]
    squared = squared_item["result"]
    eval_common = {
        "calibration_run_id": group["run_id"], "mc_seed": group["trial"],
        "rig_group": "G0",
    }
    if squared is None:
        squared_evaluation = {
            "evaluation_status": "NOT_EVALUATED_SOLVER_EXCEPTION",
            "exception": squared_item["exception"], "metrics": None,
        }
        squared_calibration = {"status": "EXCEPTION", "exception": squared_item["exception"]}
    else:
        eval_result = dict(squared, **eval_common)
        squared_evaluation = analysis._evaluation_record(
            eval_result, group["v0_run_id"], SCOPE, v0["pair_summary"],
            v0["pairs"], v0["camera_truth"], v0["truth_series"], protocol,
        )
        squared_calibration = squared
    huber_eval_result = dict(huber, **eval_common)
    huber_evaluation = analysis._evaluation_record(
        huber_eval_result, group["v0_run_id"], SCOPE, v0["pair_summary"],
        v0["pairs"], v0["camera_truth"], v0["truth_series"], protocol,
    )
    rmse_h = (huber_evaluation.get("metrics") or {}).get("position_3d_rmse_m")
    rmse_s = (squared_evaluation.get("metrics") or {}).get("position_3d_rmse_m")
    delta = (float(rmse_s) - float(rmse_h)
             if rmse_s is not None and rmse_h is not None else None)
    return {
        "schema_version": "paired_image_loss_case_v1",
        "analysis_role": "new paired sensitivity; not historical S2 recovery",
        "case_id": f"{group['run_id']}/MC{group['trial']:03d}/{method}/{variant}",
        "calibration_run_id": group["run_id"], "evaluation_run_id": group["v0_run_id"],
        "trial_index": group["trial"], "path_id": group["run_id"].split("-")[1],
        "method": method, "attitude_variant": variant, "data_scope": SCOPE,
        "image_loss_pair": ["huber", "squared"],
        "paired_input_fingerprint": group["paired_input_fingerprint"],
        "huber_selected_pair_ids_sha256": _canonical_hash(huber.get("selected_pair_ids", [])),
        "input_locators": group["input_locators"],
        "input_hashes": {
            **group["input_hashes"],
            "heldout_v0_pair_set": v0["pair_sha256"],
            "heldout_v0_ground_truth": v0["gt_sha256"],
            "heldout_v0_camera_truth": v0["camera_truth_sha256"],
            "detector_source_manifest": group["detector_source_manifest_sha256"],
            "current_solver": _sha256(Path(__file__).with_name("calibration_solver.py")),
            "current_evaluator": _sha256(Path(__file__).with_name("analyze_campaign.py")),
            "archived_huber_calibration": baseline["calibration_sha256"],
            "archived_huber_evaluation": baseline["evaluation_sha256"],
        },
        "calibration_comparison": {
            "huber_reused": huber,
            "squared_new": squared_calibration,
        },
        "evaluation_pair_policy": {
            "method": v0["selection"]["method"],
            "heldout_selected_pair_count": len(v0["pairs"]),
            "heldout_selected_pair_ids_sha256": v0["pair_sha256"],
            "heldout_raw_attempt_relative_to_campaign_root": v0["raw_attempt_locator"],
            "heldout_ground_truth_locator": v0["gt_locator"],
            "heldout_camera_truth_relative_to_campaign_root": v0["camera_truth_locator"],
            "ground_truth_frame": "world ENU [east,north,up] vehicle_reference_link",
            "both_losses_recomputed_with_same_existing_evaluator": True,
            "detector_source": group["detector_source_manifest"],
        },
        "evaluation_comparison": {"huber": huber_evaluation,
                                  "squared": squared_evaluation,
                                  "archived_huber": baseline["archived_evaluation"],
                                  "archived_huber_reproduction_delta_m": (
                                      rmse_h - (baseline["archived_evaluation"].get("metrics") or {}).get("position_3d_rmse_m")
                                      if rmse_h is not None and (baseline["archived_evaluation"].get("metrics") or {}).get("position_3d_rmse_m") is not None
                                      else None),
                                  "archived_v0_selection_sha256": baseline["archived_v0_selection_sha256"]},
        "paired_position_rmse_difference_squared_minus_huber_m": delta,
    }


def _fresh_case_payload(group: dict, method: str, variant: str, squared_item: dict,
                        v0: dict, protocol: dict) -> dict:
    """Write a case with a fresh raw39 Huber baseline and squared refit."""
    baseline = group["huber"][(method, variant)]
    huber, squared = baseline["result"], squared_item["result"]
    common = {"calibration_run_id": group["run_id"], "mc_seed": group["trial"],
              "rig_group": "G0"}
    huber_evaluation = analysis._evaluation_record(
        dict(huber, **common), group["v0_run_id"], SCOPE, v0["pair_summary"],
        v0["pairs"], v0["camera_truth"], v0["truth_series"], protocol)
    if squared is None:
        squared_evaluation = {"evaluation_status": "NOT_EVALUATED_SOLVER_EXCEPTION",
                              "exception": squared_item["exception"], "metrics": None}
        squared_calibration = {"status": "EXCEPTION", "exception": squared_item["exception"]}
    else:
        squared_calibration = squared
        squared_evaluation = analysis._evaluation_record(
            dict(squared, **common), group["v0_run_id"], SCOPE, v0["pair_summary"],
            v0["pairs"], v0["camera_truth"], v0["truth_series"], protocol)
    huber_rmse = (huber_evaluation.get("metrics") or {}).get("position_3d_rmse_m")
    squared_rmse = (squared_evaluation.get("metrics") or {}).get("position_3d_rmse_m")
    delta = (float(squared_rmse) - float(huber_rmse)
             if squared_rmse is not None and huber_rmse is not None else None)
    return {
        "schema_version": "paired_image_loss_case_v2",
        "analysis_role": "fresh raw39 Huber baseline paired with new squared fit; supplemental only",
        "huber_baseline_source_kind": "fresh_raw39_primary_huber",
        "case_id": f"{group['run_id']}/MC{group['trial']:03d}/{method}/{variant}",
        "calibration_run_id": group["run_id"], "evaluation_run_id": group["v0_run_id"],
        "trial_index": group["trial"], "path_id": group["run_id"].split("-")[1],
        "method": method, "attitude_variant": variant, "data_scope": SCOPE,
        "image_loss_pair": ["huber", "squared"],
        "paired_input_fingerprint": group["paired_input_fingerprint"],
        "huber_selected_pair_ids_sha256": _canonical_hash(huber.get("selected_pair_ids", [])),
        "input_locators": group["input_locators"],
        "input_hashes": {
            **group["input_hashes"],
            "heldout_v0_pair_set": v0["pair_sha256"],
            "heldout_v0_ground_truth": v0["gt_sha256"],
            "heldout_v0_gt_receipt": v0["gt_receipt_sha256"],
            "heldout_v0_camera_truth": v0["camera_truth_sha256"],
            "detector_source_manifest": group["detector_source_manifest_sha256"],
            "raw39_analysis_contract": group["analysis_contract_sha256"],
            "raw39_analysis_freeze": group["analysis_freeze_sha256"],
            "current_solver": _sha256(Path(__file__).with_name("calibration_solver.py")),
            "current_evaluator": _sha256(Path(__file__).with_name("analyze_campaign.py")),
            "fresh_huber_calibration": baseline["calibration_sha256"],
            "fresh_huber_evaluation": baseline["evaluation_sha256"],
            "fresh_huber_primary_v0_bundle": baseline["primary_v0_evaluation_sha256"],
        },
        "calibration_comparison": {"huber_fresh": huber, "squared_new": squared_calibration},
        "evaluation_pair_policy": {
            "method": "all synchronized both-detected science pairs; never V0 subsampling",
            "heldout_selected_pair_count": len(v0["pairs"]),
            "heldout_selected_pair_ids_sha256": v0["pair_sha256"],
            "heldout_raw_attempt_relative_to_raw_root": v0["raw_attempt_locator"],
            "heldout_ground_truth_locator": v0["gt_locator"],
            "heldout_gt_source_raw_state_index_sha256": v0["gt_source_raw_state_index_sha256"],
            "heldout_camera_truth_relative_to_raw_root": v0["camera_truth_locator"],
            "ground_truth_frame": "world ENU [east,north,up] vehicle_reference_link",
            "v0_matched_200_selection": False,
            "both_losses_recomputed_with_same_existing_evaluator": True,
            "detector_source": group["detector_source_manifest"],
        },
        "evaluation_comparison": {
            "huber": huber_evaluation, "squared": squared_evaluation,
            "fresh_raw39_primary_huber_evaluation": baseline["primary_evaluation"],
            "fresh_primary_huber_reproduction_delta_m": (
                huber_rmse - (baseline["primary_evaluation"].get("metrics") or {}).get("position_3d_rmse_m")
                if huber_rmse is not None and (baseline["primary_evaluation"].get("metrics") or {}).get("position_3d_rmse_m") is not None
                else None),
        },
        "paired_position_rmse_difference_squared_minus_huber_m": delta,
    }


def _huber_fit(case: dict) -> dict:
    comparison = case["calibration_comparison"]
    return comparison.get("huber_fresh", comparison.get("huber_reused", {}))


def _finite(values):
    return [float(value) for value in values if value is not None and math.isfinite(float(value))]


def _stats(values: list[float]) -> dict:
    values = _finite(values)
    if not values:
        return {"n": 0, "mean": None, "median": None, "q05": None, "q95": None,
                "min": None, "max": None}
    ordered = sorted(values)
    def percentile(p):
        pos = p * (len(ordered) - 1)
        lo, hi = int(math.floor(pos)), int(math.ceil(pos))
        return ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo)
    return {"n": len(values), "mean": sum(values) / len(values),
            "median": percentile(.5), "q05": percentile(.05), "q95": percentile(.95),
            "min": ordered[0], "max": ordered[-1]}


def _read_case_results(output_root: Path) -> list[dict]:
    files = sorted((output_root / "cases").glob("G0-P*-R*/MC*/*.json"))
    result = []
    for path in files:
        result.append(_read_json(path))
    return result


def _make_summaries(cases: list[dict]) -> tuple[list[dict], list[dict]]:
    groups = {}
    for case in cases:
        key = (case["path_id"], case["method"], case["attitude_variant"])
        groups.setdefault(key, []).append(case)
    summaries, paired = [], []
    for (path_id, method, variant), rows in sorted(groups.items()):
        for loss in ("huber", "squared"):
            evals = [row["evaluation_comparison"][loss] for row in rows]
            metrics = [row.get("metrics") or {} for row in evals]
            rmse = [item.get("position_3d_rmse_m") for item in metrics]
            validity = [item.get("valid_measurement_rate") for item in metrics]
            convergence = [(_huber_fit(row) if loss == "huber" else
                            row["calibration_comparison"]["squared_new"]).get("convergence_status")
                           == "CONVERGED" for row in rows]
            attainment = [
                bool(convergence[index] and metrics[index].get("valid_measurement_rate") is not None
                     and metrics[index]["valid_measurement_rate"] >= .99
                     and metrics[index].get("position_3d_rmse_m") is not None
                     and metrics[index]["position_3d_rmse_m"] <= 2.0)
                for index in range(len(rows))
            ]
            summaries.append({
                "path_id": path_id, "method": method, "attitude_variant": variant,
                "loss": loss, "planned_cases": len(rows),
                "converged_cases": sum(convergence),
                "finite_position_rmse": _stats(rmse),
                "validity_fraction": _stats(validity),
                "attained_2m_cases": sum(attainment),
                "attainment_rule": "converged AND valid_measurement_rate >=0.99 AND finite held-out segment 3D RMSE <=2 m",
            })
        deltas = [row["paired_position_rmse_difference_squared_minus_huber_m"] for row in rows]
        finite_delta = _finite(deltas)
        paired.append({
            "path_id": path_id, "method": method, "attitude_variant": variant,
            "planned_pairs": len(rows), "finite_paired_rmse_cases": len(finite_delta),
            "squared_minus_huber_rmse_m": _stats(finite_delta),
            "squared_lower_rmse_cases": sum(value < 0 for value in finite_delta),
            "equal_rmse_cases": sum(value == 0 for value in finite_delta),
            "squared_higher_rmse_cases": sum(value > 0 for value in finite_delta),
        })
    return summaries, paired


def _case_csv_rows(cases: list[dict]) -> list[dict]:
    rows = []
    for case in cases:
        calibration = case["calibration_comparison"]
        evaluation = case["evaluation_comparison"]
        huber_fit = calibration.get("huber_fresh", calibration.get("huber_reused"))
        squared_fit = calibration["squared_new"]
        h_metrics = evaluation["huber"].get("metrics") or {}
        s_metrics = evaluation["squared"].get("metrics") or {}
        hashes = case["input_hashes"]
        rows.append({
            "case_id": case["case_id"],
            "calibration_run_id": case["calibration_run_id"],
            "evaluation_run_id": case["evaluation_run_id"],
            "flight_repetition": int(case["calibration_run_id"].rsplit("R", 1)[1]),
            "path_id": case["path_id"], "mc_id": case["trial_index"],
            "method": case["method"], "attitude_variant": case["attitude_variant"],
            "scope": case["data_scope"],
            "huber_convergence": huber_fit.get("convergence_status"),
            "squared_convergence": squared_fit.get("convergence_status", squared_fit.get("status")),
            "huber_rank_deficient": (huber_fit.get("conditioning") or {}).get("rank_deficient"),
            "squared_rank_deficient": (squared_fit.get("conditioning") or {}).get("rank_deficient"),
            "huber_v0_rmse_m": h_metrics.get("position_3d_rmse_m"),
            "squared_v0_rmse_m": s_metrics.get("position_3d_rmse_m"),
            "squared_minus_huber_v0_rmse_m": case["paired_position_rmse_difference_squared_minus_huber_m"],
            "huber_v0_valid_measurement_rate": h_metrics.get("valid_measurement_rate"),
            "squared_v0_valid_measurement_rate": s_metrics.get("valid_measurement_rate"),
            "huber_2m_attained": bool(huber_fit.get("convergence_status") == "CONVERGED"
                                      and h_metrics.get("valid_measurement_rate") is not None
                                      and h_metrics["valid_measurement_rate"] >= .99
                                      and h_metrics.get("position_3d_rmse_m") is not None
                                      and h_metrics["position_3d_rmse_m"] <= 2.0),
            "squared_2m_attained": bool(squared_fit.get("convergence_status") == "CONVERGED"
                                        and s_metrics.get("valid_measurement_rate") is not None
                                        and s_metrics["valid_measurement_rate"] >= .99
                                        and s_metrics.get("position_3d_rmse_m") is not None
                                        and s_metrics["position_3d_rmse_m"] <= 2.0),
            "heldout_v0_pair_count": case["evaluation_pair_policy"]["heldout_selected_pair_count"],
            "huber_recomputed_vs_archived_rmse_delta_m": evaluation.get("archived_huber_reproduction_delta_m"),
            "huber_recomputed_vs_fresh_primary_rmse_delta_m": evaluation.get("fresh_primary_huber_reproduction_delta_m"),
            "input_image_pairs_sha256": hashes["image_pairs"],
            "input_camera_sensor_sha256": hashes["camera_sensor_json"],
            "input_drone_rtk_sha256": hashes["drone_rtk_source_jsonl"],
            "input_aligned_drone_rtk_sha256": hashes["drone_rtk_aligned_to_image_pairs"],
            "input_trial_config_sha256": hashes["trial_config_json"],
            "heldout_v0_pairs_sha256": hashes["heldout_v0_pair_set"],
            "heldout_v0_ground_truth_sha256": hashes["heldout_v0_ground_truth"],
            "heldout_v0_camera_truth_sha256": hashes["heldout_v0_camera_truth"],
            "detector_source_manifest_sha256": hashes["detector_source_manifest"],
            "paired_input_fingerprint": case["paired_input_fingerprint"],
            "huber_baseline_source_kind": case.get("huber_baseline_source_kind", "legacy_archived_huber"),
            "archived_huber_calibration_sha256": hashes.get("archived_huber_calibration"),
            "archived_huber_evaluation_sha256": hashes.get("archived_huber_evaluation"),
            "fresh_huber_calibration_sha256": hashes.get("fresh_huber_calibration"),
            "fresh_huber_evaluation_sha256": hashes.get("fresh_huber_evaluation"),
            "solver_sha256": hashes["current_solver"],
            "evaluator_sha256": hashes["current_evaluator"],
        })
    return rows


def _paired_delta_csv_rows(cases: list[dict]) -> list[dict]:
    """Return one explicit Huber/squared outcome row for every paired case."""
    rows = []
    for case in sorted(cases, key=lambda item: item["case_id"]):
        calibration = case["calibration_comparison"]
        evaluation = case["evaluation_comparison"]
        huber_fit = calibration.get("huber_fresh", calibration.get("huber_reused"))
        squared_fit = calibration["squared_new"]
        h_metrics = evaluation["huber"].get("metrics") or {}
        s_metrics = evaluation["squared"].get("metrics") or {}
        case_row = _case_csv_rows([case])[0]
        rows.append({
            "case_id": case["case_id"],
            "calibration_run_id": case["calibration_run_id"],
            "evaluation_run_id": case["evaluation_run_id"],
            "flight_repetition": case_row["flight_repetition"],
            "path_id": case["path_id"], "mc_id": case["trial_index"],
            "method": case["method"], "attitude_variant": case["attitude_variant"],
            "scope": case["data_scope"],
            "paired_input_fingerprint": case["paired_input_fingerprint"],
            "huber_convergence": huber_fit.get("convergence_status"),
            "squared_convergence": squared_fit.get("convergence_status", squared_fit.get("status")),
            "huber_rank_deficient": (huber_fit.get("conditioning") or {}).get("rank_deficient"),
            "squared_rank_deficient": (squared_fit.get("conditioning") or {}).get("rank_deficient"),
            "huber_v0_rmse_m": h_metrics.get("position_3d_rmse_m"),
            "squared_v0_rmse_m": s_metrics.get("position_3d_rmse_m"),
            "squared_minus_huber_v0_rmse_m": case["paired_position_rmse_difference_squared_minus_huber_m"],
            "huber_v0_valid_measurement_rate": h_metrics.get("valid_measurement_rate"),
            "squared_v0_valid_measurement_rate": s_metrics.get("valid_measurement_rate"),
            "huber_2m_attained": case_row["huber_2m_attained"],
            "squared_2m_attained": case_row["squared_2m_attained"],
            "heldout_v0_pair_count": case["evaluation_pair_policy"]["heldout_selected_pair_count"],
        })
    return rows


def _case_result_path(output_root: Path, case: dict) -> Path:
    return (output_root / "cases" / case["calibration_run_id"]
            / f"MC{case['trial_index']:03d}"
            / f"{case['method']}__{case['attitude_variant']}.json")


def _input_hash_manifest_rows(output_root: Path, cases: list[dict]) -> list[dict]:
    """Bind each paired fit identity to its source hashes and saved result record."""
    manifest_rows = []
    for case in sorted(cases, key=lambda item: item["case_id"]):
        result_path = _case_result_path(output_root, case)
        input_hashes = dict(sorted(case["input_hashes"].items()))
        squared_result = case["calibration_comparison"]["squared_new"]
        huber_hash = input_hashes.get("fresh_huber_calibration", input_hashes.get("archived_huber_calibration"))
        baseline_kind = case.get("huber_baseline_source_kind", "legacy_archived_huber")
        manifest_rows.append({
            "case_id": case["case_id"],
            "calibration_run_id": case["calibration_run_id"],
            "evaluation_run_id": case["evaluation_run_id"],
            "trial_index": case["trial_index"],
            "method": case["method"],
            "attitude_variant": case["attitude_variant"],
            "data_scope": case["data_scope"],
            "image_loss_pair": list(case["image_loss_pair"]),
            "paired_input_fingerprint": case["paired_input_fingerprint"],
            "fit_input_hashes_sha256": _canonical_hash(input_hashes),
            "fit_input_hashes": input_hashes,
            "fit_result_identities": {
                "huber": {
                    "result_sha256": huber_hash,
                    "hash_kind": "fresh_raw39_calibration_result_file_sha256"
                        if baseline_kind == "fresh_raw39_primary_huber"
                        else "archived_calibration_result_file_sha256",
                },
                "squared": {
                    "result_sha256": _canonical_hash(squared_result),
                    "hash_kind": "canonical_json_sha256_of_squared_new_result",
                },
            },
            "case_result_locator": str(result_path.relative_to(output_root)),
            "case_result_sha256": _sha256(result_path),
        })
    return manifest_rows


def _write_review_gate_exports(output_root: Path, cases: list[dict]) -> dict[str, str]:
    """Write deterministic, additive exports for the MDPI reviewer gate."""
    ordered_cases = sorted(cases, key=lambda item: item["case_id"])
    case_metrics_path = output_root / "case_metrics.csv"
    paired_deltas_path = output_root / "paired_deltas.csv"
    input_manifest_path = output_root / "input_hash_manifest.json"
    _write_csv(case_metrics_path, _case_csv_rows(ordered_cases))
    _write_csv(paired_deltas_path, _paired_delta_csv_rows(ordered_cases))
    input_manifest = {
        "schema_version": "paired_image_loss_input_hash_manifest_v1",
        "case_count": len(ordered_cases),
        "hash_binding_contract": (
            "Each case binds its paired Huber/squared identity, all recorded input SHA-256 values, "
            "both fit result identities, and the saved per-case result JSON SHA-256."
        ),
        "generated_artifacts_sha256": {
            "case_metrics.csv": _sha256(case_metrics_path),
            "paired_deltas.csv": _sha256(paired_deltas_path),
        },
        "cases": _input_hash_manifest_rows(output_root, ordered_cases),
    }
    _replace_json(input_manifest_path, input_manifest)
    return {
        "case_metrics_sha256": _sha256(case_metrics_path),
        "paired_deltas_sha256": _sha256(paired_deltas_path),
        "input_hash_manifest_sha256": _sha256(input_manifest_path),
    }


def _write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    fields = list(rows[0])
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + f".tmp-{os.getpid()}")
    with temporary.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def run_fresh_raw39(workers: int, max_groups: int | None = 1, *,
                    raw39_run_root: Path, output_root: Path,
                    detector_source_manifest_path: Path,
                    run_full_mc20: bool = False) -> dict:
    """Compare fresh raw39 Huber fits with squared fits after the full gate."""
    if run_full_mc20 and max_groups is not None:
        raise ValueError("--run-full-mc20 and --max-groups are mutually exclusive")
    if not run_full_mc20 and (max_groups is None or max_groups < 1):
        raise ValueError("without --run-full-mc20, use a bounded positive --max-groups")
    context = _fresh_run_context(raw39_run_root)
    output_root = Path(output_root).resolve()
    manifest_path = Path(detector_source_manifest_path).resolve()
    for path in (context["run_root"], context["analysis_base"], context["primary_root"],
                 context["raw_root"], context["observations_root"], context["gt_root"]):
        require_separate_output(path, output_root)
    if not manifest_path.is_file():
        raise FileNotFoundError(f"fresh detector-source manifest is required: {manifest_path}")
    detector_manifest, detector_dirs = _validate_fresh_detector_manifest(context, manifest_path)
    detector_manifest_sha = _sha256(manifest_path)
    primary_validation = _verify_fresh_primary(context, detector_manifest)
    status, slots = raw_source_slots(context["raw_root"], fresh_qc=False)
    required = _required_detector_runs()
    if set(required) - set(detector_dirs):
        raise ValueError("fresh detector manifest omits one or more G0 calibration/held-out runs")
    protocol = _read_json(context["protocol_path"])
    v0_data = _load_fresh_v0_data(context, primary_validation, slots, detector_dirs)
    groups, raw_source_manifest = _prepare_fresh_groups(
        context, primary_validation, detector_manifest, detector_dirs, slots, v0_data,
        detector_manifest_sha)
    if len(groups) != 500:
        raise ValueError(f"fresh raw39 Huber matrix differs from 500 G0 path/repetition/MC groups: {len(groups)}")

    output_root.mkdir(parents=True, exist_ok=True)
    _atomic_text(output_root / "METHOD_CONTRACT.md", METHOD_CONTRACT)
    preflight = {
        "schema_version": "paired_image_loss_fresh_raw39_preflight_v1",
        "status": "PASS",
        "analysis_id": context["contract"].get("analysis_id"),
        "baseline_kind": "fresh_raw39_primary_huber",
        "legacy_huber_cache_fallback": False,
        "raw39_run_root_label": context["run_root"].name,
        "analysis_root_label": context["analysis_base"].name,
        "primary_root_relative_to_analysis_root": str(context["primary_root"].relative_to(context["analysis_base"])),
        "analysis_contract_sha256": primary_validation["contract_sha256"],
        "analysis_freeze_sha256": primary_validation["freeze_sha256"],
        "replay_input_freeze_sha256": _sha256(context["replay_freeze_path"]),
        "detector_source_manifest_sha256": detector_manifest_sha,
        "detector_source_id": detector_manifest["source_id"],
        "detector_model": detector_manifest["detector"],
        "detector_attempt_count": len(detector_dirs),
        "huber_case_directories_checked": len(groups) * len(METHODS) * len(VARIANTS),
        "fresh_huber_case_checksums_passed": True,
        "selected_pair_ids_match_fresh_huber_results": True,
        "sensor_rtk_and_trial_config_hashes_passed": True,
        "heldout_v0_policy": context["contract"]["evaluation_pair_policy"],
        "heldout_ground_truth_policy": context["contract"]["ground_truth_authority"],
        "ground_truth_manifest_sha256": primary_validation["gt_manifest_sha256"],
        "coordinate_contract": {
            "image_observations": "left/right OpenCV optical RDF [u,v] pixels",
            "camera_centers_rtk_and_truth": "world ENU [east,north,up] metres",
            "heldout_gt_conversion": "none; original bag-derived raw_state_index view",
        },
        "matrix": {"paths": list(PATHS), "repetitions": list(REPETITIONS),
                   "trial_indices": list(MC_IDS), "methods": list(METHODS),
                   "attitude_variants": list(VARIANTS), "fit_case_count": 3000,
                   "source_group_count": len(groups), "calibration_scope": SCOPE,
                   "heldout_evaluation_scope": "all_science"},
        "raw_source_manifest": raw_source_manifest,
        "heldout_v0_inputs": {
            run_id: {"both_detected_science_pair_count": len(data["pairs"]),
                     "pair_ids_sha256": data["pair_sha256"],
                     "gt_sha256": data["gt_sha256"],
                     "gt_receipt_sha256": data["gt_receipt_sha256"],
                     "source_raw_state_index_sha256": data["gt_source_raw_state_index_sha256"],
                     "camera_truth_sha256": data["camera_truth_sha256"]}
            for run_id, data in v0_data.items()},
        "case_input_group_hashes": [
            {"run_id": group["run_id"], "trial_index": group["trial"],
             "input_locators": group["input_locators"], "input_hashes": group["input_hashes"],
             "selected_pair_count": group["selected_pair_count"],
             "fresh_huber_result_sha256": {
                 f"{method}__{variant}": group["huber"][(method, variant)]["calibration_sha256"]
                 for method in METHODS for variant in VARIANTS}}
            for group in groups],
    }
    preflight_path = output_root / "preflight.json"
    if preflight_path.exists() and _read_json(preflight_path) != preflight:
        raise ValueError("existing fresh raw39 preflight differs from current source evidence")
    preflight_sha = _atomic_json(preflight_path, preflight)
    import numpy
    import scipy
    current_solver = Path(__file__).with_name("calibration_solver.py")
    current_evaluator = Path(__file__).with_name("analyze_campaign.py")
    existing = _read_json(output_root / "run_manifest.json") if (output_root / "run_manifest.json").exists() else None
    existing_case_files = list((output_root / "cases").glob("G0-P*-R*/MC*/*.json"))
    if existing_case_files and (existing is None
            or existing.get("baseline_kind") != "fresh_raw39_primary_huber"):
        raise ValueError("existing case cache is not bound to the fresh raw39 Huber baseline")
    manifest = {
        "schema_version": "paired_image_loss_run_manifest_v2",
        "status": "RUNNING",
        "analysis_id": f"{context['contract'].get('analysis_id')}_fresh_huber_loss_sensitivity",
        "analysis_question": "Under the same fresh raw39 Huber calibration inputs, how do squared image residual fits compare on all synchronized held-out V0 science pairs?",
        "baseline_kind": "fresh_raw39_primary_huber",
        "legacy_huber_cache_fallback": False,
        "exact_command": "python3 -B campaigns/stereo_v1_1/run_image_loss_sensitivity.py --raw39-run-root <RUN_ROOT> --detector-source-manifest <RUN_ROOT>/analysis/detector_source_manifest.json --output-root <OUTPUT_ROOT> --max-groups <N>",
        "full_run_command": "python3 -B campaigns/stereo_v1_1/run_image_loss_sensitivity.py --raw39-run-root <RUN_ROOT> --detector-source-manifest <RUN_ROOT>/analysis/detector_source_manifest.json --output-root <OUTPUT_ROOT> --run-full-mc20 --workers 4",
        "raw39_run_root_label": context["run_root"].name,
        "analysis_root_label": context["analysis_base"].name,
        "primary_root_relative_to_analysis_root": str(context["primary_root"].relative_to(context["analysis_base"])),
        "detector_source_manifest_sha256": detector_manifest_sha,
        "detector_source_manifest_locator": (str(manifest_path.relative_to(context["run_root"]))
                                               if manifest_path.is_relative_to(context["run_root"])
                                               else "external-manifest-located-by-sha256"),
        "runtime": {"python": platform.python_version(), "executable": sys.executable,
                    "numpy": numpy.__version__, "scipy": scipy.__version__,
                    "platform": platform.platform(),
                    "thread_environment": {name: os.environ.get(name) for name in
                        ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")}},
        "source_hashes": {"runner": _sha256(Path(__file__)),
                          "solver": _sha256(current_solver), "evaluator": _sha256(current_evaluator),
                          "preflight": preflight_sha, "detector_source_manifest": detector_manifest_sha,
                          "analysis_contract": primary_validation["contract_sha256"],
                          "analysis_freeze": primary_validation["freeze_sha256"],
                          "replay_input_freeze": _sha256(context["replay_freeze_path"]),
                          "raw39_primary_huber_algorithm_solver": primary_validation["freeze"]["algorithm_sha256"]["calibration_solver.py"]},
        "comparison": {"baseline": "fresh Huber calibration fits from this raw39 primary analysis and detector replay admission",
                       "new_arm": "squared image loss fitted with the same frozen solver on identical fresh inputs",
                       "evaluation": "both fits evaluated on all synchronized both-detected held-out G0 V0 science pairs and the frozen bag-derived GT views",
                       "sensor_regenerated": False, "detector_inference_repeated": False,
                       "flight_or_simulator_rerun": False, "detector_training": False,
                       "detector_source_manifest_required": True, "full_mc20_opt_in": True,
                       "case_count_expected": 3000, "groups_expected": len(groups),
                       "workers": workers, "preflight_status": "PASS"},
    }
    if existing and (existing.get("source_hashes") != manifest["source_hashes"]
                     or existing.get("analysis_id") != manifest["analysis_id"]):
        raise ValueError("existing output root uses different fresh raw39 evidence; choose a new output root")
    _replace_json(output_root / "run_manifest.json", manifest)
    if max_groups is not None:
        groups = groups[:max_groups]
    pending_groups = []
    for group in groups:
        pending = []
        for method in METHODS:
            for variant in VARIANTS:
                case_path = _case_output_path(output_root, group, method, variant)
                if case_path.is_file():
                    saved = _read_json(case_path)
                    if (saved.get("huber_baseline_source_kind") != "fresh_raw39_primary_huber"
                            or saved.get("input_hashes", {}).get("fresh_huber_calibration")
                               != group["huber"][(method, variant)]["calibration_sha256"]
                            or saved.get("input_hashes", {}).get("image_pairs") != group["input_hashes"]["image_pairs"]
                            or saved.get("input_hashes", {}).get("heldout_v0_pair_set") != group["v0"]["pair_sha256"]
                            or saved.get("method") != method or saved.get("attitude_variant") != variant):
                        raise FileExistsError(f"existing fresh raw39 case identity differs: {case_path}")
                    continue
                pending.append((method, variant))
        if pending:
            pending_groups.append(group)
    started, completed_groups = time.monotonic(), 0

    def commit(group: dict, items: list[dict]) -> None:
        nonlocal completed_groups
        by_key = {(row["method"], row["variant"]): row for row in items}
        for method in METHODS:
            for variant in VARIANTS:
                case_path = _case_output_path(output_root, group, method, variant)
                if case_path.exists():
                    continue
                _atomic_json(case_path, _fresh_case_payload(
                    group, method, variant, by_key[(method, variant)], group["v0"], protocol))
        completed_groups += 1
        if completed_groups % 10 == 0:
            print(f"completed fresh raw39 groups {completed_groups}/{len(pending_groups)}", flush=True)

    if workers <= 1:
        for group in pending_groups:
            commit(group, _worker(group))
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
            future_map = {pool.submit(_worker, group): group for group in pending_groups}
            for future in concurrent.futures.as_completed(future_map):
                commit(future_map[future], future.result())
    all_cases = _read_case_results(output_root)
    summaries, paired = _make_summaries(all_cases)
    _replace_json(output_root / "group_summary.json", {"groups": summaries})
    _replace_json(output_root / "paired_summary.json", {"groups": paired})
    _write_csv(output_root / "case_summary.csv", _case_csv_rows(all_cases))
    _write_csv(output_root / "group_summary.csv", summaries)
    _write_csv(output_root / "paired_summary.csv", paired)
    gate_hashes = _write_review_gate_exports(output_root, all_cases)
    expected = 3000 if run_full_mc20 else max_groups * len(METHODS) * len(VARIANTS)
    complete = len(all_cases) >= expected
    manifest.update({"status": "COMPLETE" if complete and run_full_mc20 else "PARTIAL",
                     "completed_case_count": len(all_cases),
                     "case_file_counts": {"case_files": len(all_cases),
                         "expected_for_this_invocation": expected,
                         "squared_solver_exceptions": sum(
                             row["calibration_comparison"]["squared_new"].get("status") == "EXCEPTION"
                             for row in all_cases)},
                     "elapsed_seconds_this_invocation": time.monotonic() - started,
                     "group_summary_sha256": _sha256(output_root / "group_summary.json"),
                     "paired_summary_sha256": _sha256(output_root / "paired_summary.json"),
                     **gate_hashes})
    _replace_json(output_root / "run_manifest.json", manifest)
    return manifest


def run(workers: int, max_groups: int | None = 1, *,
        campaign_root: Path = CAMPAIGN_ROOT, analysis_root: Path = ANALYSIS_ROOT,
        output_root: Path = OUTPUT_ROOT, detector_root: Path | None = None,
        detector_source_manifest_path: Path | None = None,
        ground_truth_root: Path | None = None, run_full_mc20: bool = False) -> dict:
    campaign_root = campaign_root.resolve()
    analysis_root = analysis_root.resolve()
    output_root = output_root.resolve()
    detector_root = (detector_root or campaign_root).resolve()
    if detector_source_manifest_path is None:
        raise ValueError("an explicit --detector-source-manifest is required")
    detector_source_manifest_path = detector_source_manifest_path.resolve()
    ground_truth_root = ground_truth_root.resolve() if ground_truth_root is not None else None
    if run_full_mc20 and max_groups is not None:
        raise ValueError("--run-full-mc20 and --max-groups are mutually exclusive")
    if not run_full_mc20 and (max_groups is None or max_groups < 1):
        raise ValueError("without --run-full-mc20, use a bounded positive --max-groups")
    from campaigns.stereo_v1_1.analysis_inputs import require_separate_output
    require_separate_output(campaign_root, output_root)
    require_separate_output(analysis_root, output_root)
    require_separate_output(detector_root, output_root)
    output_root.mkdir(parents=True, exist_ok=True)
    _atomic_text(output_root / "METHOD_CONTRACT.md", METHOD_CONTRACT)
    status, slots = analysis._status_slots(campaign_root)
    protocol, source_protocol = analysis._load_analysis_protocol(campaign_root, status)
    freeze_path = analysis_root / "analysis_freeze.json"
    run_manifest_path = analysis_root / "analysis_run_manifest.json"
    freeze = _read_json(freeze_path)
    archived_run_manifest = _read_json(run_manifest_path)
    if freeze.get("status") != "FROZEN_BEFORE_V0_POSITION_EVALUATION":
        raise ValueError("archived original Huber analysis is not frozen before V0 evaluation")
    frozen_protocol_path = campaign_root / "frozen_protocol/v1_2_specification.json"
    if (frozen_protocol_path.exists()
            and freeze.get("source_protocol", {}).get("sha256") != _sha256(frozen_protocol_path)):
        raise ValueError("source protocol hash differs from archived analysis freeze")
    if int(freeze.get("mc_trial_count", 0)) != 100:
        raise ValueError("archived Huber source is not the expected MC100 analysis")
    detector_manifest, detector_dirs = _validate_detector_manifest(
        detector_source_manifest_path, campaign_root, detector_root, slots)
    detector_manifest_sha256 = _sha256(detector_source_manifest_path)
    huber_detector_binding = _verify_huber_detector_provenance(
        campaign_root, slots, archived_run_manifest, detector_manifest,
        detector_manifest_sha256)
    v0_data = _load_v0_data(campaign_root, ground_truth_root, slots, protocol, detector_dirs)
    groups, raw_source_manifest = _prepare_groups(
        campaign_root, analysis_root, detector_root, slots, protocol, v0_data,
        detector_dirs, detector_manifest, detector_manifest_sha256)
    if len(groups) != 500:
        raise ValueError(f"expected 500 path/repetition/MC groups, got {len(groups)}")

    preflight = {
        "schema_version": "paired_image_loss_preflight_v1",
        "status": "PASS",
        "analysis_id": archived_run_manifest.get("analysis_id", analysis_root.name),
        "historical_s2_recovery": False,
        "source_campaign_root_label": campaign_root.name,
        "archived_analysis_root_label": analysis_root.name,
        "detector_source_manifest_sha256": detector_manifest_sha256,
        "huber_detector_source_binding": huber_detector_binding,
        "detector_source_id": detector_manifest["source_id"],
        "detector_model": detector_manifest["detector"],
        "detector_observation_root_label": detector_root.name,
        "archived_analysis_freeze_sha256": _sha256(freeze_path),
        "archived_run_manifest_sha256": _sha256(run_manifest_path),
        "source_protocol": source_protocol,
        "matrix": {"paths": list(PATHS), "repetitions": list(REPETITIONS),
                   "trial_indices": list(MC_IDS), "methods": list(METHODS),
                   "attitude_variants": list(VARIANTS), "fit_case_count": 3000,
                   "source_group_count": len(groups), "data_scope": SCOPE},
        "frozen_huber_input_source": {
            "status": freeze.get("status"), "solver_sha256": freeze.get("algorithm_sha256", {}).get("calibration_solver.py"),
            "source_analysis_solver_sha256": archived_run_manifest.get("code_sha256", {}).get("calibration_solver.py"),
            "analysis_freeze_robust_loss": freeze.get("robust_loss"),
            "huber_cases_checked": len(groups) * len(METHODS) * len(VARIANTS),
            "all_case_calibration_and_evaluation_checksums_passed": True,
            "selected_pair_ids_match_huber_case_results": True,
            "sensor_and_rtk_source_hashes_match_trial_config": True,
            "representative_current_huber_numeric_reproduction": "exact numeric fit match checked for G0-P0-R01/MC000/B/RPY_IMU; additive result fields can differ",
            "runtime_note": "Archived environment NumPy 1.24.4/SciPy 1.8.0; current runtime recorded in run manifest. Numerical compatibility check is representative, not an all-case Huber rerun.",
        },
        "raw_source_manifest": raw_source_manifest,
        "v0_evaluation_inputs": {
            run_id: {"selected_pair_count": len(data["pairs"]),
                     "selected_pair_ids_sha256": data["pair_sha256"],
                     "selection_sha256": _canonical_hash(data["selection"]),
                     "ground_truth_sha256": data["gt_sha256"],
                     "camera_truth_sha256": data["camera_truth_sha256"],
                     "source_pair_file_hashes": data["pair_source_files"]}
            for run_id, data in v0_data.items()
        },
        "case_input_group_hashes": [
            {"run_id": group["run_id"], "trial_index": group["trial"],
             "input_locators": group["input_locators"],
             "input_hashes": group["input_hashes"],
             "selected_pair_count": group["selected_pair_count"],
             "huber_case_hashes": {
                 f"{method}__{variant}": {
                     "calibration": group["huber"][(method, variant)]["calibration_sha256"],
                     "evaluation": group["huber"][(method, variant)]["evaluation_sha256"],
                 } for method in METHODS for variant in VARIANTS
             }} for group in groups
        ],
    }
    preflight_path = output_root / "preflight.json"
    if preflight_path.exists() and _read_json(preflight_path) != preflight:
        raise ValueError("existing preflight differs from current source evidence")
    preflight_hash = _atomic_json(preflight_path, preflight)

    current_solver_path = Path(__file__).with_name("calibration_solver.py")
    current_evaluator_path = Path(__file__).with_name("analyze_campaign.py")
    source_script_hash = _sha256(Path(__file__))
    import numpy
    import scipy
    existing_manifest = _read_json(output_root / "run_manifest.json") if (output_root / "run_manifest.json").exists() else None
    manifest = {
        "schema_version": "paired_image_loss_run_manifest_v1",
        "status": "RUNNING",
        "analysis_id": "paper_review_resolution_20261110_loss_sensitivity",
        "analysis_question": "Under the same frozen G0 sensor/image inputs, how do squared image residuals compare with archived Huber calibration on held-out V0 metrics?",
        "not_historical_s2_recovery": True,
        "exact_command": " ".join(["python3", "-B", "campaigns/stereo_v1_1/run_image_loss_sensitivity.py",
                                      "--campaign-root", "<CAMPAIGN_ROOT>",
                                      "--analysis-root", "<MATCHING_HUBER_ANALYSIS_ROOT>",
                                      "--detector-observations-root", "<DETECTOR_ROOT>",
                                      "--detector-source-manifest", "<MANIFEST_JSON>",
                                      "--output-root", "<OUTPUT_ROOT>", "--workers", str(workers)]
                                     + (["--run-full-mc20"] if run_full_mc20 else
                                        ["--max-groups", str(max_groups)])),
        "campaign_root_label": campaign_root.name,
        "analysis_root_label": analysis_root.name,
        "detector_observations_root_label": detector_root.name,
        "detector_source_manifest_sha256": detector_manifest_sha256,
        "detector_source_manifest_locator": (
            str(detector_source_manifest_path.relative_to(output_root))
            if detector_source_manifest_path.is_relative_to(output_root)
            else "external-manifest-located-by-sha256"),
        "full_run_command": "python3 -B campaigns/stereo_v1_1/run_image_loss_sensitivity.py --run-full-mc20 --workers 4 --campaign-root <CAMPAIGN_ROOT> --analysis-root <MATCHING_HUBER_ANALYSIS_ROOT> --detector-observations-root <DETECTOR_ROOT> --detector-source-manifest <DETECTOR_MANIFEST> --output-root <OUTPUT_ROOT>",
        "runtime": {"python": platform.python_version(), "executable": sys.executable,
                    "numpy": numpy.__version__, "scipy": scipy.__version__,
                    "platform": platform.platform(),
                    "thread_environment": {name: os.environ.get(name) for name in
                                           ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")},
                    "warning": "System SciPy 1.8.0 declares NumPy<1.25; runtime NumPy compatibility warning occurred. The archived environment used NumPy 1.24.4/SciPy 1.8.0." if scipy.__version__ == "1.8.0" and numpy.__version__ != "1.24.4" else None},
        "source_hashes": {"runner": source_script_hash,
                          "solver": _sha256(current_solver_path),
                          "evaluator": _sha256(current_evaluator_path),
                          "preflight": preflight_hash,
                          "detector_source_manifest": detector_manifest_sha256,
                          "frozen_huber_solver": freeze.get("algorithm_sha256", {}).get("calibration_solver.py"),
                          "frozen_analysis_freeze": _sha256(freeze_path),
                          "frozen_analysis_run_manifest": _sha256(run_manifest_path)},
        "comparison": {"baseline": "archived Huber calibration outputs after checksum/identity gate",
                       "new_arm": "squared image loss fitted with current solver on the same archived inputs",
                       "evaluation": "both arms recomputed with existing evaluator on identical held-out matched_200 V0 pairs",
                       "sensor_regenerated": False, "flight_or_simulator_rerun": False,
                       "detector_source_manifest_required": True, "full_mc20_opt_in": True,
                       "case_count_expected": 3000, "groups_expected": len(groups),
                       "workers": workers, "preflight_status": "PASS"},
    }
    if existing_manifest:
        if (existing_manifest.get("source_hashes") != manifest["source_hashes"]
                or existing_manifest.get("analysis_id") != manifest["analysis_id"]):
            raise ValueError("existing run manifest uses different source evidence; use a new output root")
    _replace_json(output_root / "run_manifest.json", manifest)

    if max_groups is not None:
        groups = groups[:max_groups]
    pending_groups = []
    for group in groups:
        pending = []
        for method in METHODS:
            for variant in VARIANTS:
                output_path = _case_output_path(output_root, group, method, variant)
                if output_path.exists():
                    saved = _read_json(output_path)
                    if (saved.get("input_hashes", {}).get("image_pairs") != group["input_hashes"]["image_pairs"]
                            or saved.get("input_hashes", {}).get("camera_sensor_json") != group["input_hashes"]["camera_sensor_json"]
                            or saved.get("input_hashes", {}).get("drone_rtk_aligned_to_image_pairs") != group["input_hashes"]["drone_rtk_aligned_to_image_pairs"]
                            or saved.get("input_hashes", {}).get("current_solver") != _sha256(current_solver_path)
                            or saved.get("input_hashes", {}).get("heldout_v0_pair_set") != v0_data[group["v0_run_id"]]["pair_sha256"]
                            or saved.get("method") != method or saved.get("attitude_variant") != variant):
                        raise FileExistsError(f"existing case output identity differs: {output_path}")
                    continue
                pending.append((method, variant))
        if pending:
            pending_groups.append((group, pending))

    started = time.monotonic()
    completed_groups = 0
    if workers <= 1:
        iterator = ((group, _worker(group)) for group, _pending in pending_groups)
        for group, items in iterator:
            items_by_key = {(item["method"], item["variant"]): item for item in items}
            for method, variant in ((m, v) for m in METHODS for v in VARIANTS):
                path = _case_output_path(output_root, group, method, variant)
                if path.exists():
                    continue
                v0 = v0_data[group["v0_run_id"]]
                payload = _case_payload(group, method, variant, items_by_key[(method, variant)], v0, protocol)
                _atomic_json(path, payload)
            completed_groups += 1
            if completed_groups % 10 == 0:
                print(f"completed groups {completed_groups}/{len(pending_groups)}", flush=True)
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
            future_map = {pool.submit(_worker, group): group for group, _pending in pending_groups}
            for future in concurrent.futures.as_completed(future_map):
                group = future_map[future]
                items = future.result()
                items_by_key = {(item["method"], item["variant"]): item for item in items}
                for method, variant in ((m, v) for m in METHODS for v in VARIANTS):
                    path = _case_output_path(output_root, group, method, variant)
                    if path.exists():
                        continue
                    v0 = v0_data[group["v0_run_id"]]
                    payload = _case_payload(group, method, variant, items_by_key[(method, variant)], v0, protocol)
                    _atomic_json(path, payload)
                completed_groups += 1
                if completed_groups % 10 == 0:
                    print(f"completed groups {completed_groups}/{len(pending_groups)}", flush=True)

    all_cases = _read_case_results(output_root)
    summaries, paired = _make_summaries(all_cases)
    case_rows = _case_csv_rows(all_cases)
    _replace_json(output_root / "group_summary.json", {"groups": summaries})
    _replace_json(output_root / "paired_summary.json", {"groups": paired})
    _write_csv(output_root / "case_summary.csv", case_rows)
    _write_csv(output_root / "group_summary.csv", summaries)
    _write_csv(output_root / "paired_summary.csv", paired)
    review_gate_hashes = _write_review_gate_exports(output_root, all_cases)
    expected = 3000 if run_full_mc20 else max_groups * len(METHODS) * len(VARIANTS)
    complete = len(all_cases) >= expected
    counts = {"case_files": len(all_cases), "expected_for_this_invocation": expected,
              "squared_solver_exceptions": sum(
                  row["calibration_comparison"]["squared_new"].get("status") == "EXCEPTION"
                  for row in all_cases)}
    manifest.update({"status": "COMPLETE" if complete and run_full_mc20 else "PARTIAL",
                     "completed_case_count": len(all_cases), "case_file_counts": counts,
                     "elapsed_seconds_this_invocation": time.monotonic() - started,
                     "group_summary_sha256": _sha256(output_root / "group_summary.json"),
                     "paired_summary_sha256": _sha256(output_root / "paired_summary.json"),
                     **review_gate_hashes})
    _replace_json(output_root / "run_manifest.json", manifest)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(
        description=("Compare fresh raw39 primary Huber baselines with paired squared fits, "
                     "or use the separate legacy frozen-Huber route. The fresh route verifies "
                     "analysis/primary, replay admissions, and an explicit fresh-detector manifest "
                     "before any squared fit."))
    parser.add_argument("--raw39-run-root", type=Path, default=None,
                        help="fresh raw39 handoff root containing analysis/analysis_contract.json, replay freeze, and analysis/primary")
    parser.add_argument("--campaign-root", type=Path, default=CAMPAIGN_ROOT)
    parser.add_argument("--analysis-root", type=Path, default=ANALYSIS_ROOT)
    parser.add_argument("--output-root", type=Path, default=OUTPUT_ROOT)
    parser.add_argument("--detector-observations-root", type=Path, default=None)
    parser.add_argument("--detector-source-manifest", type=Path, default=None)
    parser.add_argument("--ground-truth-root", type=Path, default=None)
    parser.add_argument("--build-detector-source-manifest", action="store_true",
                        help="build a detector manifest from fresh raw39 replay admissions when --raw39-run-root is set; otherwise build the legacy manifest")
    parser.add_argument("--run-full-mc20", action="store_true",
                        help="opt in to the complete 3,000-case paired matrix")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--max-groups", type=int, default=None,
                        help="bounded smoke/resume limit; leaves status PARTIAL")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")
    if args.max_groups is not None and args.max_groups < 1:
        parser.error("--max-groups must be positive")
    campaign_root = args.campaign_root.resolve()
    output_root = args.output_root.resolve()
    if args.raw39_run_root is not None:
        if args.detector_observations_root is not None or args.ground_truth_root is not None:
            parser.error("the fresh raw39 route resolves detector observations and GT from its analysis contract")
        if args.build_detector_source_manifest:
            try:
                target, source_manifest = _build_fresh_detector_manifest(
                    args.raw39_run_root, args.detector_source_manifest)
            except (FileNotFoundError, ValueError) as exc:
                parser.error(str(exc))
            digest = _sha256(target)
            print(json.dumps({"status": "FRESH_RAW39_DETECTOR_MANIFEST_READY",
                              "path": str(target), "sha256": digest,
                              "analysis_id": source_manifest["analysis_id"],
                              "run_count": len(source_manifest["run_sources"]),
                              "detector": source_manifest["detector"]}, ensure_ascii=False))
            return 0
        if args.detector_source_manifest is None:
            parser.error("fresh raw39 route requires --detector-source-manifest (build it first)")
        if args.run_full_mc20 and args.max_groups is not None:
            parser.error("--run-full-mc20 and --max-groups are mutually exclusive")
        max_groups = args.max_groups
        if not args.run_full_mc20 and max_groups is None:
            max_groups = 1
        manifest = run_fresh_raw39(
            args.workers, max_groups, raw39_run_root=args.raw39_run_root,
            output_root=output_root,
            detector_source_manifest_path=args.detector_source_manifest,
            run_full_mc20=args.run_full_mc20)
        print(json.dumps({key: manifest.get(key) for key in
                          ("status", "completed_case_count", "case_file_counts",
                           "elapsed_seconds_this_invocation", "baseline_kind")}, ensure_ascii=False))
        return 0
    detector_root = (args.detector_observations_root or campaign_root).resolve()
    if args.build_detector_source_manifest:
        status, slots = analysis._status_slots(campaign_root)
        source_manifest = _build_detector_manifest(campaign_root, detector_root, slots)
        target = args.detector_source_manifest or (output_root / "detector_source_manifest.json")
        target = target.resolve()
        if not target.is_relative_to(output_root):
            parser.error("built detector-source manifest must be written inside --output-root")
        output_root.mkdir(parents=True, exist_ok=True)
        digest = _atomic_json(target, source_manifest)
        print(json.dumps({"status": "DETECTOR_MANIFEST_READY", "path_relative_to_output_root": str(target.relative_to(output_root)),
                          "sha256": digest, "detector": source_manifest["detector"],
                          "run_count": len(source_manifest["run_sources"])}, ensure_ascii=False))
        return 0
    if args.detector_source_manifest is None:
        parser.error("--detector-source-manifest is required (or use --build-detector-source-manifest first)")
    if args.run_full_mc20 and args.max_groups is not None:
        parser.error("--run-full-mc20 and --max-groups are mutually exclusive")
    max_groups = args.max_groups
    if not args.run_full_mc20 and max_groups is None:
        max_groups = 1
    manifest = run(
        args.workers, max_groups,
        campaign_root=campaign_root,
        analysis_root=args.analysis_root,
        output_root=output_root,
        detector_root=detector_root,
        detector_source_manifest_path=args.detector_source_manifest,
        ground_truth_root=args.ground_truth_root,
        run_full_mc20=args.run_full_mc20,
    )
    print(json.dumps({key: manifest.get(key) for key in
                      ("status", "completed_case_count", "case_file_counts",
                       "elapsed_seconds_this_invocation")}, ensure_ascii=False))
    return 0 if manifest.get("status") == "COMPLETE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
