#!/usr/bin/env python3
"""Audit saved campaign inputs and write a plan; never execute an analysis.

Usage: python campaigns/stereo_v1_1/prepare_paper_reanalysis.py \
    --campaign-root recordings/stereo_v1_1/<campaign> --output /outside/input/plan.json

Only standard-library readers are imported: no solver, sensor generator, ROS,
Gazebo or PX4 entry point. The output is a new plan, not recovered paper results.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
import re
import zipfile
from pathlib import Path

IMU_LEVELS_DEG = (0.001, 0.005, 0.01, 0.02, 0.05, 0.1)
METHODS = ("A_rtk_independent", "B_rtk_joint", "C_no_drone_rtk_joint")
VARIANTS = ("YAW_ONLY", "RPY_IMU")
PATHS = ("P0", "P1", "P2", "P3", "P4")
TRIALS = tuple(range(0, 100, 5))
SNAPSHOT = "source_evidence/frozen_analysis_source_snapshot_001/analysis_sources.zip"
METADATA = ("run_manifest.json", "effective_config.json", "qc_report.json", "camera_truth.json",
            "controller_result.json", "events.jsonl", "image_index_summary.json", "observation_summary.json")
PAIR_FILES = ("paired_observations.jsonl", "observations_left.jsonl", "observations_right.jsonl")
VALID = {"VALID", "VALID_WITH_WARNINGS"}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    _require(isinstance(value, dict), f"expected JSON object: {path.name}")
    return value


def _rows(path: Path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                row = json.loads(line)
                _require(isinstance(row, dict), f"expected JSONL object: {path.name}")
                yield row


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _inside(root: Path, relative: str) -> Path:
    _require(isinstance(relative, str) and bool(relative), "missing relative source path")
    path = Path(relative)
    _require(not path.is_absolute(), "absolute source path is not portable")
    resolved = (root / path).resolve()
    _require(resolved.is_relative_to(root), f"source escapes campaign root: {relative}")
    return resolved


def _science_pairs(attempt: Path) -> dict:
    """Read saved detections inside the recorded science window, without fitting.

    This deliberately does not import analyze_campaign (which imports solvers).
    Counts are admission evidence only; matched-200 selection and GT/RTK time
    alignment remain NOT_RUN until a separately authorized executor exists.
    """
    events = list(_rows(attempt / "events.jsonl"))
    starts = [r for r in events if r.get("event") == "science_start"]
    ends = [r for r in events if r.get("event") == "science_end"]
    _require(len(starts) == len(ends) == 1, "one complete science window required")
    start, end = starts[0], ends[0]
    epoch = start["simulation_epoch"]
    first, last = start["simulation_timestamp_ns"], end["simulation_timestamp_ns"]
    _require(epoch == end["simulation_epoch"] and first <= last, "invalid science window")
    _require(_json(attempt / "controller_result.json").get("controller_status") == "science_completed",
             "partial science capture is not admitted by this paper plan")
    observations = {}
    for side in ("left", "right"):
        rows = list(_rows(attempt / f"observations_{side}.jsonl"))
        observations[side] = {r["frame_id"]: r for r in rows}
        _require(len(rows) == len(observations[side]), "duplicate source observation frame")
    seen = {name: set() for name in ("pair_id", "left_frame_id", "right_frame_id")}
    nominal = detected = eligible = 0
    for pair in _rows(attempt / "paired_observations.jsonl"):
        for field, values in seen.items():
            _require(isinstance(pair.get(field), str) and pair[field] not in values,
                     f"missing or reused {field}")
            values.add(pair[field])
        lt, rt = pair["left_image_timestamp_ns"], pair["right_image_timestamp_ns"]
        _require(abs(rt - lt) <= 1_000_000 and pair["pair_delta_ns"] == rt - lt,
                 "pair violates the 1 ms synchronization contract")
        stamp = pair["pair_midpoint_timestamp_ns"]
        _require(stamp == (lt + rt) // 2, "pair midpoint does not match exposures")
        if pair["simulation_epoch"] != epoch or not first <= stamp <= last:
            continue
        nominal += 1
        valid = True
        both_detected = True
        for side, exposure in (("left", lt), ("right", rt)):
            row = observations[side].get(pair[f"{side}_frame_id"])
            _require(row is not None, "paired frame has no source observation")
            _require(row["simulation_epoch"] == epoch and row["image_timestamp_ns"] == exposure,
                     "paired frame time/epoch disagrees with observation")
            if row.get("detection_status") != "DETECTED":
                both_detected = False
                valid = False
                continue
            uv = row.get("bbox_center_uv_px")
            valid = valid and isinstance(uv, list) and len(uv) == 2
            valid = valid and all(isinstance(v, (int, float)) and math.isfinite(v) for v in uv)
            valid = valid and 0 <= uv[0] < row["image_width_px"] and 0 <= uv[1] < row["image_height_px"]
        detected += int(both_detected)
        eligible += int(valid)
    return {"science_start_ns": first, "science_end_ns": last, "simulation_epoch": epoch,
            "synchronized_science_pairs": nominal, "both_detected_science_pairs": detected,
            "finite_in_image_both_detected_science_pairs": eligible,
            "selection_status": "NOT_RUN", "gt_rtk_alignment_status": "NOT_RUN"}


def _cases() -> list[dict]:
    cases = []
    for sigma, method, variant, path, rep, trial in itertools.product(
            IMU_LEVELS_DEG, METHODS, VARIANTS, PATHS, range(1, 6), TRIALS):
        run_id = f"G0-{path}-R{rep:02d}"
        cases.append({"case_key": f"{run_id}/MC{trial:03d}/imu_{sigma:g}deg/{method}/{variant}",
                      "calibration_run_id": run_id, "evaluation_run_id": f"G0-V0-R{rep:02d}",
                      "imu_sigma_deg": sigma, "method": method, "attitude_variant": variant,
                      "trial_index": trial, "execution_status": "NOT_RUN"})
    _require(len(cases) == len({r["case_key"] for r in cases}) == 18000, "case cardinality violation")
    return cases


def prepare_plan(campaign_root: Path, output: Path) -> dict:
    """Fail closed before writing, then exclusively create one external plan JSON."""
    root = campaign_root.resolve(strict=True)
    _require(root.is_dir(), "campaign root must be a directory")
    _require(not output.exists() and not output.is_symlink(), "output already exists")
    output = output.resolve()
    _require(not output.is_relative_to(root), "output must be outside the input campaign root")
    _require(output.parent.is_dir(), "output parent directory must already exist")
    hashes = {}

    def record(path: Path) -> str:
        value = _sha(path)
        hashes[path.relative_to(root).as_posix()] = value
        return value

    status = _json(root / "run_status.json")
    actual = _json(root / "manifest_actual.json")
    latest = _json(root / "analysis_latest.json")
    for name in ("run_status.json", "manifest_actual.json", "analysis_latest.json"):
        record(root / name)
    analysis_id = latest.get("analysis_id", "")
    _require(isinstance(analysis_id, str) and re.fullmatch(r"analysis_[a-zA-Z0-9_]+", analysis_id),
             "invalid frozen analysis identity")
    analysis = root / "analysis_versions" / analysis_id
    freeze = _json(analysis / "analysis_freeze.json")
    manifest = _json(analysis / "analysis_run_manifest.json")
    _require(record(analysis / "analysis_freeze.json") == latest["analysis_freeze_sha256"],
             "latest pointer and frozen analysis checksum disagree")
    record(analysis / "analysis_run_manifest.json")
    _require(manifest.get("analysis_id") == analysis_id and
             manifest["algorithm_sha256"] == freeze["algorithm_sha256"], "frozen source manifests disagree")
    _require({"calibration_solver.py", "analyze_campaign.py", "generate_sensor_observations.py",
              "generate_drone_rtk_observations.py"}.issubset(manifest["algorithm_sha256"]),
             "frozen source manifest lacks required numerical producers")
    protocol_identity = freeze["source_protocol"]
    _require(protocol_identity == manifest["source_protocol"], "frozen protocol manifests disagree")
    protocol_path = _inside(root, protocol_identity["source"])
    _require(record(protocol_path) == protocol_identity["sha256"], "frozen protocol hash mismatch")
    vehicle = _json(protocol_path)["vehicle"]
    _require(vehicle.get("reference_link") == "vehicle_reference_link" and
             vehicle.get("reference_definition_inspected") == "project_defined_vehicle_reference_at_base_link_origin"
             and vehicle.get("reference_offset_parent_m_inspected") == [0, 0, 0],
             "frozen base_link reference alias is not verified")
    reference_basis = {"source": protocol_identity["source"], "sha256": protocol_identity["sha256"],
                       "reference_definition_inspected": vehicle["reference_definition_inspected"],
                       "reference_offset_parent_m_inspected": vehicle["reference_offset_parent_m_inspected"]}
    snapshot = _inside(root, SNAPSHOT)
    record(snapshot)
    with zipfile.ZipFile(snapshot) as archive:
        for name, expected in manifest["algorithm_sha256"].items():
            _require(Path(name).name == name and name.endswith(".py"), "invalid archived source name")
            entry = f"apps/Simulation/campaigns/stereo_v1_1/{name}"
            _require(hashlib.sha256(archive.read(entry)).hexdigest() == expected,
                     f"frozen source hash mismatch: {name}")
    expected_runs = {f"G0-{path}-R{rep:02d}" for path in (*PATHS, "V0") for rep in range(1, 6)}
    expected_runs |= {f"G1-{path}-R{rep:02d}" for path in ("P0", "P4", "V0") for rep in range(1, 4)}
    slots = status["run_slots"]
    _require(status.get("planned_run_count") == status.get("valid_run_count") == len(slots) == 39
             and {r["run_id"] for r in slots} == expected_runs, "frozen 39-run census mismatch")
    attempts = actual["attempts"]
    _require(actual.get("planned_run_count") == 39 and actual.get("actual_attempt_count") == len(attempts),
             "actual attempt census mismatch")
    actual_by_id = {(r["run_id"], r["attempt_id"]): r for r in attempts}
    _require(len(actual_by_id) == len(attempts), "duplicate actual attempt identity")
    for attempt in attempts:
        _require(_inside(root, attempt["recording_path"]).is_dir(), "historical raw attempt directory missing")
    inventory = []
    for slot in sorted(slots, key=lambda r: r["run_id"]):
        run_id = slot["run_id"]
        group, path_id, rep_token = run_id.split("-")
        _require(slot["rig_group"] == group and slot["path_id"] == path_id and
                 slot["repetition"] == int(rep_token[1:]) and slot["status"] in VALID,
                 f"slot identity/status mismatch: {run_id}")
        attempt = slot["attempts"][-1]
        recorded = actual_by_id[(run_id, attempt["attempt_id"])]
        _require(recorded["recording_path"] == attempt["recording_path"] and
                 recorded["status"] == slot["status"], f"actual/status attempt mismatch: {run_id}")
        directory = _inside(root, attempt["recording_path"])
        checksum_path = directory / "checksums.sha256"
        _require(record(checksum_path) == manifest["source_attempt_checksums_sha256"][
            f"{run_id}/{attempt['attempt_id']}"], f"frozen attempt checksum mismatch: {run_id}")
        checksums = {line.split(maxsplit=1)[1].lstrip("*"): line.split(maxsplit=1)[0]
                     for line in checksum_path.read_text().splitlines() if line.strip()}
        names = (*METADATA, *PAIR_FILES, "ground_truth.jsonl") if group == "G0" else METADATA
        for name in names:
            source = _inside(root, (directory / name).relative_to(root).as_posix())
            _require(record(source) == checksums.get(name), f"raw metadata hash mismatch: {run_id}/{name}")
        for name in ("ground_truth.jsonl", "image_index.jsonl", "pair_index.jsonl"):
            _require((directory / name).is_file(), f"required input missing: {run_id}/{name}")
        _require((directory / "raw_images_or_lossless_bag").is_dir(), f"raw bag directory missing: {run_id}")
        raw_manifest = _json(directory / "run_manifest.json")
        _require(raw_manifest["run_id"] == run_id and raw_manifest["attempt_id"] == attempt["attempt_id"],
                 f"raw manifest identity mismatch: {run_id}")
        config = _json(directory / "effective_config.json")
        _require(config.get("camera_center_frame") == "gazebo_world_enu:east,north,up_m" and
                 config.get("camera_ray_frame") == "opencv_optical_rdf:right,down,forward" and
                 config.get("vehicle_reference_link") == "vehicle_reference_link", "coordinate contract mismatch")
        qc = _json(directory / "qc_report.json")
        _require(qc.get("status") == slot["status"], f"saved QC status mismatch: {run_id}")
        row = {"run_id": run_id, "attempt_id": attempt["attempt_id"],
               "recording_path": directory.relative_to(root).as_posix(), "saved_qc_status": qc["status"],
               "planned_for_paper": group == "G0"}
        if group == "G0":
            row["pairs"] = _science_pairs(directory)
            _require(row["pairs"]["finite_in_image_both_detected_science_pairs"] >= (1 if path_id == "V0" else 200),
                     f"insufficient science pairs: {run_id}")
        inventory.append(row)
    # Detect concurrent changes to every file actually hashed; never rewrite inputs.
    _require(all(_sha(_inside(root, name)) == value for name, value in hashes.items()),
             "input changed during preparation")
    plan = {
        "schema_version": "paper_reanalysis_plan_v1", "mode": "PLAN_ONLY", "execution_status": "NOT_RUN",
        "campaign_root_from_plan_directory": os.path.relpath(root, output.parent),
        "source_analysis_id": analysis_id, "source_dependencies": manifest.get("dependencies", {}),
        "preparer_sha256": _sha(Path(__file__)), "source_sha256": hashes,
        "audit": {"status": "PASS", "selected_raw_run_count": 39, "paper_input_run_count": 30,
                  "historical_attempt_directory_count": len(attempts), "inputs_modified": False,
                  "full_raw_bag_integrity": "NOT_RUN; existence and selected metadata hashes only",
                  "fresh_capture_qc": "NOT_RUN; saved QC statuses checked",
                  "g0_ground_truth_integrity": "PASS; all 30 files match frozen attempt checksums"},
        "coordinate_contract": {"world_position": "ENU east,north,up metres",
                                "camera_rays": "optical RDF right,down,forward",
                                "vehicle_reference": "base_link origin; recorded alias vehicle_reference_link",
                                "reference_alias_basis": reference_basis,
                                "attitude_computation_units": "radians", "reported_imu_sigma_units": "degrees"},
        "analysis_contract": {"imu_sigma_deg": list(IMU_LEVELS_DEG), "mc_identifiers": list(TRIALS),
                              "initial_yaw_deg": {"left": 0.0, "right": 0.0},
                              "calibration": "matched_200 unique time-stratified G0 pairs; selection NOT_RUN",
                              "validation": "ALL synchronized both-detected science V0 pairs; no 200-pair subsampling",
                              "validation_reference": "truth used only after reconstruction; no drone RTK in validation",
                              "frozen_comparison_difference": "old matched_200 scope also subsampled V0 to 200",
                              "historical_final_paper_match": "NOT_ESTABLISHED; final six-level producer unavailable",
                              "solver_and_sensor_generation": "NOT_RUN; plan does not authorize execution"},
        "raw_runs": inventory, "case_count": 18000, "cases": _cases(),
    }
    encoded = json.dumps(plan, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with output.open("x", encoding="utf-8") as stream:
        stream.write(encoded)
    return plan


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        plan = prepare_plan(args.campaign_root, args.output)
    except (OSError, ValueError, KeyError, TypeError, IndexError, zipfile.BadZipFile) as exc:
        parser.exit(2, f"plan preparation failed: {exc}\n")
    print(json.dumps({"mode": plan["mode"], "execution_status": plan["execution_status"],
                      "case_count": plan["case_count"], "output": str(args.output)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
