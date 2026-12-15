#!/usr/bin/env python3
"""Offline initial-yaw sensitivity for archived or explicitly frozen replay inputs.

Legacy output roots retain the archived fixed-detection analysis. A
reviewer_gate_runs output requires a hash-bound replacement-detector replay
manifest; its calibration and V0 pixels come only from that replay. No
Gazebo/PX4 flight or sensor draw is generated, and V0 GT is consumed only after
triangulation.
"""
from __future__ import annotations

import csv
import argparse
import datetime as dt
import hashlib
import importlib.util
import itertools
import json
import math
import os
import platform
import re
import statistics
import sys
import zipfile
from pathlib import Path


def find_repo_root(script_path: Path | None = None) -> Path:
    script = Path(script_path or __file__).resolve()
    expected = Path("apps") / "Simulation" / "campaigns" / "stereo_v1_1" / script.name
    for candidate in script.parents:
        if (candidate / expected).resolve() == script:
            return candidate
    raise RuntimeError("Could not locate SASL root from this script")


REPO_ROOT = find_repo_root()
SIM_ROOT = REPO_ROOT / "apps" / "Simulation"
OUTPUTS_ROOT = (SIM_ROOT / "outputs").resolve()
DEFAULT_OUTPUT_ROOT = OUTPUTS_ROOT / "paper_review_resolution"
RESULT_ROOT: Path | None = None
PREPARATION_PLAN = SIM_ROOT / "outputs" / "paper_reanalysis_preparation_20261106_001" / "plan.json"
SAVED_REUSE = SIM_ROOT / "outputs" / "paper_reanalysis_20261106_002" / "mc100_reuse"
FROZEN_SOLVER_ZIP = (SIM_ROOT / "recordings" / "stereo_v1_1" / "paper1_v1_2_001" /
                     "source_evidence" / "sensitivity_matched200_revision_001" /
                     "full_regression" / "sources.zip")
FROZEN_SOLVER_ZIP_MEMBER = "campaigns/stereo_v1_1/calibration_solver.py"
FROZEN_SOLVER_SHA256 = "b672063887927d780242e4c9855cce542a6dc9b1a53f9b60718d5d2f0c350d0b"
INITIAL_OFFSETS_DEG = (0.0, -1.0, 1.0, -3.0, 3.0)
PATHS = ("P0", "P2")
METHODS = ("A_rtk_independent", "B_rtk_joint")
VARIANT = "RPY_IMU"
MC_IDS = tuple(range(0, 100, 5))
REPETITIONS = tuple(range(1, 6))
CAMERAS = ("left", "right")


def resolve_output_directory(repo_root: Path, output_root: str | Path | None, run_id: str) -> Path:
    """Resolve one new output directory under an owned Simulation output tree."""
    if not re.fullmatch(r"[A-Za-z0-9_-]+", run_id):
        raise ValueError("run_id may contain only ASCII letters, digits, underscore and hyphen")
    base = Path(output_root) if output_root is not None else Path("apps/Simulation/outputs/paper_review_resolution")
    if not base.is_absolute():
        base = Path(repo_root) / base
    base = base.resolve()
    outputs = (Path(repo_root) / "apps" / "Simulation" / "outputs").resolve()
    legacy_root = outputs / "paper_review_resolution"
    reviewer_runs = outputs / "reviewer_gate_runs"
    if base.is_relative_to(legacy_root):
        return base / run_id
    if base.parent == reviewer_runs and re.fullmatch(r"[A-Za-z0-9_-]+", base.name):
        if run_id != "initial_yaw":
            raise ValueError("reviewer_gate_runs output requires run_id='initial_yaw'")
        return base / "supplemental" / "initial_yaw"
    raise ValueError(
        "output_root must resolve inside the ignored apps/Simulation/outputs/"
        "paper_review_resolution tree or be a direct reviewer_gate_runs/<RUN_ID> root"
    )


def is_reviewer_gate_run_root(repo_root: Path, output_root: str | Path | None) -> bool:
    if output_root is None:
        return False
    base = Path(output_root)
    if not base.is_absolute():
        base = Path(repo_root) / base
    reviewer_runs = (Path(repo_root) / "apps" / "Simulation" / "outputs" / "reviewer_gate_runs").resolve()
    base = base.resolve()
    return base.parent == reviewer_runs and re.fullmatch(r"[A-Za-z0-9_-]+", base.name) is not None


def is_reviewer_gate_yaw_output(repo_root: Path, result_root: Path) -> bool:
    path = Path(result_root).resolve()
    reviewer_runs = (Path(repo_root) / "apps" / "Simulation" / "outputs" / "reviewer_gate_runs").resolve()
    return (path.name == "initial_yaw" and path.parent.name == "supplemental"
            and path.parent.parent.parent == reviewer_runs)


def validate_output_input_mode(repo_root: Path, result_root: Path,
                               observations_root: Path | None,
                               source_manifest_path: Path | None) -> str:
    if (observations_root is None) != (source_manifest_path is None):
        raise ValueError("fresh detector mode requires both observations_root and detector source manifest")
    if is_reviewer_gate_yaw_output(repo_root, result_root) and observations_root is None:
        raise ValueError("reviewer_gate_runs initial-yaw output requires explicit replacement-detector observations and manifest")
    return "ARCHIVED_FIXED_DETECTIONS" if observations_root is None else "FROZEN_REPLACEMENT_DETECTOR_REPLAY"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def repository_relative_path(path: Path, label: str) -> str:
    resolved = Path(path).resolve()
    try:
        return resolved.relative_to(REPO_ROOT).as_posix()
    except ValueError as exc:
        raise ValueError(f"{label} must be inside the SASL repository for portable run evidence") from exc


