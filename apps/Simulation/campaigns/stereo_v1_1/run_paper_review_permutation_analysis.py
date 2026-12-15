#!/usr/bin/env python3
"""Prepare, register, and execute a bounded offline residual permutation run."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import importlib
import json
import math
import re
import sys
import types
import zipfile
from pathlib import Path

import numpy as np
import scipy


def find_project_root(script_path: str | Path) -> Path:
    """Find the checkout from tracked source structure, independent of ignored data."""
    expected = Path("apps") / "Simulation" / "campaigns" / "stereo_v1_1"
    for parent in Path(script_path).resolve().parents:
        if (parent / expected).is_dir():
            return parent
    raise RuntimeError(f"could not find SASL root from script path: {script_path}")


PROJECT = find_project_root(__file__)
SIM = PROJECT / "apps" / "Simulation"
OUTPUTS_ROOT = (SIM / "outputs").resolve()
DEFAULT_OUTPUT_ROOT = OUTPUTS_ROOT / "paper_review_resolution"
DEFAULT_CAMPAIGN = SIM / "recordings" / "stereo_v1_1" / "paper1_v1_2_001"
DEFAULT_ANALYSIS = DEFAULT_CAMPAIGN / "analysis_versions" / "analysis_9cfd7c6cd10b"
DEFAULT_ARCHIVE = DEFAULT_CAMPAIGN / "source_evidence" / "frozen_analysis_source_snapshot_001" / "analysis_sources.zip"
CAMPAIGN = DEFAULT_CAMPAIGN
ANALYSIS = DEFAULT_ANALYSIS
ARCHIVE = DEFAULT_ARCHIVE
OBSERVATIONS_ROOT: Path | None = None
PROTOCOL_PATH = CAMPAIGN / "frozen_protocol" / "v1_2_specification.json"
SOLVER_MEMBER = "apps/Simulation/campaigns/stereo_v1_1/calibration_solver.py"
SOURCE_RUNS = [(path, rep) for path in ("P2", "P4") for rep in range(1, 6)]
METHOD = "C_no_drone_rtk_joint"
VARIANT = "RPY_IMU"
TRIAL = 0
SEED = 20261110
N_PERMUTATIONS = 100
PAIR_COUNT = 200
OUT: Path | None = None
TARGET: Path | None = None
CASES: Path | None = None
RESIDUALS: Path | None = None
PREP: Path | None = None
RESULTS: Path | None = None
FOUR_VECTOR_AUDIT: Path | None = None
OUTPUT_RUN_ID: str | None = None

FOUR_VECTOR_COMPONENTS = [
    {"index": 0, "name": "left_du_px", "side": "left", "axis": "u",
     "definition": "observed left bbox-center u minus projected truth u", "unit": "px"},
    {"index": 1, "name": "left_dv_px", "side": "left", "axis": "v",
     "definition": "observed left bbox-center v minus projected truth v", "unit": "px"},
    {"index": 2, "name": "right_du_px", "side": "right", "axis": "u",
     "definition": "observed right bbox-center u minus projected truth u", "unit": "px"},
    {"index": 3, "name": "right_dv_px", "side": "right", "axis": "v",
     "definition": "observed right bbox-center v minus projected truth v", "unit": "px"},
]
REGISTERED_INPUT_ARTIFACTS = [
    "registered_design.json", "case_inputs.jsonl", "residual_vectors.jsonl", "evaluation_inputs.jsonl",
]
REGISTERED_PREPARATION_ARTIFACTS = [
    *REGISTERED_INPUT_ARTIFACTS, "four_vector_audit.json", "preparation_receipt.json",
]
RUN_OUTPUT_ARTIFACTS = [
    "case_results.jsonl", "paired_deltas.csv", "permutation_summary.json", "qa.json",
]


def reviewer_gate_run_id(repo_root: Path, artifact_root: str | Path | None) -> str | None:
    """Return the run ID when output_root is the documented reviewer artifact directory."""
    if artifact_root is None:
        return None
    path = Path(artifact_root)
    if not path.is_absolute():
        path = Path(repo_root) / path
    try:
        relative = path.resolve().relative_to(Path(repo_root).resolve())
    except ValueError:
        return None
    parts = relative.parts
    if (len(parts) == 7 and parts[:4] == ("apps", "Simulation", "outputs", "reviewer_gate_runs")
            and parts[5:] == ("supplemental", "permutation")):
        candidate = parts[4]
        if re.fullmatch(r"[A-Za-z0-9_-]+", candidate):
            return candidate
    return None


def resolve_output_directory(repo_root: Path, output_root: str | Path | None, run_id: str) -> Path:
    """Resolve a fresh run directory, including the exact reviewer gate artifact root."""
    if not re.fullmatch(r"[A-Za-z0-9_-]+", run_id):
        raise ValueError("run_id may contain only ASCII letters, digits, underscore and hyphen")
    base = Path(output_root) if output_root is not None else Path("apps/Simulation/outputs/paper_review_resolution")
    if not base.is_absolute():
        base = Path(repo_root) / base
    base = base.resolve()
    reviewer_id = reviewer_gate_run_id(repo_root, base)
    if reviewer_id is not None:
        if reviewer_id != run_id:
            raise ValueError("run_id must match reviewer_gate_runs/<RUN_ID> in output_root")
        return base
    expected_outputs = (Path(repo_root) / "apps" / "Simulation" / "outputs" / "paper_review_resolution").resolve()
    if not base.is_relative_to(expected_outputs):
        raise ValueError("output_root must be under apps/Simulation/outputs/paper_review_resolution or be the exact reviewer_gate_runs/<RUN_ID>/supplemental/permutation directory")
    return base / run_id


def configure_output_directory(path: Path, run_id: str | None = None) -> None:
    global OUT, TARGET, CASES, RESIDUALS, PREP, RESULTS, FOUR_VECTOR_AUDIT, OUTPUT_RUN_ID
    OUT = path.resolve()
    OUTPUT_RUN_ID = run_id or OUT.name
    TARGET = OUT / "registered_design.json"
    CASES = OUT / "case_inputs.jsonl"
    RESIDUALS = OUT / "residual_vectors.jsonl"
    PREP = OUT / "preparation_receipt.json"
    RESULTS = OUT / "case_results.jsonl"
    FOUR_VECTOR_AUDIT = OUT / "four_vector_audit.json"


def resolve_repo_input_root(repo_root: Path, value: str | Path | None, default: Path, name: str) -> Path:
    path = Path(value) if value is not None else default
    if not path.is_absolute():
        path = Path(repo_root) / path
    path = path.resolve()
    if not path.is_relative_to(Path(repo_root).resolve()):
        raise ValueError(f"{name} must resolve inside the SASL checkout for portable provenance")
    return path


def configure_input_roots(*, campaign_root=None, analysis_root=None, solver_archive=None,
                          detector_observations_root=None, protocol_path=None) -> None:
    global CAMPAIGN, ANALYSIS, ARCHIVE, OBSERVATIONS_ROOT, PROTOCOL_PATH
    CAMPAIGN = resolve_repo_input_root(PROJECT, campaign_root, DEFAULT_CAMPAIGN, "campaign_root")
    ANALYSIS = resolve_repo_input_root(PROJECT, analysis_root, DEFAULT_ANALYSIS, "analysis_root")
    ARCHIVE = resolve_repo_input_root(PROJECT, solver_archive, DEFAULT_ARCHIVE, "solver_archive")
    OBSERVATIONS_ROOT = (resolve_repo_input_root(PROJECT, detector_observations_root,
                                                 SIM / "outputs", "detector_observations_root")
                         if detector_observations_root is not None else None)
    PROTOCOL_PATH = resolve_repo_input_root(PROJECT, protocol_path,
                                            CAMPAIGN / "frozen_protocol" / "v1_2_specification.json",
                                            "protocol_path")


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


DETECTOR_ANNOTATION_FILES = ("observations_left.jsonl", "observations_right.jsonl",
                             "paired_observations.jsonl", "observation_summary.json")


def verify_detector_observation_manifest(directory: Path, run_id: str, attempt_id: str) -> dict:
    """Verify that an explicit replay receipt binds the annotation files for one run."""
    directory = Path(directory).resolve()
    admission_path = directory / "replay_admission.json"
    admission = read_json(admission_path)
    if (admission.get("status") != "REPLAY_COMPLETE_NO_INFERENCE_ERRORS"
            or admission.get("run_id") != run_id or admission.get("attempt_id") != attempt_id):
        raise ValueError("detector replay manifest identity/status mismatch")
    output_hashes = admission.get("output_sha256") or {}
    if not set(DETECTOR_ANNOTATION_FILES).issubset(output_hashes):
        raise ValueError("detector replay manifest lacks a complete annotation inventory")
    actual = {}
    for name in DETECTOR_ANNOTATION_FILES:
        path = directory / name
        if not path.is_file() or sha_file(path) != output_hashes[name]:
            raise ValueError(f"detector annotation differs from replay manifest: {name}")
        actual[name] = output_hashes[name]
    summary = read_json(directory / "observation_summary.json")
    return {
        "source_kind": "validated_detector_replay_manifest",
        "run_id": run_id,
        "attempt_id": attempt_id,
        "observation_directory": directory,
        "replay_admission_sha256": sha_file(admission_path),
        "input_freeze_sha256": admission.get("input_freeze_sha256"),
        "raw_source_sha256": admission.get("source_sha256"),
        "annotation_output_sha256": actual,
        "model_sha256": summary.get("model_sha256"),
        "ultralytics_version": summary.get("ultralytics_version"),
        "old_cached_image_points_used": False,
    }


def select_pairs_by_frozen_ids(source_pairs: list[dict], selected_ids: list[str], *, source_label: str) -> list[dict]:
    """Select only rows from the supplied annotation source; never substitute cached pixels."""
    by_id = {row.get("pair_id"): row for row in source_pairs}
    if len(by_id) != len(source_pairs):
        raise ValueError(f"duplicate pair IDs in residual source: {source_label}")
    if len(selected_ids) != len(set(selected_ids)):
        raise ValueError("frozen pair selection contains duplicate IDs")
    missing = [pair_id for pair_id in selected_ids if pair_id not in by_id]
    if missing:
        raise ValueError(f"frozen pair IDs unavailable in residual source {source_label}: {missing[:5]}")
    return [by_id[pair_id] for pair_id in selected_ids]


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows):
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")


def source_slot_map():
    status = read_json(CAMPAIGN / "run_status.json")
    from campaigns.stereo_v1_1.analysis_inputs import is_raw_source, raw_source_slots
    if status.get("planned_run_count") != 39 or len(status.get("run_slots", [])) != 39:
        raise RuntimeError("source campaign does not have the frozen 39-run census")
    if is_raw_source(status):
        status, rows = raw_source_slots(CAMPAIGN, fresh_qc=True)
        if status.get("raw_data_ready_count") != 39:
            raise RuntimeError("raw source campaign does not have 39 RAW_DATA_READY attempts")
    else:
        if status.get("valid_run_count") != 39:
            raise RuntimeError("processed source campaign does not have 39 valid attempts")
        rows = status["run_slots"]
        if any(row.get("status") not in ("VALID", "VALID_WITH_WARNINGS") for row in rows):
            raise RuntimeError("processed campaign contains a nonvalid source run")
    slots = {s["run_id"]: s for s in rows}
    if len(slots) != 39:
        raise RuntimeError("source campaign run IDs are not unique")
    return status, slots


def verify_attempt_files(attempt: Path, names: list[str]):
    checks = {}
    for line in (attempt / "checksums.sha256").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        checks[name.strip().lstrip("*")] = digest
    out = {}
    for name in names:
        path = attempt / name
        got = sha_file(path)
        expected = checks.get(name)
        if expected != got:
            raise RuntimeError(f"raw attempt checksum mismatch: {path}")
        out[name] = got
    return out


def verify_case_checksums(case: Path, manifest_name: str, required: list[str]):
    manifest = read_json(case / manifest_name)
    out = {}
    for name in required:
        if name not in manifest:
            raise RuntimeError(f"missing {name} in {case / manifest_name}")
        digest = sha_file(case / name)
        if digest != manifest[name]:
            raise RuntimeError(f"archived case checksum mismatch: {case / name}")
        out[name] = digest
    return out


def archive_module():
    freeze = read_json(ANALYSIS / "analysis_run_manifest.json")
    expected = freeze["algorithm_sha256"]["calibration_solver.py"]
    with zipfile.ZipFile(ARCHIVE) as z:
        source = z.read(SOLVER_MEMBER)
    actual = sha_bytes(source)
    if actual != expected:
        raise RuntimeError(f"archived solver does not match frozen manifest: {actual} != {expected}")
    module = types.ModuleType("sasl_frozen_calibration_solver")
    module.__file__ = f"{ARCHIVE}!/{SOLVER_MEMBER}"
    exec(compile(source, module.__file__, "exec"), module.__dict__)
    return module, actual


def get_campaign_helpers(solver):
    sys.path.insert(0, str(SIM))
    expected = read_json(ANALYSIS / "analysis_run_manifest.json")["algorithm_sha256"]["analyze_campaign.py"]
    with zipfile.ZipFile(ARCHIVE) as z:
        source = z.read("apps/Simulation/campaigns/stereo_v1_1/analyze_campaign.py")
    if sha_bytes(source) != expected:
        raise RuntimeError("archived analysis helper does not match frozen run manifest")
    analysis = types.ModuleType("sasl_frozen_analyze_campaign")
    analysis.__file__ = str(SIM / "campaigns/stereo_v1_1/analyze_campaign.py")
    exec(compile(source, analysis.__file__, "exec"), analysis.__dict__)
    analysis.solve_calibration = solver.solve_calibration
    analysis.triangulate_stereo_pairs = solver.triangulate_stereo_pairs
    analysis.triangulate_stereo_pixels = solver.triangulate_stereo_pixels
    analysis.rotation_world_from_optical = solver.rotation_world_from_optical
    analysis.wrap_angle = solver.wrap_angle
    from campaigns.stereo_v1_1.camera_frame_contract import optical_rwc_from_entity_quaternion_xyzw
    from campaigns.stereo_v1_1.gt_alignment import GroundTruthSeries
    return analysis, optical_rwc_from_entity_quaternion_xyzw, GroundTruthSeries


def source_attempt(slot):
    latest = slot["attempts"][-1]
    if latest.get("status") not in ("VALID", "VALID_WITH_WARNINGS", "RAW_DATA_READY"):
        raise RuntimeError(f"source run is not valid: {slot['run_id']}")
    attempt = (CAMPAIGN / latest["recording_path"]).resolve()
    if not attempt.is_relative_to(CAMPAIGN.resolve()):
        raise RuntimeError("attempt path escapes campaign")
    return attempt


def residual_observation_directory(analysis, slot, attempt: Path) -> tuple[Path, dict]:
    """Resolve the sole bbox-center source and return its provenance record."""
    if OBSERVATIONS_ROOT is None:
        hashes = {}
        checksum_path = attempt / "checksums.sha256"
        for line in checksum_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, name = line.split(None, 1)
            hashes[name.strip().lstrip("*")] = digest
        required = set(DETECTOR_ANNOTATION_FILES)
        if not required.issubset(hashes):
            raise ValueError("saved attempt is missing its original detector annotation checksums")
        return attempt, {
            "source_kind": "saved_detector_annotations_in_source_attempt",
            "run_id": slot["run_id"], "attempt_id": slot["attempts"][-1]["attempt_id"],
            "observation_directory": attempt,
            "annotation_output_sha256": {name: hashes[name] for name in sorted(required)},
            "old_cached_image_points_used": False,
        }
    from campaigns.stereo_v1_1.analysis_inputs import observation_directory
    obs_dir = observation_directory(CAMPAIGN, slot, OBSERVATIONS_ROOT)
    provenance = verify_detector_observation_manifest(
        obs_dir, slot["run_id"], slot["attempts"][-1]["attempt_id"])
    provenance["observation_directory"] = obs_dir
    return obs_dir, provenance


def generate_permutations(seed: int, permutation_count: int, pair_count: int):
    if permutation_count > math.factorial(pair_count) - 1:
        raise ValueError("requested unique non-identity permutations exceed the available index permutations")
    rng = np.random.Generator(np.random.PCG64(seed))
    found = []
    seen = set()
    draws = 0
    while len(found) < permutation_count:
        draws += 1
        candidate = rng.permutation(pair_count)
        tup = tuple(int(x) for x in candidate)
        if tup == tuple(range(pair_count)) or tup in seen:
            continue
        seen.add(tup)
        found.append(list(tup))
    return found, draws


def make_permutations():
    return generate_permutations(SEED, N_PERMUTATIONS, PAIR_COUNT)


def canonical_json_bytes(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def canonical_json_sha256(value) -> str:
    return sha_bytes(canonical_json_bytes(value))


def build_four_vector_audit(design: dict, prepared_cases: list[dict], residual_rows: list[dict],
                            registered_input_artifacts_sha256: dict[str, str]) -> dict:
    """Register the complete seeded permutation census and exact four-vector inputs."""
    permutations = design["permutation_index_vectors"]
    pair_count = int(design["pair_count_per_calibration"])
    permutation_count = int(design["permutation_count"])
    identity = list(range(pair_count))
    if len(permutations) != permutation_count:
        raise ValueError("registered permutation count does not match its design")
    if any(type(index) is not int for vector in permutations for index in vector):
        raise ValueError("registered permutation indices must be integers")
    if any(sorted(vector) != identity for vector in permutations):
        raise ValueError("each registered index vector must be a complete pair-index permutation")
    if len({tuple(vector) for vector in permutations}) != permutation_count:
        raise ValueError("registered permutation vectors must be unique")
    if any(vector == identity for vector in permutations):
        raise ValueError("identity is reserved for the unshuffled baseline")
    if design.get("rng") != "NumPy PCG64":
        raise ValueError("four-vector audit requires the registered NumPy PCG64 generator")
    seeded_permutations, seeded_draws = generate_permutations(
        int(design["permutation_seed"]), permutation_count, pair_count)
    if permutations != seeded_permutations or int(design["permutation_generation_draws"]) != seeded_draws:
        raise ValueError("registered permutation census does not match the declared seed and PCG64 generator")

    source_runs = list(design["source_runs"])
    if len(source_runs) != len(set(source_runs)) or len(prepared_cases) != len(source_runs):
        raise ValueError("prepared case census differs from the registered source run census")
    rows_by_run: dict[str, list[dict]] = {run_id: [] for run_id in source_runs}
    for row in residual_rows:
        run_id = row.get("run_id")
        if run_id not in rows_by_run:
            raise ValueError(f"residual vector belongs to an unregistered source run: {run_id}")
        rows_by_run[run_id].append(row)
    cases_by_run = {case.get("run_id"): case for case in prepared_cases}
    if set(cases_by_run) != set(source_runs):
        raise ValueError("prepared case IDs differ from the registered source runs")

    case_audits = []
    exact_source_inputs = []
    for run_id in source_runs:
        case = cases_by_run[run_id]
        rows = rows_by_run[run_id]
        if len(rows) != pair_count or len(case.get("residual_vectors_px", [])) != pair_count:
            raise ValueError(f"source four-vector count mismatch: {run_id}")
        row_pair_ids = [row["pair_id"] for row in rows]
        if row_pair_ids != case.get("selected_pair_ids"):
            raise ValueError(f"residual vector pair order differs from prepared case: {run_id}")
        vector_rows = [row["paired_residual_vector_left_du_dv_right_du_dv_px"] for row in rows]
        if vector_rows != case["residual_vectors_px"]:
            raise ValueError(f"case residual vectors differ from residual-vector artifact rows: {run_id}")
        if any(len(vector) != len(FOUR_VECTOR_COMPONENTS) for vector in vector_rows):
            raise ValueError(f"residual vector is not four components wide: {run_id}")
        vector_array = np.asarray(vector_rows, dtype=float)
        if not np.all(np.isfinite(vector_array)):
            raise ValueError(f"residual vector contains non-finite components: {run_id}")
        component_mean = np.mean(vector_array, axis=0).tolist()
        if not np.allclose(component_mean, case.get("residual_component_mean_px"), atol=1e-12, rtol=0.0):
            raise ValueError(f"registered residual component mean differs from exact vector inputs: {run_id}")
        row_set = sorted(vector_rows, key=canonical_json_bytes)
        case_audits.append({
            "run_id": run_id,
            "source_vector_count": len(vector_rows),
            "ordered_pair_ids_sha256": canonical_json_sha256(row_pair_ids),
            "four_component_row_set_sha256": canonical_json_sha256(row_set),
            "exact_input_rows_sha256": canonical_json_sha256(rows),
            "unique_registered_permutation_count": len({tuple(vector) for vector in permutations}),
            "all_permutations_preserve_whole_vector_rows": True,
        })
        exact_source_inputs.append({
            "run_id": run_id,
            "selected_pair_ids": row_pair_ids,
            "four_component_residual_vectors_px": vector_rows,
            "residual_component_mean_px": component_mean,
            "observed_bbox_centers_uv_px": [row["observed_bbox_centers_uv_px"] for row in rows],
            "true_reference_projection_uv_px": [row["true_reference_projection_uv_px"] for row in rows],
        })

    if set(registered_input_artifacts_sha256) != set(REGISTERED_INPUT_ARTIFACTS):
        raise ValueError("four-vector audit requires hashes for every registered preparation input artifact")
    return {
        "schema_version": "paper_review_four_vector_audit_v1",
        "status": "REGISTERED_BEFORE_FIT_EXECUTION",
        "permutation_seed": int(design["permutation_seed"]),
        "rng": design["rng"],
        "permutation_generation_draws": int(design["permutation_generation_draws"]),
        "unique_seeded_permutation_vectors": len({tuple(vector) for vector in permutations}),
        "permutation_count": permutation_count,
        "pair_count_per_calibration": pair_count,
        "source_run_count": len(source_runs),
        "source_runs": source_runs,
        "source_vector_count": len(residual_rows),
        "planned_vector_reassignments": len(source_runs) * permutation_count * pair_count,
        "expected_fit_row_count": len(source_runs) * (permutation_count + 1),
        "vector_shape": [pair_count, len(FOUR_VECTOR_COMPONENTS)],
        "vector_component_order": FOUR_VECTOR_COMPONENTS,
        "vector_definition": {
            "observed_uv_order": ["left_u", "left_v", "right_u", "right_v"],
            "projected_truth_uv_order": ["left_u", "left_v", "right_u", "right_v"],
            "residual_formula": "observed_bbox_center_uv_px - true_reference_projection_uv_px",
            "centered_permutation_formula": "residual_mean + (residual_vector - residual_mean)[permutation_indices, :]",
            "permutation_axis": "row axis only; one shared index vector reassigns each intact four-component row",
            "identity_handling": "unshuffled identity is the separate baseline and is excluded from the registered permutation census",
            "units": "pixels",
        },
        "coordinate_contract": {
            "ground_truth_position": "world ENU [east,north,up], metres",
            "camera_center_position": "world ENU [east,north,up], metres",
            "recorded_camera_orientation": "world-from-camera-link FLU, quaternion order XYZW",
            "optical_projection_frame": "OpenCV optical RDF [right,down,forward]",
            "image_coordinate_order": "left (u,v), then right (u,v), pixels",
        },
        "permutation_index_vectors": permutations,
        "case_audits": case_audits,
        "exact_source_inputs": exact_source_inputs,
        "registered_input_artifacts_sha256": registered_input_artifacts_sha256,
        "source_input_hashes": design["source_hashes"],
        "evaluation_source_hashes": design["evaluation_source_hashes"],
        "runtime_input_hashes": {
            key: value for key, value in design["inputs_and_runtime"].items()
            if key.endswith("_sha256")
        },
        "registered_index_vectors_preserve_whole_four_component_rows": True,
        "registered_fit_design_complete": len(source_runs) * (permutation_count + 1)
            == int(design["fit_case_count"]),
    }


def artifact_sha256_inventory(directory: Path, filenames: list[str]) -> dict[str, str]:
    """Return a receipt-ready SHA-256 inventory for named artifacts in one run root."""
    return {name: sha_file(Path(directory) / name) for name in filenames}


def prepare():
    if any(value is None for value in (OUT, TARGET, CASES, RESIDUALS, PREP, RESULTS, FOUR_VECTOR_AUDIT)):
        raise RuntimeError("configure an output root and run ID before preparing")
    if any(path.exists() for path in (TARGET, CASES, RESIDUALS, PREP, RESULTS, FOUR_VECTOR_AUDIT,
                                      OUT / "evaluation_inputs.jsonl")):
        raise RuntimeError("analysis output already exists; refusing overwrite")
    if np.__version__ != "1.24.4" or scipy.__version__ != "1.8.0":
        raise RuntimeError(f"requires archived NumPy/SciPy 1.24.4/1.8.0; got {np.__version__}/{scipy.__version__}")
    solver, solver_sha = archive_module()
    analysis, optical_rwc, GroundTruthSeries = get_campaign_helpers(solver)
    status, slots = source_slot_map()
    spec_path = PROTOCOL_PATH
    spec = read_json(spec_path)
    if spec.get("document_version") != "1.2" or spec.get("schema_version") != "stereo_calibration_campaign_v1_2":
        raise RuntimeError("unexpected frozen v1.2 protocol")
    intrinsics = {key: float(spec["camera"][key]) for key in ("fx_px", "fy_px", "cx_px", "cy_px")}

    # Record code/environment and frozen protocol identity before building cases.
    code_inputs = {
        "permutation_runner_sha256": sha_file(Path(__file__).resolve()),
        "archived_solver_sha256": solver_sha,
        "analysis_run_manifest_sha256": sha_file(ANALYSIS / "analysis_run_manifest.json"),
        "analysis_helper_sha256": read_json(ANALYSIS / "analysis_run_manifest.json")["algorithm_sha256"]["analyze_campaign.py"],
        "live_analysis_helper_sha256_not_used": sha_file(SIM / "campaigns/stereo_v1_1/analyze_campaign.py"),
        "camera_frame_contract_sha256": sha_file(SIM / "campaigns/stereo_v1_1/camera_frame_contract.py"),
        "gt_alignment_sha256": sha_file(SIM / "campaigns/stereo_v1_1/gt_alignment.py"),
        "analysis_inputs_sha256": sha_file(SIM / "campaigns/stereo_v1_1/analysis_inputs.py"),
        "protocol_sha256": sha_file(spec_path),
        "source_snapshot_zip_sha256": sha_file(ARCHIVE),
        "numpy_version": np.__version__,
        "scipy_version": scipy.__version__,
        "python_executable": sys.executable,
        "intrinsics": intrinsics,
    }
    raw_names = ["camera_truth.json", "ground_truth.jsonl", "workbook_parameters.json", "image_index.jsonl",
                 "events.jsonl"]
    if OBSERVATIONS_ROOT is None:
        raw_names.extend(DETECTOR_ANNOTATION_FILES)
    case_names = ["sensor_observations.json", "trial_config.json", "calibration_results/C_no_drone_rtk_joint__RPY_IMU.json",
                  "evaluation_sensor_observations.json", "evaluation_results/C_no_drone_rtk_joint__RPY_IMU.json"]
    prepared_cases = []
    residual_rows = []
    source_hashes = {}
    selections = {}
    v0_inputs = {}
    detector_source_records = {}

    for path_id, repetition in SOURCE_RUNS:
        run_id = f"G0-{path_id}-R{repetition:02d}"
        slot = slots[run_id]
        attempt = source_attempt(slot)
        raw_hashes = verify_attempt_files(attempt, raw_names)
        source_hashes[run_id] = {f"raw/{name}": value for name, value in raw_hashes.items()}

        analysis_cases = sorted((ANALYSIS / "derived" / run_id).glob("*/trial_000/Y0/matched_200"))
        if len(analysis_cases) != 1:
            raise RuntimeError(f"expected one frozen MC000/Y0/matched-200 case in analysis root for {run_id}; got {len(analysis_cases)}")
        case = analysis_cases[0]
        case_hashes = verify_case_checksums(case, "calibration_checksums.json", case_names[:3])
        # Evaluation output has its own checksum receipt.
        eval_hashes = verify_case_checksums(case, "evaluation_checksums.json", [case_names[3], case_names[4]])
        source_hashes[run_id].update({f"analysis/{name}": value for name, value in case_hashes.items()})
        source_hashes[run_id].update({f"analysis/{name}": value for name, value in eval_hashes.items()})
        sensor = read_json(case / "sensor_observations.json")
        config = read_json(case / "trial_config.json")
        old_fit = read_json(case / case_names[2])
        eval_sensor = read_json(case / "evaluation_sensor_observations.json")
        old_eval = read_json(case / case_names[4])
        if (config["calibration_run_id"] != run_id or config["evaluation_run_id"] != f"G0-V0-R{repetition:02d}"
                or config["trial_index"] != TRIAL or config["yaw_case"] != "Y0" or config["sample_scope"] != "matched_200"
                or config["pixel_sigma_px"] != 1.0 or config["initial_yaw_rad"] != {"left": 0.0, "right": 0.0}
                or sensor["monte_carlo_trial_index"] != TRIAL or eval_sensor["monte_carlo_trial_index"] != TRIAL
                or sensor["shared_sensor_key"] != f"stereo_v1_1:G0:R{repetition:02d}:MC000"
                or eval_sensor["shared_sensor_key"] != sensor["shared_sensor_key"]):
            raise RuntimeError(f"frozen MC000/Y0 case contract mismatch: {run_id}")
        if old_fit["convergence_status"] != "CONVERGED" or old_fit["attitude_variant"] != VARIANT or old_fit["method"] != METHOD:
            raise RuntimeError(f"archived comparison fit is not converged C/RPY_IMU: {run_id}")
        if OBSERVATIONS_ROOT is None and (old_eval["evaluation_status"] != "EVALUATED"
                                          or old_eval["metrics"].get("position_3d_rmse_m") is None):
            raise RuntimeError(f"archived held-out V0 evaluation unavailable: {run_id}")

        obs_dir, annotation_provenance = residual_observation_directory(analysis, slot, attempt)
        annotation_provenance["observation_directory"] = str(obs_dir.relative_to(PROJECT))
        detector_source_records[run_id] = annotation_provenance
        pairs, pair_summary = analysis._image_pairs(CAMPAIGN, slot, OBSERVATIONS_ROOT)
        selected_ids = old_fit["selected_pair_ids"]
        if len(selected_ids) != PAIR_COUNT or len(set(selected_ids)) != PAIR_COUNT:
            raise RuntimeError(f"archived matched-200 selection is invalid: {run_id}")
        selected_pairs = select_pairs_by_frozen_ids(
            pairs, selected_ids, source_label=f"{annotation_provenance['source_kind']}:{run_id}")
        # Confirm the archived deterministic selector agrees with the stored IDs.
        if OBSERVATIONS_ROOT is None:
            deterministic = analysis._select_time_stratified(pairs, PAIR_COUNT)
            if [row["pair_id"] for row in deterministic] != selected_ids:
                raise RuntimeError(f"recomputed time-stratified pair selection differs from archive: {run_id}")
        selections[run_id] = selected_ids

        camera_truth = read_json(attempt / "camera_truth.json")["camera_payloads"]
        truth_series = GroundTruthSeries(read_jsonl(attempt / "ground_truth.jsonl"))
        observed4 = []
        projected4 = []
        alignments = []
        for pair in selected_pairs:
            gt = truth_series.align(pair["simulation_epoch"], pair["timestamp_ns"])
            if gt.status not in ("EXACT", "INTERPOLATED") or gt.position_world_enu_m is None:
                raise RuntimeError(f"unavailable GT at selected pair {run_id}/{pair['pair_id']}: {gt.status}")
            world = np.asarray(gt.position_world_enu_m, dtype=float)
            uv_truth = []
            for side in ("left", "right"):
                truth_camera = camera_truth[side]
                center = np.asarray(truth_camera["observed_optical_position_world_enu_m"], dtype=float)
                rotation = optical_rwc(truth_camera["observed_optical_orientation_world_from_entity_xyzw"])
                camera_xyz = rotation.T @ (world - center)
                if not np.all(np.isfinite(camera_xyz)) or camera_xyz[2] <= 0:
                    raise RuntimeError(f"nonpositive true optical RDF depth {run_id}/{pair['pair_id']}/{side}")
                uv = [intrinsics["fx_px"] * camera_xyz[0] / camera_xyz[2] + intrinsics["cx_px"],
                      intrinsics["fy_px"] * camera_xyz[1] / camera_xyz[2] + intrinsics["cy_px"]]
                uv_truth.append(uv)
            observed = [*pair["left_uv_px"], *pair["right_uv_px"]]
            projected = [*uv_truth[0], *uv_truth[1]]
            observed4.append(observed)
            projected4.append(projected)
            alignments.append(gt.status)
            residual_rows.append({"run_id": run_id, "pair_id": pair["pair_id"], "timestamp_ns": pair["timestamp_ns"],
                                  "ground_truth_alignment": gt.status, "observed_bbox_centers_uv_px": observed,
                                  "true_reference_projection_uv_px": projected,
                                  "paired_residual_vector_left_du_dv_right_du_dv_px": [o - p for o, p in zip(observed, projected)]})
        obs_a = np.asarray(observed4, dtype=float)
        proj_a = np.asarray(projected4, dtype=float)
        residual_a = obs_a - proj_a
        if not np.allclose(proj_a + residual_a, obs_a, atol=1e-10, rtol=0.0):
            raise RuntimeError(f"identity reprojection residual reconstruction failed: {run_id}")
        if len(set(alignments)) == 0:
            raise RuntimeError("no aligned calibration truth")
        selected_case = {
            "run_id": run_id, "path_id": path_id, "repetition": repetition,
            "evaluation_run_id": config["evaluation_run_id"], "source_attempt_relative": str(attempt.relative_to(PROJECT)),
            "analysis_case_relative": str(case.relative_to(PROJECT)), "source_pair_summary": pair_summary,
            "detector_observation_source": annotation_provenance,
            "selected_pair_ids": selected_ids, "sensor_observations": sensor,
            "evaluation_sensor_observations": eval_sensor, "trial_config": config,
            "archived_fit": (old_fit if OBSERVATIONS_ROOT is None else
                             {"selected_pair_ids": selected_ids,
                              "archive_fit_sha256": sha_file(case / case_names[2]),
                              "role": "pair-selection identity only; cached image point values are not used"}),
            "archived_evaluation": (old_eval if OBSERVATIONS_ROOT is None else
                                    {"role": "legacy metric is not used for detector replacement"}),
            "selected_image_pairs": selected_pairs, "projected_truth_uv_px": projected4,
            "observed_uv_px": observed4, "residual_vectors_px": residual_a.tolist(),
            "residual_component_mean_px": residual_a.mean(axis=0).tolist(),
            "truth_alignment_counts": {key: alignments.count(key) for key in sorted(set(alignments))},
        }
        prepared_cases.append(selected_case)

        v0_id = config["evaluation_run_id"]
        v0_slot = slots[v0_id]
        v0_attempt = source_attempt(v0_slot)
        if v0_id not in v0_inputs:
            v0_hashes = verify_attempt_files(v0_attempt, raw_names)
            v0_observation_dir, v0_annotation_provenance = residual_observation_directory(analysis, v0_slot, v0_attempt)
            v0_annotation_provenance["observation_directory"] = str(v0_observation_dir.relative_to(PROJECT))
            detector_source_records[v0_id] = v0_annotation_provenance
            v0_all_pairs, v0_all_summary = analysis._image_pairs(CAMPAIGN, v0_slot, OBSERVATIONS_ROOT)
            v0_pairs = analysis._select_time_stratified(v0_all_pairs, PAIR_COUNT)
            if len(v0_pairs) != PAIR_COUNT:
                raise RuntimeError(f"matched V0 evaluation selection unavailable: {v0_id}")
            v0_summary = {**v0_all_summary, "nominal_science_pair_count": PAIR_COUNT,
                          "both_detected_science_pair_count": PAIR_COUNT}
            v0_truth = GroundTruthSeries(read_jsonl(v0_attempt / "ground_truth.jsonl"))
            v0_inputs[v0_id] = {"run_id": v0_id, "attempt_relative": str(v0_attempt.relative_to(PROJECT)),
                                "input_hashes": {f"raw/{n}": h for n, h in v0_hashes.items()},
                                "pair_summary": v0_summary, "all_detected_pair_count": len(v0_all_pairs),
                                "matched_200_selected_pair_ids": [row["pair_id"] for row in v0_pairs],
                                "pairs": v0_pairs}

    # Evaluation sensor records must be identical between paired calibration paths per repetition.
    for repetition in range(1, 6):
        p2 = next(c for c in prepared_cases if c["run_id"] == f"G0-P2-R{repetition:02d}")
        p4 = next(c for c in prepared_cases if c["run_id"] == f"G0-P4-R{repetition:02d}")
        if p2["evaluation_sensor_observations"] != p4["evaluation_sensor_observations"]:
            raise RuntimeError(f"paired P2/P4 V0 MC000 sensor inputs differ at R{repetition:02d}")

    permutations, draws = make_permutations()
    design = {
        "schema_version": "paper_review_residual_permutation_design_v1",
        "created_before_fit_execution": True,
        "source_campaign": str(CAMPAIGN.relative_to(PROJECT)),
        "analysis_root": str(ANALYSIS.relative_to(PROJECT)),
        "solver_archive": str(ARCHIVE.relative_to(PROJECT)),
        "protocol_path": str(PROTOCOL_PATH.relative_to(PROJECT)),
        "detector_observations_root": (str(OBSERVATIONS_ROOT.relative_to(PROJECT))
                                        if OBSERVATIONS_ROOT is not None else None),
        "detector_input_mode": "validated_external_replay_manifest" if OBSERVATIONS_ROOT is not None else "saved_attempt_annotations",
        "detector_observation_provenance": detector_source_records,
        "analysis_case_paths": {case["run_id"]: case["analysis_case_relative"] for case in prepared_cases},
        "residual_pixel_source_contract": "All observed left/right bbox centers used for residuals are loaded from the declared detector observation source; archived fit files provide selected_pair_ids only in replacement mode, never pixel coordinates.",
        "output_directory_from_repo_root": OUT.relative_to(PROJECT).as_posix(),
        "run_id": OUTPUT_RUN_ID,
        "registered_four_vector_audit": {
            "path": "four_vector_audit.json",
            "schema_version": "paper_review_four_vector_audit_v1",
            "registration_stage": "before_fit_execution",
        },
        "source_analysis_id": read_json(ANALYSIS / "analysis_run_manifest.json").get("analysis_id"),
        "source_runs": [c["run_id"] for c in prepared_cases],
        "evaluation_runs": [f"G0-V0-R{i:02d}" for i in range(1, 6)],
        "method": METHOD, "attitude_variant": VARIANT, "rig": "G0", "sensor_mc_id": TRIAL,
        "paths": ["P2", "P4"], "repetitions": [1, 2, 3, 4, 5],
        "pair_count_per_calibration": PAIR_COUNT,
        "pair_selection": ("archived MC000/Y0/matched_200 IDs; in external detector replay mode, IDs define only a fixed paired mask and missing IDs fail closed"),
        "yaw_case": "Y0", "initial_yaw_rad": {"left": 0.0, "right": 0.0}, "pixel_sigma_px": 1.0,
        "permutation_count": N_PERMUTATIONS, "permutation_seed": SEED, "rng": "NumPy PCG64",
        "permutation_generation_draws": draws, "permutation_index_vectors": permutations,
        "permutation_apply": "one identical permutation vector reassigns intact four-component residual rows for all run cases; source mean is added back after permuting centered vectors",
        "baseline": "identity/no shuffle, detections from the declared detector annotation source",
        "residual_definition": "observed YOLO bbox center minus projection of time-aligned simulated vehicle_reference_link world ENU position through recorded true optical camera pose and frozen intrinsics",
        "evaluation_pair_selection": "same G0 V0 repetition; deterministic time-stratified 200-pair matched subset, fixed once before fitting",
        "outcome": "same-repetition G0 V0 matched-200 segment 3D RMSE; primary contrast mean(P4 RMSE - P2 RMSE) over R01-R05",
        "fit_case_count": 2 * 5 * (N_PERMUTATIONS + 1), "historical_claim": False,
        "legacy_reproduction_gate": ("archived identity fit/evaluation reproduction" if OBSERVATIONS_ROOT is None
                                     else "not applicable: replacement detector annotations alter the estimator image inputs"),
        "inputs_and_runtime": code_inputs,
        "source_hashes": source_hashes,
        "evaluation_source_hashes": {run: data["input_hashes"] for run, data in v0_inputs.items()},
        "source_case_ids_and_pair_ids": selections,
        "limitations": [
            "new offline sensitivity analysis; does not recover historical permutation provenance",
            "one fixed sensor MC realization per repetition; permutation spread is not MC uncertainty",
            "four-component reprojection residual includes reference-point/bbox offset and other projection/model error; not pure detector localization error",
            "permutation jointly changes temporal and position association; does not isolate a temporal-correlation cause",
        ],
    }
    write_json(TARGET, design)
    write_jsonl(CASES, prepared_cases)
    write_jsonl(RESIDUALS, residual_rows)
    evaluation_inputs_path = OUT / "evaluation_inputs.jsonl"
    write_jsonl(evaluation_inputs_path, list(v0_inputs.values()))
    registered_artifacts = artifact_sha256_inventory(
        OUT, REGISTERED_INPUT_ARTIFACTS)
    vector_audit = build_four_vector_audit(design, prepared_cases, residual_rows, registered_artifacts)
    write_json(FOUR_VECTOR_AUDIT, vector_audit)
    receipt = {"status": "PREPARED_INPUTS_HASHED_AND_DESIGN_REGISTERED", "fits_run": False,
               "design_sha256": sha_file(TARGET), "case_inputs_sha256": sha_file(CASES),
               "residual_vectors_sha256": sha_file(RESIDUALS),
               "evaluation_inputs_sha256": sha_file(evaluation_inputs_path),
               "four_vector_audit_sha256": sha_file(FOUR_VECTOR_AUDIT),
               "registered_artifacts_sha256": {
                   **registered_artifacts,
                   "four_vector_audit.json": sha_file(FOUR_VECTOR_AUDIT),
               },
               "prepared_source_case_count": len(prepared_cases), "selected_residual_vector_count": len(residual_rows),
               "fit_case_count": design["fit_case_count"], "all_gt_aligned": True, "all_true_depth_positive": True,
               "identity_residual_reconstruction_max_abs_px": float(np.max(np.abs(np.asarray(residual_rows[0]["observed_bbox_centers_uv_px"]) - (np.asarray(residual_rows[0]["true_reference_projection_uv_px"]) + np.asarray(residual_rows[0]["paired_residual_vector_left_du_dv_right_du_dv_px"]))))),
               "coordinate_contract": "GT/camera centers world ENU east,north,up m; camera-link FLU XYZW explicitly converted to optical RDF right,down,forward; image pixels u,v"}
    write_json(PREP, receipt)
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


def reverify_prepared_inputs(design):
    # All actual source inputs are rehashed before fit execution.
    _, slots = source_slot_map()
    for run_id, entries in design["source_hashes"].items():
        for key, expected in entries.items():
            if key.startswith("raw/"):
                attempt = source_attempt(slots[run_id])
                path = attempt / key[len("raw/"):]
            else:
                p = key[len("analysis/"):]
                case = (PROJECT / design["analysis_case_paths"][run_id]).resolve()
                if not case.is_relative_to(ANALYSIS.resolve()):
                    raise RuntimeError(f"registered analysis case escapes analysis root: {case}")
                path = case / p
            if sha_file(path) != expected:
                raise RuntimeError(f"prepared input changed before execution: {path}")
    for run_id, entries in design["evaluation_source_hashes"].items():
        attempt = source_attempt(slots[run_id])
        for key, expected in entries.items():
            if sha_file(attempt / key[len("raw/"):]) != expected:
                raise RuntimeError(f"prepared V0 input changed before execution: {attempt / key}")
    if OBSERVATIONS_ROOT is not None:
        from campaigns.stereo_v1_1.analysis_inputs import observation_directory
        for run_id, recorded in design["detector_observation_provenance"].items():
            slot = slots[run_id]
            directory = observation_directory(CAMPAIGN, slot, OBSERVATIONS_ROOT)
            verified = verify_detector_observation_manifest(
                directory, run_id, slot["attempts"][-1]["attempt_id"])
            if (verified["replay_admission_sha256"] != recorded["replay_admission_sha256"]
                    or verified["annotation_output_sha256"] != recorded["annotation_output_sha256"]):
                raise RuntimeError(f"detector replay annotation manifest changed after preparation: {run_id}")
    for path, key in ((ARCHIVE, "source_snapshot_zip_sha256"),
                      (Path(__file__).resolve(), "permutation_runner_sha256"),
                      (ANALYSIS / "analysis_run_manifest.json", "analysis_run_manifest_sha256"),
                      (SIM / "campaigns/stereo_v1_1/camera_frame_contract.py", "camera_frame_contract_sha256"),
                      (SIM / "campaigns/stereo_v1_1/gt_alignment.py", "gt_alignment_sha256"),
                      (SIM / "campaigns/stereo_v1_1/analysis_inputs.py", "analysis_inputs_sha256"),
                      (PROTOCOL_PATH, "protocol_sha256")):
        if sha_file(path) != design["inputs_and_runtime"][key]:
            raise RuntimeError(f"prepared code/protocol changed before execution: {path}")


def run():
    if any(value is None for value in (OUT, TARGET, CASES, RESIDUALS, PREP, RESULTS, FOUR_VECTOR_AUDIT)):
        raise RuntimeError("configure an output root and run ID before execution")
    evaluation_inputs_path = OUT / "evaluation_inputs.jsonl"
    if not all(path.is_file() for path in (TARGET, CASES, RESIDUALS, PREP, FOUR_VECTOR_AUDIT,
                                           evaluation_inputs_path)):
        raise RuntimeError("run requires a completed prepare stage")
    if RESULTS.exists():
        raise RuntimeError("case output already exists; refusing overwrite")
    receipt = read_json(PREP)
    if receipt.get("fits_run") is not False or receipt.get("status") != "PREPARED_INPUTS_HASHED_AND_DESIGN_REGISTERED":
        raise RuntimeError("preparation receipt is invalid")
    for path, key in ((TARGET, "design_sha256"), (CASES, "case_inputs_sha256"),
                      (RESIDUALS, "residual_vectors_sha256"),
                      (evaluation_inputs_path, "evaluation_inputs_sha256"),
                      (FOUR_VECTOR_AUDIT, "four_vector_audit_sha256")):
        if sha_file(path) != receipt[key]:
            raise RuntimeError(f"registered artifact modified after preparation: {path}")
    registered_artifacts = receipt.get("registered_artifacts_sha256") or {}
    if set(registered_artifacts) != set(REGISTERED_INPUT_ARTIFACTS + ["four_vector_audit.json"]):
        raise RuntimeError("preparation receipt has an incomplete registered artifact SHA-256 inventory")
    for name, expected_sha in registered_artifacts.items():
        if sha_file(OUT / name) != expected_sha:
            raise RuntimeError(f"registered artifact modified after preparation: {OUT / name}")
    design = read_json(TARGET)
    active_roots = {
        "source_campaign": str(CAMPAIGN.relative_to(PROJECT)),
        "analysis_root": str(ANALYSIS.relative_to(PROJECT)),
        "solver_archive": str(ARCHIVE.relative_to(PROJECT)),
        "protocol_path": str(PROTOCOL_PATH.relative_to(PROJECT)),
        "detector_observations_root": (str(OBSERVATIONS_ROOT.relative_to(PROJECT))
                                        if OBSERVATIONS_ROOT is not None else None),
        "output_directory_from_repo_root": OUT.relative_to(PROJECT).as_posix(),
        "run_id": OUTPUT_RUN_ID,
    }
    if any(design.get(key) != value for key, value in active_roots.items()):
        raise RuntimeError("run input/output roots differ from the prepared design; pass the same CLI roots used by prepare")
    if (design["fit_case_count"] != 1010 or len(design["permutation_index_vectors"]) != 100
            or design.get("registered_four_vector_audit") != {
                "path": "four_vector_audit.json",
                "schema_version": "paper_review_four_vector_audit_v1",
                "registration_stage": "before_fit_execution",
            }):
        raise RuntimeError("fixed design matrix changed")
    prepared_cases = read_jsonl(CASES)
    residual_rows = read_jsonl(RESIDUALS)
    evaluation_inputs = read_jsonl(evaluation_inputs_path)
    current_registered_artifacts = artifact_sha256_inventory(
        OUT, REGISTERED_INPUT_ARTIFACTS)
    expected_audit = build_four_vector_audit(design, prepared_cases, residual_rows,
                                             current_registered_artifacts)
    if read_json(FOUR_VECTOR_AUDIT) != expected_audit:
        raise RuntimeError("registered four-vector audit does not match its exact prepared inputs")
    if np.__version__ != "1.24.4" or scipy.__version__ != "1.8.0":
        raise RuntimeError("environment no longer matches frozen NumPy/SciPy")
    reverify_prepared_inputs(design)
    solver, solver_sha = archive_module()
    if solver_sha != design["inputs_and_runtime"]["archived_solver_sha256"]:
        raise RuntimeError("solver archive identity changed")
    analysis, _, GroundTruthSeries = get_campaign_helpers(solver)
    v0_data = {row["run_id"]: row for row in evaluation_inputs}
    output_rows = []
    paired = {}
    identity_qa = []
    vector_reassignments_applied = 0
    for source in read_jsonl(CASES):
        run_id = source["run_id"]
        path_id = source["path_id"]
        repetition = source["repetition"]
        original_pairs = source["selected_image_pairs"]
        projected = np.asarray(source["projected_truth_uv_px"], dtype=float)
        observed = np.asarray(source["observed_uv_px"], dtype=float)
        residual = np.asarray(source["residual_vectors_px"], dtype=float)
        mean = residual.mean(axis=0)
        if residual.shape != (PAIR_COUNT, 4) or not np.all(np.isfinite(residual)):
            raise RuntimeError(f"invalid residual matrix: {run_id}")
        evaluation_id = source["evaluation_run_id"]
        ev = v0_data[evaluation_id]
        attempt = (PROJECT / ev["attempt_relative"]).resolve()
        gt_series = GroundTruthSeries(read_jsonl(attempt / "ground_truth.jsonl"))
        eval_pairs = ev["pairs"]
        eval_summary = ev["pair_summary"]
        sensor = source["sensor_observations"]
        eval_sensor = source["evaluation_sensor_observations"]
        centers = {side: eval_sensor["cameras"][side]["optical_center_rtk_position_world_enu_m"] for side in ("left", "right")}
        cfg0 = source["trial_config"]
        cfg = {key: cfg0[key] for key in ("schema_version", "initial_yaw_rad", "pixel_sigma_px", "mc_seed",
                                          "calibration_run_id", "evaluation_run_id", "yaw_case", "trial_index", "sample_scope")}
        case_fit_rows = [("identity", None, original_pairs)]
        for perm_i, index in enumerate(design["permutation_index_vectors"]):
            idx = np.asarray(index, dtype=int)
            centered_residual = residual - mean
            shuffled_centered = centered_residual[idx, :]
            expected_shuffled_centered = np.asarray([centered_residual[source_index, :] for source_index in index])
            if not np.array_equal(shuffled_centered, expected_shuffled_centered):
                raise RuntimeError("permutation failed to preserve intact four-component residual rows")
            shuffled_residual = mean + shuffled_centered
            vector_reassignments_applied += len(idx)
            synthetic_pairs = []
            new_uv = projected + shuffled_residual
            for i, old in enumerate(original_pairs):
                row = dict(old)
                row["left_uv_px"] = new_uv[i, 0:2].tolist()
                row["right_uv_px"] = new_uv[i, 2:4].tolist()
                synthetic_pairs.append(row)
            case_fit_rows.append((f"perm_{perm_i + 1:03d}", perm_i, synthetic_pairs))

        for case_id, perm_i, image_pairs in case_fit_rows:
            if case_id == "identity":
                identity_error = float(np.max(np.abs(np.asarray([[*row["left_uv_px"], *row["right_uv_px"]] for row in image_pairs]) - observed)))
                identity_qa.append({"run_id": run_id, "max_abs_reconstruction_error_px": identity_error})
                if identity_error > 1e-9:
                    raise RuntimeError(f"identity changed input pixels: {run_id}")
            fit = solver.solve_calibration(method=METHOD, attitude_variant=VARIANT,
                                           sensor_observations=sensor, trial_config=cfg,
                                           image_pairs=image_pairs,
                                           intrinsics={key: float(design["inputs_and_runtime"]["intrinsics"][key]) for key in ("fx_px", "fy_px", "cx_px", "cy_px")},
                                           drone_rtk_observations=None)
            eval_metrics = analysis._evaluate_pose(eval_pairs, eval_summary, centers, fit["estimated_R_WC"],
                                                   design["inputs_and_runtime"]["intrinsics"], gt_series)
            rmse = eval_metrics.get("position_3d_rmse_m")
            if case_id == "identity":
                if OBSERVATIONS_ROOT is None:
                    archived_fit = source["archived_fit"]
                    max_angle = max(abs(float(fit["estimated_phi_theta_psi_rad"][side][i])-
                                          float(archived_fit["estimated_phi_theta_psi_rad"][side][i]))
                                    for side in ("left", "right") for i in range(3))
                    old_rmse = float(source["archived_evaluation"]["metrics"]["position_3d_rmse_m"])
                    if fit["convergence_status"] != archived_fit["convergence_status"] or max_angle > 1e-8:
                        raise RuntimeError(f"unshuffled fit failed archived reproduction gate: {run_id}, max angle {max_angle}")
                    if rmse is None or abs(float(rmse)-old_rmse) > 1e-6:
                        raise RuntimeError(f"unshuffled evaluation failed archived reproduction gate: {run_id}, {rmse} vs {old_rmse}")
                    identity_gate = "PASS_ARCHIVED_FIT_AND_V0_REPRODUCTION"
                else:
                    if fit["convergence_status"] != "CONVERGED" or rmse is None:
                        identity_gate = "REPLACEMENT_DETECTOR_IDENTITY_NONCONVERGED_OR_UNEVALUATED"
                    else:
                        identity_gate = "REPLACEMENT_DETECTOR_IDENTITY_FIT_EVALUATED; archived metric comparison not applicable"
            row = {"run_id": run_id, "path_id": path_id, "repetition": repetition,
                   "evaluation_run_id": evaluation_id, "case_id": case_id, "permutation_index": perm_i,
                   "sensor_mc_id": TRIAL, "method": METHOD, "attitude_variant": VARIANT,
                   "convergence_status": fit["convergence_status"],
                   "estimated_phi_theta_psi_rad": fit["estimated_phi_theta_psi_rad"],
                   "optimizer_components": fit["conditioning"]["fit_components"],
                   "position_3d_rmse_m": rmse, "position_3d_p95_m": eval_metrics.get("position_3d_p95_m"),
                   "valid_position_estimate_count": eval_metrics.get("valid_position_estimate_count"),
                   "both_detected_pair_count": eval_metrics.get("both_detected_pair_count"),
                   "ground_truth_alignment_status_counts": eval_metrics.get("ground_truth_alignment_status_counts"),
                   "calibration_observation_count": fit["observation_count"],
                   "selected_pair_ids_sha256": sha_bytes("\n".join(source["selected_pair_ids"]).encode()),
                   "residual_annotation_source_kind": source["detector_observation_source"]["source_kind"],
                   "legacy_reproduction_gate": (identity_gate if case_id == "identity" else None)}
            output_rows.append(row)
            paired[(case_id, repetition, path_id)] = rmse
    if vector_reassignments_applied != expected_audit["planned_vector_reassignments"]:
        raise RuntimeError("executed four-vector reassignment count differs from registered census")
    write_jsonl(RESULTS, output_rows)

    deltas = []
    for case_id in ["identity", *[f"perm_{i:03d}" for i in range(1, N_PERMUTATIONS + 1)]]:
        values = []
        for repetition in range(1, 6):
            p2 = paired[(case_id, repetition, "P2")]
            p4 = paired[(case_id, repetition, "P4")]
            delta = (float(p4) - float(p2)) if p2 is not None and p4 is not None else None
            values.append(delta)
            deltas.append({"case_id": case_id, "permutation_index": None if case_id == "identity" else int(case_id[-3:])-1,
                           "repetition": repetition, "P2_RMSE_m": p2, "P4_RMSE_m": p4,
                           "P4_minus_P2_RMSE_m": delta})
        paired[case_id + "_mean_delta"] = (float(np.mean(values)) if all(value is not None for value in values) else None)

    baseline_delta = paired["identity_mean_delta"]
    complete_permutations = [paired[f"perm_{i:03d}_mean_delta"] for i in range(1, N_PERMUTATIONS + 1)
                             if paired[f"perm_{i:03d}_mean_delta"] is not None]
    perm_deltas = np.asarray(complete_permutations, dtype=float)
    if not len(perm_deltas):
        raise RuntimeError("no complete permutation-level path contrasts")
    summary = {
        "schema_version": "paper_review_residual_permutation_results_v1",
        "design_sha256": sha_file(TARGET), "case_results_sha256": sha_file(RESULTS),
        "four_vector_audit_sha256": sha_file(FOUR_VECTOR_AUDIT),
        "planned_fit_cases": design["fit_case_count"], "executed_fit_cases": len(output_rows),
        "whole_four_component_vector_reassignments": vector_reassignments_applied,
        "optimizer_converged_cases": sum(row["convergence_status"] == "CONVERGED" for row in output_rows),
        "optimizer_failed_or_rank_deficient_cases": sum(row["convergence_status"] != "CONVERGED" for row in output_rows),
        "finite_evaluation_cases": sum(row["position_3d_rmse_m"] is not None for row in output_rows),
        "identity_mean_P4_minus_P2_RMSE_m": baseline_delta,
        "complete_permutation_contrast_count": int(len(perm_deltas)),
        "permutation_mean_delta_m": float(np.mean(perm_deltas)),
        "permutation_median_delta_m": float(np.median(perm_deltas)),
        "permutation_q05_delta_m": float(np.quantile(perm_deltas, .05, method="linear")),
        "permutation_q95_delta_m": float(np.quantile(perm_deltas, .95, method="linear")),
        "permutation_delta_min_m": float(np.min(perm_deltas)),
        "permutation_delta_max_m": float(np.max(perm_deltas)),
        "fraction_permutations_P4_better_than_P2": float(np.mean(perm_deltas < 0)),
        "fraction_permutations_P2_better_than_P4": float(np.mean(perm_deltas > 0)),
        "fraction_permutations_tied": float(np.mean(perm_deltas == 0)),
        "identity_rerun_gate": ("PASS_ARCHIVED_FIT_AND_V0_REPRODUCTION" if OBSERVATIONS_ROOT is None
                                 else "NOT_APPLICABLE_REPLACEMENT_DETECTOR_SOURCE"),
        "fit_failure_cases": [row["run_id"] + "/" + row["case_id"] for row in output_rows if row["convergence_status"] != "CONVERGED"],
        "interpretation_boundary": "descriptive response to reassignment of the paired four-component residual vectors in one fixed MC000 sensor realization; not historical provenance, MC uncertainty, a pure detector-error test, or a temporal-only causal estimate",
    }
    with (OUT / "paired_deltas.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(deltas[0]))
        writer.writeheader(); writer.writerows(deltas)
    write_json(OUT / "permutation_summary.json", summary)
    qa = {"status": "PASS" if summary["executed_fit_cases"] == 1010
          and summary["optimizer_failed_or_rank_deficient_cases"] == 0 and summary["finite_evaluation_cases"] == 1010 else "REVIEW_REQUIRED",
          "identity_reconstruction": identity_qa,
          "all_100_permutation_case_counts": {f"perm_{i:03d}": sum(r["case_id"] == f"perm_{i:03d}" for r in output_rows) for i in range(1, 101)},
          "all_cases_have_200_calibration_pairs": all(r["calibration_observation_count"] == 200 for r in output_rows),
          "solver_failures": summary["fit_failure_cases"],
          "one_fixed_MC000_per_repetition": True,
          "all_100_permutations_have_five_paired_repetition_deltas": len(perm_deltas) == 100 and all(
              sum(1 for d in deltas if d["case_id"] == f"perm_{i:03d}" and d["P4_minus_P2_RMSE_m"] is not None) == 5 for i in range(1, 101)),
          "identity_rerun_gate": summary["identity_rerun_gate"],
          "replacement_detector_manifest_mode": OBSERVATIONS_ROOT is not None,
          "four_vector_audit_registered_and_verified": True,
          "whole_four_component_vector_reassignments": vector_reassignments_applied,
          "four_vector_audit_sha256": sha_file(FOUR_VECTOR_AUDIT),
          "old_cached_image_points_used": False,
          "warnings": ["This is not historical M5 reproduction.", "Any bbox-center/reference-point offset is part of the residual."]}
    write_json(OUT / "qa.json", qa)
    preparation_hashes = artifact_sha256_inventory(OUT, REGISTERED_PREPARATION_ARTIFACTS)
    output_hashes = artifact_sha256_inventory(OUT, RUN_OUTPUT_ARTIFACTS)
    run_receipt = {"status": qa["status"], "command": "run_paper_review_permutation_analysis.py run",
                   "output_directory_from_repo_root": OUT.relative_to(PROJECT).as_posix(), "run_id": OUTPUT_RUN_ID,
                   "preparation_artifacts_sha256": preparation_hashes,
                   "output_artifacts_sha256": output_hashes,
                   "registered_source_input_hashes": design["source_hashes"],
                   "registered_evaluation_source_hashes": design["evaluation_source_hashes"],
                   "registered_runtime_input_hashes": expected_audit["runtime_input_hashes"],
                   "design_sha256": sha_file(TARGET), "case_results_sha256": sha_file(RESULTS),
                   "residual_vectors_sha256": sha_file(RESIDUALS),
                   "four_vector_audit_sha256": sha_file(FOUR_VECTOR_AUDIT),
                   "paired_deltas_sha256": sha_file(OUT / "paired_deltas.csv"),
                   "summary_sha256": sha_file(OUT / "permutation_summary.json"),
                   "qa_sha256": sha_file(OUT / "qa.json"),
                   "coordinate_contract": "world ENU positions, camera-link FLU to optical RDF, image u/v",
                   "simulation_flights_run": 0}
    write_json(OUT / "run_receipt.json", run_receipt)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(json.dumps(qa, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign-root", default=None,
                        help="raw source campaign root (default: frozen original G0 campaign)")
    parser.add_argument("--detector-observations-root", default=None,
                        help="validated preprocessing/observations replay root; its replay_admission manifests become the sole residual-pixel source")
    parser.add_argument("--analysis-root", default=None,
                        help="frozen MC000 sensor/selection analysis root containing analysis_run_manifest.json")
    parser.add_argument("--solver-archive", default=None,
                        help="source ZIP containing the frozen solver/analyze helper members")
    parser.add_argument("--protocol-path", default=None,
                        help="frozen v1.2 protocol JSON; defaults under campaign-root")
    parser.add_argument("--output-root", default=None,
                        help="output parent under paper_review_resolution, or exact reviewer_gate_runs/<RUN_ID>/supplemental/permutation directory")
    parser.add_argument("--run-id", default=None,
                        help="new output directory ID (default: UTC timestamp; inferred from exact reviewer gate output root)")
    parser.add_argument("stage", choices=("prepare", "run"))
    return parser


def main(argv: list[str] | None = None):
    args = build_parser().parse_args(argv)
    reviewer_id = reviewer_gate_run_id(PROJECT, args.output_root)
    if reviewer_id is not None and args.run_id is not None and args.run_id != reviewer_id:
        raise ValueError("--run-id must match reviewer_gate_runs/<RUN_ID> in --output-root")
    run_id = (reviewer_id or args.run_id
              or ("residual_permutation_" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")))
    configure_input_roots(campaign_root=args.campaign_root, analysis_root=args.analysis_root,
                          solver_archive=args.solver_archive,
                          detector_observations_root=args.detector_observations_root,
                          protocol_path=args.protocol_path)
    output_directory = resolve_output_directory(PROJECT, args.output_root, run_id)
    if args.stage == "prepare":
        if output_directory.exists() or output_directory.is_symlink():
            raise FileExistsError(f"Refusing to overwrite an existing run directory: {output_directory}")
        output_directory.mkdir(parents=True)
    elif not output_directory.is_dir():
        raise FileNotFoundError(f"Prepared run directory does not exist: {output_directory}")
    configure_output_directory(output_directory, run_id)
    prepare() if args.stage == "prepare" else run()


if __name__ == "__main__":
    main()
