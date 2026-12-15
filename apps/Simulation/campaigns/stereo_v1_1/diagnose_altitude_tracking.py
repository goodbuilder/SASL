"""Read-only altitude comparison of frozen campaign control and GT records.

Plan and interpolated Gazebo GT use control simulation timestamps. PX4 is the
cached observation actually used at that control tick; its uORB acquisition
clock is NOT assumed to equal simulation time. All heights are world ENU Up.
No controller parameter, original record, calibration or frozen result changes.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import statistics

from campaigns.stereo_v1_1.gt_alignment import GroundTruthSeries
from campaigns.stereo_v1_1.trajectory_contract import PreparedReference


INPUT_FILES = ("run_manifest.json", "effective_config.json", "coordinate_frame_check.json",
               "workbook_parameters.json", "flight_reference.json", "events.jsonl",
               "flight_state.jsonl", "ground_truth.jsonl", "px4_local_position.jsonl")
REFERENCE = "project_defined_vehicle_reference_at_base_link_origin"
TIME_POLICY = "PX4 cached observation at control tick; acquisition-time offset unverified"


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def rows(path):
    with Path(path).open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024*1024), b""):
            digest.update(block)
    return digest.hexdigest()


def owned(root, relative):
    path = (root/relative).resolve()
    if Path(relative).is_absolute() or not path.is_relative_to(root.resolve()):
        raise ValueError("source path escapes campaign")
    return path


def verify_frozen_source(root):
    pointer = read(root/"analysis_latest.json")
    analysis = owned(root, pointer["analysis_summary"]).parent
    freeze_path = analysis/"analysis_freeze.json"
    if sha(freeze_path) != pointer["analysis_freeze_sha256"]:
        raise ValueError("analysis freeze hash mismatch")
    freeze = read(freeze_path)
    if (freeze.get("status") != "FROZEN_BEFORE_V0_POSITION_EVALUATION"
            or freeze.get("v0_position_error_read_before_freeze") is not False):
        raise ValueError("V0 tracking requires a completed pre-evaluation freeze")
    manifest = read(analysis/"analysis_run_manifest.json")
    if manifest["analysis_id"] != pointer["analysis_id"]:
        raise ValueError("analysis identity mismatch")
    for relative, expected in manifest["source_campaign_manifest_sha256"].items():
        if sha(owned(root, relative)) != expected:
            raise ValueError(f"frozen campaign metadata changed: {relative}")
    specification = read(root/"frozen_protocol/v1_2_specification.json")
    vehicle = specification["vehicle"]
    if (vehicle.get("reference_definition_inspected") != REFERENCE
            or vehicle.get("reference_offset_parent_m_inspected") != [0, 0, 0]):
        raise ValueError("this diagnostic requires explicitly declared base-link-origin data")
    return manifest, {"analysis_id": pointer["analysis_id"],
        "analysis_freeze_sha256": sha(freeze_path),
        "analysis_run_manifest_sha256": sha(analysis/"analysis_run_manifest.json"),
        "reference_definition": REFERENCE,
        "reference_evidence": "hash-bound frozen specification; legacy rows may omit reference metadata"}


def verify_attempt(root, slot, analysis_manifest):
    attempt = slot["attempts"][-1]
    path = owned(root, attempt["recording_path"])
    expected = analysis_manifest["source_attempt_checksums_sha256"][f"{slot['run_id']}/{attempt['attempt_id']}"]
    if sha(path/"checksums.sha256") != expected:
        raise ValueError("source attempt checksum manifest changed")
    expected_files = dict(line.split(None, 1)[::-1] for line in (path/"checksums.sha256").read_text().splitlines() if line.strip())
    provenance = {}
    for name in INPUT_FILES:
        digest = sha(path/name)
        if expected_files.get(name) != digest:
            raise ValueError(f"source input hash mismatch: {slot['run_id']}/{name}")
        provenance[name] = digest
    return path, provenance


def _metrics(values):
    valid = [v for v in values if v is not None]
    if not valid:
        return {"count": 0, "bias_m": None, "rmse_m": None, "max_abs_m": None}
    return {"count": len(valid), "bias_m": statistics.mean(valid),
            "rmse_m": math.sqrt(statistics.mean(v*v for v in valid)),
            "max_abs_m": max(abs(v) for v in valid)}


def compare_samples(states, gt_rows, px4_rows, reference, frame, events, motion):
    if frame.get("status") != "PASS":
        raise ValueError("recorded coordinate frame gate did not pass")
    starts = [row for row in events if row.get("event") == "science_start"]
    ends = [row for row in events if row.get("event") == "science_end"]
    if len(starts) != 1 or len(ends) != 1:
        raise ValueError("require one completed science interval")
    start_ns, end_ns = (int(items[0]["simulation_timestamp_ns"]) for items in (starts, ends))
    epoch = int(frame["simulation_epoch"])
    origin = frame["observed_origin_world_enu_m"]
    resets = (frame["origin_xy_reset_counter"], frame["origin_z_reset_counter"])
    for row in gt_rows:
        if row.get("position_frame") != "gazebo_world_enu" or row.get("position_axis_order") != "east,north,up":
            raise ValueError("GT coordinate contract differs from ENU")
        if row.get("reference_definition", REFERENCE) != REFERENCE or row.get("reference_offset_parent_m", [0, 0, 0]) != [0, 0, 0]:
            raise ValueError("midpoint/reference-shift data cannot be silently relabelled")
    series = GroundTruthSeries(gt_rows)
    prepared = PreparedReference(reference["samples"])
    raw_px4 = {}
    for row in px4_rows:
        if row.get("axis_contract") != "px4_local_ned:north,east,down":
            raise ValueError("PX4 coordinate contract differs from NED")
        key = (int(row["simulation_epoch"]), int(row["px4_timestamp_us"]))
        old = raw_px4.get(key)
        if old and old["position_local_ned_m"] != row["position_local_ned_m"]:
            raise ValueError("conflicting PX4 values at the same source timestamp")
        raw_px4[key] = row
    gt_lookup = {(int(r["simulation_epoch"]), int(r["source_timestamp_ns"])): r for r in gt_rows}
    output, previous_ns = [], None
    alignment_counts = Counter()
    for row in states:
        if row.get("phase") != "science":
            continue
        stamp = int(row["simulation_timestamp_ns"])
        if previous_ns is not None and stamp <= previous_ns:
            raise ValueError("science control timestamps must increase strictly")
        previous_ns = stamp
        if row["simulation_epoch"] != epoch or not start_ns <= stamp <= end_ns:
            raise ValueError("science row crosses epoch or interval")
        if (row["px4_xy_reset_counter"], row["px4_z_reset_counter"]) != resets:
            raise ValueError("PX4 origin reset during science interval")
        if row["origin_world_enu_m"] != origin:
            raise ValueError("recorded world origin changed during science")
        elapsed = (stamp-start_ns)/1e9
        planned = prepared.sample(elapsed)
        target = row["reference_position_world_enu_m"][2]
        if not math.isclose(target, planned["position_world_enu_m"][2], abs_tol=1e-8, rel_tol=0):
            raise ValueError("recorded reference differs from the frozen trajectory")
        aligned = series.align(epoch, stamp)
        alignment_counts[aligned.status] += 1
        usable = aligned.status in ("EXACT", "INTERPOLATED")
        actual = aligned.position_world_enu_m[2] if usable else None
        estimated = origin[2]-row["px4_local_position_ned_m"][2]
        setpoint_error = origin[2]-row["setpoint_position_local_ned_m"][2]-target
        source = raw_px4.get((epoch, int(row["px4_timestamp_us"])))
        if source and source["position_local_ned_m"] != row["px4_local_position_ned_m"]:
            raise ValueError("controller PX4 snapshot differs from matching raw uORB record")
        proxy = source.get("latest_clock_timestamp_ns") if source else None
        output.append({
            "simulation_timestamp_ns": stamp, "elapsed_s": elapsed,
            "planned_up_m": target,
            "gt_before_up_m": gt_lookup[(epoch, aligned.before_timestamp_ns)]["position_world_enu_m"][2] if usable else None,
            "gt_after_up_m": gt_lookup[(epoch, aligned.after_timestamp_ns)]["position_world_enu_m"][2] if usable else None,
            "gt_alpha": aligned.interpolation_alpha if usable else None,
            "gt_up_m": actual, "origin_up_m": origin[2],
            "px4_local_down_m": row["px4_local_position_ned_m"][2], "px4_up_m": estimated,
            "gt_minus_plan_m": actual-target if usable else None,
            "px4_minus_plan_m": estimated-target,
            "px4_minus_gt_m": estimated-actual if usable else None,
            "command_down_speed_mps": row["setpoint_velocity_local_ned_mps"][2],
            "px4_down_speed_mps": row["px4_local_velocity_ned_mps"][2],
            "segment": "cruise" if motion["ramp_up_s"] <= elapsed <= reference["science_duration_s"]-motion["ramp_down_s"] else "ramp",
            "gt_alignment": aligned.status, "px4_raw_match": source is not None,
            "px4_clock_proxy_age_ms": (stamp-int(proxy))/1e6 if proxy is not None else None,
            "cached_gt_age_ms": (stamp-int(row["gt_timestamp_ns"]))/1e6,
            "setpoint_roundtrip_error_m": setpoint_error,
        })
    if not output:
        raise ValueError("no science control rows")
    cruise = [row for row in output if row["segment"] == "cruise"]
    valid_cruise = [row for row in cruise if row["gt_up_m"] is not None]
    gt_down = None
    if len(valid_cruise) >= 2:
        a, b = valid_cruise[0], valid_cruise[-1]
        gt_down = (a["gt_up_m"]-b["gt_up_m"])/(b["elapsed_s"]-a["elapsed_s"])
    stats = {name: _metrics(row[name] for row in output) for name in
             ("gt_minus_plan_m", "px4_minus_plan_m", "px4_minus_gt_m")}
    stats.update(science_rows=len(output), gt_alignment_counts=dict(alignment_counts),
        px4_raw_match_count=sum(row["px4_raw_match"] for row in output),
        max_setpoint_roundtrip_error_m=max(abs(row["setpoint_roundtrip_error_m"]) for row in output),
        commanded_cruise_down_mps=statistics.mean(row["command_down_speed_mps"] for row in cruise) if cruise else None,
        px4_cruise_down_mean_mps=statistics.mean(row["px4_down_speed_mps"] for row in cruise) if cruise else None,
        px4_cruise_down_median_mps=statistics.median(row["px4_down_speed_mps"] for row in cruise) if cruise else None,
        gt_cruise_endpoint_down_mps=gt_down,
        cruise_first_index=output.index(valid_cruise[0]) if valid_cruise else None,
        cruise_last_index=output.index(valid_cruise[-1]) if valid_cruise else None)
    ages = [row["px4_clock_proxy_age_ms"] for row in output if row["px4_clock_proxy_age_ms"] is not None]
    stats["px4_clock_proxy_age_ms_range"] = [min(ages), max(ages)] if ages else None
    return output, stats


def diagnose(root, output_dir):
    root, output_dir = Path(root).resolve(), Path(output_dir).resolve()
    if output_dir.is_relative_to(root) or root.is_relative_to(output_dir):
        raise ValueError("diagnostic output must be separate from immutable campaign input")
    if output_dir.exists():
        raise FileExistsError("diagnostic output already exists")
    manifest, freeze = verify_frozen_source(root)  # Before V0 performance is opened.
    selected = [slot for slot in read(root/"run_status.json")["run_slots"]
                if slot["rig_group"] == "G0" and slot["path_id"] in ("P0", "V0")]
    selected.sort(key=lambda slot: (slot["path_id"], slot["repetition"]))
    if len(selected) != 10 or any(s["status"] not in ("VALID", "VALID_WITH_WARNINGS") for s in selected):
        raise ValueError("expected all five G0 P0 and V0 source-QC-valid repetitions")
    results = []
    for slot in selected:
        path, hashes = verify_attempt(root, slot, manifest)
        data, stats = compare_samples(rows(path/"flight_state.jsonl"), rows(path/"ground_truth.jsonl"),
            rows(path/"px4_local_position.jsonl"), read(path/"flight_reference.json"),
            read(path/"coordinate_frame_check.json"), rows(path/"events.jsonl"),
            read(path/"workbook_parameters.json")["Motion"])
        results.append({"run_id": slot["run_id"], "path_id": slot["path_id"],
            "repetition": slot["repetition"], "attempt_id": slot["attempts"][-1]["attempt_id"],
            "source_path_from_campaign": slot["attempts"][-1]["recording_path"],
            "source_hashes": hashes, "stats": stats, "rows": data})
    payload = {"schema_version": "stereo_altitude_tracking_diagnostic_v1", "freeze": freeze,
        "method": "saved reference and interpolated GT at each control tick; recorded fixed-origin PX4 NED to ENU",
        "px4_time_policy": TIME_POLICY,
        "limits": ["PX4 acquisition time is not mapped to Gazebo time; small PX4/GT residuals include timing uncertainty",
                   "World origin was fitted from stationary GT/PX4 samples; residuals are relative to that initial alignment",
                   "Actual runtime MPC_Z_VEL_MAX_DN parameter readback is not available in these inputs"],
        "source_code_sha256": sha(Path(__file__)), "runs": results}
    output_dir.mkdir(parents=True, exist_ok=False)
    (output_dir/"altitude_tracking.json").write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    payload = diagnose(args.campaign_root, args.output_dir)
    print(json.dumps({"runs": len(payload["runs"]), "rows": sum(r["stats"]["science_rows"] for r in payload["runs"]),
        "summary": [{"run_id": r["run_id"], **r["stats"]} for r in payload["runs"]]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