def required_detector_run_ids() -> tuple[str, ...]:
    calibration = tuple(f"G0-{path}-R{rep:02d}" for path in PATHS for rep in REPETITIONS)
    validation = tuple(f"G0-V0-R{rep:02d}" for rep in REPETITIONS)
    return calibration + validation


def validate_detector_bundle(context, observations_root: Path | None,
                             source_manifest_path: Path | None) -> dict | None:
    """Admit only explicit, hash-bound replacement-detector observations."""
    if observations_root is None and source_manifest_path is None:
        return None
    if observations_root is None or source_manifest_path is None:
        raise ValueError("fresh detector mode requires both observations_root and detector source manifest")

    root = Path(observations_root).resolve(strict=True)
    manifest_path = Path(source_manifest_path).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("detector observations root must be a directory")
    if root.name != "observations" or root.parent.name != "preprocessing":
        raise ValueError("detector observations root must use the frozen preprocessing/observations layout")
    freeze_path = root.parent.parent / "replay_input_freeze.json"
    if not freeze_path.is_file():
        raise FileNotFoundError(f"replacement detector replay freeze is missing: {freeze_path}")

    manifest = read_json(manifest_path)
    if manifest.get("schema_version") != "stereo_v1_1_detector_source_manifest_v1":
        raise ValueError("detector source manifest has an unsupported schema")
    if manifest.get("observation_root_contract") != (
            "all relative_observation_directory values resolve only under --detector-observations-root"):
        raise ValueError("detector manifest does not declare the explicit observation-root contract")
    campaign_status = context["root"] / "run_status.json"
    if manifest.get("source_campaign_status_sha256") != sha256_file(campaign_status):
        raise ValueError("detector source manifest is bound to a different campaign status")
    run_sources = manifest.get("run_sources") or {}
    missing = sorted(set(required_detector_run_ids()) - set(run_sources))
    if missing:
        raise ValueError("detector source manifest lacks initial-yaw run IDs: " + ", ".join(missing))

    # Reuse the existing detector-source validator for attempt identity, model
    # consistency, raw image/pair hashes, and every derived observation hash.
    from campaigns.stereo_v1_1 import analysis_inputs
    from campaigns.stereo_v1_1 import run_image_loss_sensitivity as loss_runner

    validated_manifest, selected_dirs = loss_runner._validate_detector_manifest(
        manifest_path, context["root"], root, list(context["slots"].values()),
        required_run_ids=required_detector_run_ids(),
    )
    for run_id in required_detector_run_ids():
        slot = context["slots"][run_id]
        admitted = analysis_inputs.observation_directory(context["root"], slot, root).resolve()
        if admitted != selected_dirs[run_id].resolve():
            raise ValueError(f"detector source manifest and replay freeze select different output: {run_id}")

    return {
        "observations_root": root,
        "source_manifest_path": manifest_path,
        "source_manifest": validated_manifest,
        "source_manifest_sha256": sha256_file(manifest_path),
        "replay_input_freeze_path": freeze_path.resolve(strict=True),
        "replay_input_freeze_sha256": sha256_file(freeze_path),
        "observation_directories": selected_dirs,
        "required_run_ids": required_detector_run_ids(),
    }


def detector_bundle_evidence(bundle: dict | None) -> dict | None:
    if bundle is None:
        return None
    manifest = bundle["source_manifest"]
    return {
        "observations_root_from_repo_root": repository_relative_path(
            bundle["observations_root"], "detector observations root"),
        "source_manifest_path_from_repo_root": repository_relative_path(
            bundle["source_manifest_path"], "detector source manifest"),
        "source_manifest_sha256": bundle["source_manifest_sha256"],
        "replay_input_freeze_path_from_repo_root": repository_relative_path(
            bundle["replay_input_freeze_path"], "replay input freeze"),
        "replay_input_freeze_sha256": bundle["replay_input_freeze_sha256"],
        "detector": manifest["detector"],
        "required_run_ids": list(bundle["required_run_ids"]),
        "run_sources": {run_id: manifest["run_sources"][run_id]
                        for run_id in bundle["required_run_ids"]},
        "old_cached_image_points_used": False,
        "archived_zero_offset_calibration_used": False,
    }


class FreshDetectorRuntimeMixin:
    """Override both calibration and V0 image reads with admitted replay pixels."""

    def __init__(self, context, detector_bundle):
        super().__init__(context)
        self.detector_bundle = detector_bundle
        self.pair_summaries = {}

    def pairs(self, run_id):
        if run_id not in self.pair_cache:
            slot = self.context["slots"][run_id]
            pairs, summary = self.analyzer._image_pairs(
                self.context["root"], slot,
                observations_root=self.detector_bundle["observations_root"],
            )
            if len(pairs) != summary["both_detected_science_pair_count"]:
                raise ValueError("replacement replay pair count differs from detector annotations")
            self.pair_summaries[run_id] = summary
            self.pair_cache[run_id] = pairs
        return self.pair_cache[run_id]

    def detector_case_provenance(self, calibration_run_id: str, validation_run_id: str) -> dict:
        manifest = self.detector_bundle["source_manifest"]
        calibration = manifest["run_sources"][calibration_run_id]
        validation = manifest["run_sources"][validation_run_id]
        return {
            "detector_source_manifest_sha256": self.detector_bundle["source_manifest_sha256"],
            "detector_model_sha256": manifest["detector"]["model_sha256"],
            "calibration_detector_observations_sha256": calibration["files_sha256"]["paired_observations.jsonl"],
            "validation_detector_observations_sha256": validation["files_sha256"]["paired_observations.jsonl"],
        }

    def evaluate(self, case, calibration):
        from campaigns.stereo_v1_1 import prepare_paper_reanalysis as prep
        from campaigns.stereo_v1_1.run_paper_reanalysis import evaluation_rows

        run_id = case["evaluation_run_id"]
        attempt = prep._inside(self.context["root"], self.context["raw"][run_id]["recording_path"])
        if calibration.get("estimated_R_WC") is None or calibration.get("fixed_camera_centers_world_m") is None:
            return {"status": "NOT_EVALUATED_CALIBRATION_FAILED", "metrics": None,
                    "attitude_trace": self.analyzer._attitude_trace(
                        calibration, self.analyzer._camera_truth(attempt))}, []
        pairs = self.pairs(run_id)
        centers, rotations = calibration["fixed_camera_centers_world_m"], calibration["estimated_R_WC"]
        estimates = self.solver.triangulate_stereo_pairs(
            [pair["left_uv_px"] for pair in pairs], [pair["right_uv_px"] for pair in pairs],
            camera_centers_world_enu_m=centers, rotations_world_from_optical=rotations,
            intrinsics=self.intrinsics, pixel_sigma_px=1.0).tolist()
        # Ground truth is aligned only after all replacement-detection pairs
        # have been reconstructed.
        series = self.truth_type(prep._rows(attempt / "ground_truth.jsonl"))
        summary = self.pair_summaries[run_id]
        metrics, samples = evaluation_rows(
            pairs, estimates, centers, rotations, series.align,
            summary["nominal_science_pair_count"],
            summary["both_detected_science_pair_count"],
        )
        trace = self.analyzer._attitude_trace(calibration, self.analyzer._camera_truth(attempt))
        return {"status": "EVALUATED" if metrics["valid_position_estimate_count"]
                else "NO_VALID_POSITION_ESTIMATES", "metrics": metrics,
                "attitude_trace": trace}, samples


def write_verification_receipt(result_root: Path, completion: dict,
                               detector_bundle: dict | None) -> dict:
    output_names = (
        "results.jsonl", "summary_by_path_method_offset.csv",
        "summary_by_flight_path_method_offset.csv", "manifest.json", "completion.json",
    )
    output_hashes = {name: sha256_file(result_root / name) for name in output_names}
    payload = {
        "schema_version": "review_initial_yaw_verification_v1",
        "status": completion["status"],
        "run_id": result_root.name,
        "output_directory_from_repo_root": result_root.relative_to(REPO_ROOT).as_posix(),
        "manifest_sha256": output_hashes["manifest.json"],
        "completion_sha256": output_hashes["completion.json"],
        "output_sha256": output_hashes,
        "planned_case_offset_results": 2000,
        "completed_case_offset_results": completion["completed_case_offset_results"],
        "detector_source_manifest_sha256": (detector_bundle["source_manifest_sha256"]
                                             if detector_bundle is not None else None),
        "replay_input_freeze_sha256": (detector_bundle["replay_input_freeze_sha256"]
                                       if detector_bundle is not None else None),
        "old_cached_image_points_used": False if detector_bundle is not None else True,
        "archived_zero_offset_calibrations_used": False if detector_bundle is not None else True,
    }
    write_json(result_root / "verification.json", payload)
    return payload


def write_json(path: Path, payload) -> str:
    data = (json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    return sha256_bytes(data)


def linear_quantile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    position = (len(ordered) - 1) * q
    lower = math.floor(position)
    upper = math.ceil(position)
    fraction = position - lower
    return ordered[lower] * (1.0 - fraction) + ordered[upper] * fraction


def summary(values: list[float], prefix: str) -> dict:
    finite = [float(x) for x in values if math.isfinite(float(x))]
    return {
        f"{prefix}_n": len(finite),
        f"{prefix}_mean": statistics.fmean(finite) if finite else None,
        f"{prefix}_median": linear_quantile(finite, 0.5),
        f"{prefix}_q95": linear_quantile(finite, 0.95),
        f"{prefix}_q95_abs": linear_quantile([abs(x) for x in finite], 0.95),
        f"{prefix}_rmse": math.sqrt(statistics.fmean([x * x for x in finite])) if finite else None,
    }


def angle_error_payload(trace: dict | None) -> dict | None:
    if not trace or not trace.get("per_camera"):
        return None
    per = trace["per_camera"]
    values = {}
    for side in CAMERAS:
        row = per.get(side) or {}
        err = row.get("estimated_error")
        values[side] = {
            "roll_optical_deg": None if not err else err.get("roll_optical_deg"),
            "pitch_correction_deg": None if not err else err.get("pitch_correction_deg"),
            "yaw_heading_deg": None if not err else err.get("yaw_heading_deg"),
        }
    left_yaw = values["left"]["yaw_heading_deg"]
    right_yaw = values["right"]["yaw_heading_deg"]
    common = (left_yaw + right_yaw) / 2.0 if left_yaw is not None and right_yaw is not None else None
    differential = left_yaw - right_yaw if left_yaw is not None and right_yaw is not None else None
    values["common_yaw_deg"] = common
    values["differential_yaw_deg"] = differential
    return values


def collect_angle_values(rows: list[dict], key: str) -> list[float]:
    result = []
    for row in rows:
        errors = row.get("angle_errors")
        if not errors:
            continue
        if key in ("common_yaw_deg", "differential_yaw_deg"):
            value = errors.get(key)
            if value is not None:
                result.append(float(value))
        elif "." in key:
            side, component = key.split(".", 1)
            value = (errors.get(side) or {}).get(component)
            if value is not None:
                result.append(float(value))
    return result


def summarize_rows(rows: list[dict], group_keys: tuple[str, ...]) -> dict:
    first = rows[0]
    out = {key: first[key] for key in group_keys}
    out.update({
        "planned_cases": len(rows),
        "converged_cases": sum(r["convergence_status"] == "CONVERGED" for r in rows),
        "nonconverged_cases": sum(r["convergence_status"] != "CONVERGED" for r in rows),
        "evaluated_cases": sum(r.get("evaluation_status") == "EVALUATED" for r in rows),
        "finite_position_rmse_cases": sum(r.get("position_3d_rmse_m") is not None for r in rows),
        "mean_validity_fraction_including_failures": statistics.fmean(
            r.get("valid_reconstruction_fraction") or 0.0 for r in rows),
        "cases_meeting_2m_segment_rmse": sum(
            r["convergence_status"] == "CONVERGED"
            and (r.get("valid_reconstruction_fraction") or 0.0) >= 0.99
            and r.get("position_3d_rmse_m") is not None
            and r["position_3d_rmse_m"] <= 2.0 for r in rows),
    })
    out.update(summary([r["position_3d_rmse_m"] for r in rows
                        if r.get("position_3d_rmse_m") is not None], "position_3d_rmse_m"))
    angle_keys = (
        "left.roll_optical_deg", "left.pitch_correction_deg", "left.yaw_heading_deg",
        "right.roll_optical_deg", "right.pitch_correction_deg", "right.yaw_heading_deg",
        "common_yaw_deg", "differential_yaw_deg",
    )
    for key in angle_keys:
        safe = key.replace(".", "_")
        out.update(summary(collect_angle_values(rows, key), safe))
    return out


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    columns = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
        stream.flush()
        os.fsync(stream.fileno())


def import_frozen_solver(destination: Path):
    with zipfile.ZipFile(FROZEN_SOLVER_ZIP) as archive:
        data = archive.read(FROZEN_SOLVER_ZIP_MEMBER)
    actual = sha256_bytes(data)
    if actual != FROZEN_SOLVER_SHA256:
        raise ValueError(f"Frozen solver hash mismatch: {actual}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    if sha256_file(destination) != FROZEN_SOLVER_SHA256:
        raise ValueError("Frozen solver snapshot did not verify after extraction")
    spec = importlib.util.spec_from_file_location("initial_yaw_frozen_solver", destination)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load frozen solver")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def original_case_key(run_id: str, trial: int, method: str) -> str:
    return f"{run_id}/MC{trial:03d}/imu_0.02deg/{method}/RPY_IMU"


def load_zero_baseline(index: dict[str, dict], context, reuse_module,
                       run_id: str, trial: int, method: str) -> dict:
    key = original_case_key(run_id, trial, method)
    row = index.get(key)
    if row is None:
        raise ValueError(f"Missing archived zero-offset reuse result: {key}")
    path = SAVED_REUSE / row["result_path"]
    raw = path.read_bytes()
    if sha256_bytes(raw) != row["result_sha256"]:
        raise ValueError(f"Saved reuse result hash mismatch: {key}")
    saved = json.loads(raw)
    archive = context["archives"][(run_id, trial)]
    bundle_path = context["root"] / archive["bundle_path"]
    bundle = read_json(bundle_path)
    original_fit = reuse_module.primary_fits(bundle, run_id, trial)[(method, VARIANT)]
    if saved["calibration"] != original_fit:
        raise ValueError(f"Zero-offset result does not preserve archived fit: {key}")
    if saved["calibration"].get("selected_pair_ids") is None or len(saved["calibration"]["selected_pair_ids"]) != 200:
        raise ValueError(f"Zero-offset baseline does not have 200 matched pairs: {key}")
    if saved["evaluation"].get("status") != "EVALUATED":
        raise ValueError(f"Zero-offset baseline was not fully evaluated: {key}")
    return saved


def prepare_index() -> dict[str, dict]:
    path = SAVED_REUSE / "result_index.jsonl"
    if read_json(SAVED_REUSE / "reuse_completion.json").get("status") != "COMPLETE":
        raise ValueError("Archived MC100 reuse run is not COMPLETE")
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    index = {row["case_key"]: row for row in rows}
    if len(index) != 15000:
        raise ValueError("Archived MC100 reuse result index must contain 15,000 unique cases")
    return index


def run(result_root: Path, detector_observations_root: Path | None = None,
        detector_source_manifest: Path | None = None) -> int:
    global RESULT_ROOT
    RESULT_ROOT = Path(result_root).resolve()
    if RESULT_ROOT.exists() or RESULT_ROOT.is_symlink():
        raise FileExistsError(f"Results already exist; preserve them and choose a new run id: {RESULT_ROOT}")
    if not RESULT_ROOT.parent.is_dir():
        raise FileNotFoundError(f"Output root must exist: {RESULT_ROOT.parent}")
    input_mode = validate_output_input_mode(
        REPO_ROOT, RESULT_ROOT, detector_observations_root, detector_source_manifest)
    if not PREPARATION_PLAN.is_file() or not FROZEN_SOLVER_ZIP.is_file():
        raise FileNotFoundError("Required archived input plan or frozen solver source archive is missing")

    sys.path.insert(0, str(SIM_ROOT))
    from campaigns.stereo_v1_1 import prepare_paper_reanalysis as prep
    from campaigns.stereo_v1_1 import reuse_mc100_analysis as reuse
    from campaigns.stereo_v1_1 import run_paper_reanalysis as runner

    # This admission verifies the original run census, all declared source
    # hashes, the archived .02° sensors/RTK, and frozen Y0 matched-200 cases.
    context = reuse.preflight(PREPARATION_PLAN, RESULT_ROOT)
    detector_bundle = validate_detector_bundle(
        context, detector_observations_root, detector_source_manifest)
    detector_evidence = detector_bundle_evidence(detector_bundle)
    if detector_bundle is None:
        reuse_index = prepare_index()
    else:
        reuse_index = None
    relevant = [case for case in reuse.reuse_cases()
                if case["calibration_run_id"].split("-")[1] in PATHS
                and case["calibration_run_id"].split("-")[2] in {f"R{x:02d}" for x in REPETITIONS}
                and case["trial_index"] in MC_IDS
                and case["method"] in METHODS
                and case["attitude_variant"] == VARIANT]
    if len(relevant) != 400:
        raise ValueError(f"Expected 400 baseline cases; got {len(relevant)}")

    # Pilot consistency check: one zero-start frozen-solver fit must reproduce
    # the archived fit before the nonzero grid starts.
    RESULT_ROOT.mkdir()
    (RESULT_ROOT / "partial").mkdir()
    solver_snapshot = RESULT_ROOT / "source_snapshot" / "calibration_solver.py"
    solver = import_frozen_solver(solver_snapshot)
    if detector_bundle is None:
        runtime = runner.ExistingRuntime(context)
    else:
        fresh_runtime = type("FreshDetectorRuntime", (FreshDetectorRuntimeMixin, runner.ExistingRuntime), {})
        runtime = fresh_runtime(context, detector_bundle)
    runtime.solver = solver
    pilot_case = next(case for case in relevant if case["calibration_run_id"] == "G0-P0-R01"
                      and case["trial_index"] == 0 and case["method"] == "A_rtk_independent")
    pilot_inputs = runtime.calibration_inputs(pilot_case)
    pilot_fit = solver.solve_calibration(**pilot_inputs)
    if detector_bundle is None:
        pilot_saved = load_zero_baseline(reuse_index, context, reuse, "G0-P0-R01", 0, "A_rtk_independent")
        if pilot_fit["selected_pair_ids"] != pilot_saved["calibration"]["selected_pair_ids"]:
            raise ValueError("Pilot frozen solver selected different matched-200 observations")
        for side in CAMERAS:
            for got, expected in zip(pilot_fit["estimated_phi_theta_psi_rad"][side],
                                     pilot_saved["calibration"]["estimated_phi_theta_psi_rad"][side]):
                if not math.isclose(got, expected, rel_tol=1e-8, abs_tol=1e-10):
                    raise ValueError("Pilot zero-offset solver result differs from archived frozen fit")
        pilot_check = {
            "case": pilot_case["case_key"], "status": "PASS",
            "archived_calibration_sha256": pilot_saved["calibration_sha256"],
            "solver": "frozen zero-yaw fit reproduced archived selected pair IDs and estimated camera angles",
        }
    else:
        fresh_pair_ids = [row["pair_id"] for row in pilot_inputs["image_pairs"]]
        if pilot_fit.get("selected_pair_ids") != fresh_pair_ids or len(fresh_pair_ids) != 200:
            raise ValueError("Fresh-detector pilot did not fit exactly its manifest-selected 200 pairs")
        pilot_check = {
            "case": pilot_case["case_key"], "status": "PASS",
            "selected_pair_ids_sha256": sha256_bytes(json.dumps(
                fresh_pair_ids, separators=(",", ":")).encode("utf-8")),
            "detector_source_manifest_sha256": detector_bundle["source_manifest_sha256"],
            "old_cached_image_points_used": False,
            "archived_zero_offset_calibration_used": False,
            "solver": "zero-yaw pilot was freshly fit from manifest-verified replacement-detector pixels",
        }

    now = dt.datetime.now(dt.timezone.utc).isoformat()
    selected_sources = {}
    for case in relevant:
        run_id, trial = case["calibration_run_id"], case["trial_index"]
        directory = context["reused"][(run_id, trial)]
        checksums = read_json(directory / "calibration_checksums.json")
        for name in ("sensor_observations.json", "drone_rtk_observations.jsonl", "trial_config.json"):
            selected_sources[f"{run_id}/MC{trial:03d}/{name}"] = {
                "relative_path_from_campaign_root": directory.relative_to(context["root"]).as_posix() + "/" + name,
                "sha256": checksums[name],
            }
    source_hashes = {
        "preparation_plan": prep._sha(PREPARATION_PLAN),
        "frozen_solver_archive": sha256_file(FROZEN_SOLVER_ZIP),
        "frozen_solver_member": FROZEN_SOLVER_SHA256,
        "analyze_campaign.py": prep._sha(Path(runner.__file__).resolve().parent / "analyze_campaign.py"),
        "run_paper_reanalysis.py": prep._sha(Path(runner.__file__).resolve()),
        "reuse_mc100_analysis.py": prep._sha(Path(reuse.__file__).resolve()),
        "prepare_paper_reanalysis.py": prep._sha(Path(prep.__file__).resolve()),
    }
    if detector_bundle is None:
        source_hashes.update({
            "reuse_result_index": sha256_file(SAVED_REUSE / "result_index.jsonl"),
            "reuse_completion": sha256_file(SAVED_REUSE / "reuse_completion.json"),
        })
    else:
        from campaigns.stereo_v1_1 import analysis_inputs
        source_hashes.update({
            "detector_source_manifest": detector_bundle["source_manifest_sha256"],
            "replay_input_freeze": detector_bundle["replay_input_freeze_sha256"],
            "analysis_inputs.py": prep._sha(Path(analysis_inputs.__file__).resolve()),
            "run_image_loss_sensitivity.py": prep._sha(Path(runner.__file__).resolve().parent /
                                                        "run_image_loss_sensitivity.py"),
        })
    manifest = {
        "schema_version": "review_initial_yaw_sensitivity_v1",
        "status": "RUNNING",
        "created_utc": now,
        "analysis_name": "offline common initial camera-yaw correction sensitivity",
        "purpose": ("Test whether A/B path conclusions depend on nominal zero initial yaw using the original frozen G0 observations."
                    if detector_bundle is None else
                    "Regenerate the A/B initial-yaw sensitivity using only hash-verified replacement-detector observations."),
        "input_mode": input_mode,
        "no_new_flight_or_sensor_draw": True,
        "output_directory_from_repo_root": RESULT_ROOT.relative_to(REPO_ROOT).as_posix(),
        "run_id": RESULT_ROOT.name,
        "input_admission_status": "PASS",
        "input_admission_plan": "outputs/paper_reanalysis_preparation_20261106_001/plan.json",
        "source_analysis_id": context["identity"]["source_analysis_id"],
        "source_analysis_path_from_repo_root": "apps/Simulation/recordings/stereo_v1_1/paper1_v1_2_001/analysis_versions/analysis_9cfd7c6cd10b",
        "frozen_solver": {
            "archive_path_from_repo_root": FROZEN_SOLVER_ZIP.relative_to(REPO_ROOT).as_posix(),
            "archive_member": FROZEN_SOLVER_ZIP_MEMBER,
            "sha256": FROZEN_SOLVER_SHA256,
        },
        "grid": {
            "rig_group": "G0",
            "paths": list(PATHS),
            "methods": list(METHODS),
            "attitude_variant": VARIANT,
            "imu_prior_sigma_deg": 0.02,
            "sample_scope": "matched_200 detected stereo pairs selected by the frozen time-stratified rule",
            "flight_repetitions": list(REPETITIONS),
            "fixed_mc_identifiers": list(MC_IDS),
            "common_initial_yaw_correction_offsets_deg": list(INITIAL_OFFSETS_DEG),
            "angle_coordinate": "common additive optical-frame heading correction in degrees; converted to radians for solver",
            "planned_cases": 2000,
            "per_offset_cases": 400,
            "zero_offset_source": ("completed archived MC100 reuse output; calibration fit must exactly match frozen archive"
                                   if detector_bundle is None else
                                   "fresh frozen-solver calibration fit from manifest-verified replacement-detector pairs"),
            "nonzero_offset_cases": ("new offline calibration fits; no new sensor noise or image observations"
                                     if detector_bundle is None else
                                     "fresh offline calibration fits from the same manifest-verified replacement-detector pairs"),
            "old_cached_image_points_used": False if detector_bundle is not None else None,
            "archived_zero_offset_calibrations_used": False if detector_bundle is not None else True,
        },
        "evaluation_contract": {
            "held_out_run": "matched G0-V0 repetition",
            "observations": ("all eligible synchronized both-detected science pairs from the saved V0 recording"
                             if detector_bundle is None else
                             "all eligible synchronized both-detected science pairs from the manifest-verified replacement replay"),
            "sequence": ("triangulate from fixed calibrated optical poses and saved detections first; only then align against recorded GT for RMSE"
                         if detector_bundle is None else
                         "triangulate from replacement replay detections first; only then align against recorded GT for RMSE"),
            "reported_metrics": ["solver convergence", "per-camera estimated-minus-recorded RPY error", "V0 segment 3D RMSE", "reconstruction validity"],
            "position_error_frame_order_units": "world ENU [east,north,up], metres",
            "camera_ray_frame_order_units": "OpenCV optical RDF [right,down,forward], pixels/rays",
            "attitude_contract": "optical-frame phi roll, theta pitch correction, psi clockwise-North-to-East heading; radians in solver, degrees in report",
        },
        "pass_fail_criteria": {
            "input_gate": ("all frozen plan/archive hashes and the 200-pair IDs pass admission; zero-offset pilot matches the archived calibration"
                           if detector_bundle is None else
                           "detector source manifest, replay freeze, attempt admissions, output hashes, and fresh 200-pair IDs all pass; the zero-offset pilot is freshly fitted"),
            "case_gate": "each planned case is persisted with convergence status; technical exceptions remain distinct from numerical nonconvergence",
            "interpretation_gate": "offset results describe only this discrete grid and tested G0/SITL conditions; no continuous basin or field-performance claim",
            "position_target": "descriptive segment RMSE <=2 m with validity >=99%; not a pointwise bound or general guarantee",
        },
        "coordinate_contract_checked": [
            "world ENU [east,north,up] positions and errors; metres",
            "optical RDF [right,down,forward] image rays; no ENU/RDF field interchange",
            "optical attitude parameters phi/theta/psi are distinct from body FLU and PX4 NED/FRD attitude",
        ],
        "source_code_sha256": source_hashes,
        "runner_script_sha256": sha256_file(Path(__file__).resolve()),
        "runner_script_path_from_repo_root": Path(__file__).resolve().relative_to(REPO_ROOT).as_posix(),
        "selected_archived_input_hashes": selected_sources,
        "replacement_detector_inputs": detector_evidence,
        "environment": {"python": platform.python_version(), "numpy": context["identity"]["dependencies"].get("numpy"),
                        "scipy": context["identity"]["dependencies"].get("scipy")},
        "pilot_zero_offset_check": pilot_check,
        "output_paths": {"case_results": "results.jsonl", "pooled_summary": "summary_by_path_method_offset.csv",
                         "flight_summary": "summary_by_flight_path_method_offset.csv"},
    }
    write_json(RESULT_ROOT / "manifest.json", manifest)

    groups: dict[tuple, list[dict]] = {}
    output_path = RESULT_ROOT / "partial" / "results.jsonl"
    completed = 0
    with output_path.open("x", encoding="utf-8") as stream:
        for case in relevant:
            run_id, trial, method = case["calibration_run_id"], case["trial_index"], case["method"]
            path = run_id.split("-")[1]
            for offset_deg in INITIAL_OFFSETS_DEG:
                if offset_deg == 0.0 and detector_bundle is None:
                    saved = load_zero_baseline(reuse_index, context, reuse, run_id, trial, method)
                    calibration = saved["calibration"]
                    evaluation = saved["evaluation"]
                else:
                    inputs = runtime.calibration_inputs(case)
                    offset_rad = math.radians(offset_deg)
                    inputs["trial_config"]["initial_yaw_rad"] = {side: offset_rad for side in CAMERAS}
                    try:
                        calibration = solver.solve_calibration(**inputs)
                        evaluation, _samples = runtime.evaluate(case, calibration)
                    except Exception as exc:  # preserve technical failures distinct from solver nonconvergence
                        calibration = {"convergence_status": "TECHNICAL_EXCEPTION",
                                       "technical_exception_type": type(exc).__name__,
                                       "technical_exception": str(exc)}
                        evaluation = {"status": "NOT_EVALUATED_TECHNICAL_EXCEPTION",
                                      "metrics": None, "attitude_trace": None}
                trace = evaluation.get("attitude_trace")
                record = {
                    "case_id": f"{run_id}/MC{trial:03d}/{method}/init_yaw_{offset_deg:+g}deg",
                    "rig_group": "G0", "calibration_run_id": run_id, "validation_run_id": case["evaluation_run_id"],
                    "flight_repetition": int(run_id[-2:]), "path_id": path, "trial_index": trial,
                    "method": method, "attitude_variant": VARIANT,
                    "initial_common_yaw_offset_deg": offset_deg,
                    "initial_common_yaw_offset_rad": math.radians(offset_deg),
                    "imu_prior_sigma_deg": 0.02, "calibration_scope": "matched_200",
                    "selected_pair_count": calibration.get("observation_count"),
                    "selected_pair_ids_sha256": sha256_bytes(json.dumps(
                        calibration.get("selected_pair_ids", []), separators=(",", ":")).encode("utf-8")),
                    "convergence_status": calibration.get("convergence_status", "TECHNICAL_EXCEPTION"),
                    "technical_exception_type": calibration.get("technical_exception_type"),
                    "technical_exception": calibration.get("technical_exception"),
                    "solver_condition_number": (calibration.get("conditioning") or {}).get("condition_number"),
                    "evaluation_status": evaluation.get("status"),
                    "position_3d_rmse_m": (evaluation.get("metrics") or {}).get("position_3d_rmse_m"),
                    "valid_reconstruction_fraction": (evaluation.get("metrics") or {}).get("valid_reconstruction_fraction"),
                    "both_detected_v0_pair_count": (evaluation.get("metrics") or {}).get("both_detected_pair_count"),
                    "finite_reconstruction_count": (evaluation.get("metrics") or {}).get("finite_reconstruction_count"),
                    "valid_position_estimate_count": (evaluation.get("metrics") or {}).get("valid_position_estimate_count"),
                    "error_evaluable_pair_count": (evaluation.get("metrics") or {}).get("error_evaluable_pair_count"),
                    "angle_errors": angle_error_payload(trace),
                    "calibration_result_sha256": sha256_bytes(json.dumps(
                        calibration, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                        allow_nan=False).encode("utf-8")),
                    "evaluation_contract": "V0 GT alignment after reconstruction; evaluation only",
                    "detection_input_mode": ("ARCHIVED_FIXED_DETECTIONS" if detector_bundle is None
                                              else "FROZEN_REPLACEMENT_DETECTOR_REPLAY"),
                }
                if detector_bundle is not None:
                    record.update(runtime.detector_case_provenance(run_id, case["evaluation_run_id"]))
                stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True,
                                        allow_nan=False) + "\n")
                stream.flush()
                completed += 1
                key = (offset_deg, path, method)
                groups.setdefault(key, []).append(record)
            if completed % 50 == 0:
                print(f"completed {completed}/2000 case-offset results", flush=True)
    if detector_bundle is not None:
        final_bundle = validate_detector_bundle(
            context, detector_observations_root, detector_source_manifest)
        if (final_bundle["source_manifest_sha256"] != detector_bundle["source_manifest_sha256"]
                or final_bundle["replay_input_freeze_sha256"] != detector_bundle["replay_input_freeze_sha256"]):
            raise ValueError("replacement detector source manifest or replay freeze changed during the yaw run")
    (RESULT_ROOT / "partial" / "results.jsonl").replace(RESULT_ROOT / "results.jsonl")
    pooled, flight = [], []
    for (offset, path, method), rows in sorted(groups.items()):
        pooled.append(summarize_rows(rows, ()))
        pooled[-1].update({"initial_common_yaw_offset_deg": offset, "path_id": path, "method": method,
                           "attitude_variant": VARIANT, "rig_group": "G0"})
        for rep in REPETITIONS:
            part = [row for row in rows if row["flight_repetition"] == rep]
            flight.append(summarize_rows(part, ()))
            flight[-1].update({"initial_common_yaw_offset_deg": offset, "path_id": path, "method": method,
                               "attitude_variant": VARIANT, "rig_group": "G0", "flight_repetition": rep})
    write_csv(RESULT_ROOT / "summary_by_path_method_offset.csv", pooled)
    write_csv(RESULT_ROOT / "summary_by_flight_path_method_offset.csv", flight)
    completion = {
        "schema_version": "review_initial_yaw_sensitivity_completion_v1",
        "status": "COMPLETE" if completed == 2000 else "INCOMPLETE",
        "completed_case_offset_results": completed,
        "expected_case_offset_results": 2000,
        "calibration_fits_recomputed": 2000 if detector_bundle is not None else 1600,
        "zero_offset_fits_reused": 0 if detector_bundle is not None else 400,
        "old_cached_image_points_used": False if detector_bundle is not None else True,
        "archived_zero_offset_calibrations_used": False if detector_bundle is not None else True,
        "gazebo_px4_flights": 0,
        "new_sensor_draws": 0,
        "results_sha256": sha256_file(RESULT_ROOT / "results.jsonl"),
        "pooled_summary_sha256": sha256_file(RESULT_ROOT / "summary_by_path_method_offset.csv"),
        "flight_summary_sha256": sha256_file(RESULT_ROOT / "summary_by_flight_path_method_offset.csv"),
        "completed_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "technical_exception_cases": sum(
            row["convergence_status"] == "TECHNICAL_EXCEPTION"
            for group_rows in groups.values() for row in group_rows),
        "limits": ["Discrete common-yaw initial offsets only; not a continuous convergence basin.",
                   ("Saved simulated G0 campaign and fixed YOLO detections; not evidence of physical-flight performance."
                    if detector_bundle is None else
                    "Replacement model was replayed on the frozen saved G0 campaign; no physical-flight performance is established."),
                   "Pooled MC sensor draws are not independent physical flights; five flight repetitions are reported separately."],
    }
    write_json(RESULT_ROOT / "completion.json", completion)
    write_verification_receipt(RESULT_ROOT, completion, detector_bundle)
    return 0 if completion["status"] == "COMPLETE" else 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", default=None,
                        help=("output parent under apps/Simulation/outputs; a direct "
                              "reviewer_gate_runs/<RUN_ID> root writes to supplemental/initial_yaw"))
    parser.add_argument("--run-id", default=None,
                        help="new output directory ID (reviewer_gate_runs uses the fixed ID initial_yaw)")
    parser.add_argument("--detector-observations-root", type=Path, default=None,
                        help="explicit frozen preprocessing/observations root for replacement-detector mode")
    parser.add_argument("--detector-source-manifest", type=Path, default=None,
                        help="hash-bound detector source manifest covering the yaw calibration and V0 runs")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.run_id is None and is_reviewer_gate_run_root(REPO_ROOT, args.output_root):
        run_id = "initial_yaw"
    else:
        run_id = args.run_id or ("initial_yaw_" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    result_root = resolve_output_directory(REPO_ROOT, args.output_root, run_id)
    if result_root.exists() or result_root.is_symlink():
        raise FileExistsError(f"Refusing to overwrite an existing run directory: {result_root}")
    result_root.parent.mkdir(parents=True, exist_ok=True)
    return run(result_root, args.detector_observations_root, args.detector_source_manifest)


if __name__ == "__main__":
    raise SystemExit(main())
