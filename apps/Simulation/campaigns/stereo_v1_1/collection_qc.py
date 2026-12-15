"""Structural QC for an explicitly declared raw-only collection.

Inputs are finalized capture artifacts and deserialized bag indexes. No detector,
tracking metric, calibration result, or live transport is used. Readiness covers
the recorded science interval (a failed flight may have a usable prefix), while
the controller outcome is retained independently. All artifact paths are relative
to the attempt. Simulation ns/epoch, PX4 published message us and ROS bag receive
ns stay distinct; a mapping between source clocks is not assumed.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import struct
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path

from campaigns.stereo_v1_1.collection_contract import validate_collection_contract
from campaigns.stereo_v1_1.raw_px4 import PX4_TIMESTAMP_DOMAIN, topic_specs

CLOCK = "/clock"
GT = "/simulation/ground_truth/vehicle_reference_link"
PX4_STREAM_TOPICS = {stream: tuple(spec["topic"] for spec in topic_specs() if spec["stream"] == stream)
                    for stream in ("px4_target", "px4_camera_left", "px4_camera_right")}
PX4_TOPICS = tuple(topic for topics in PX4_STREAM_TOPICS.values() for topic in topics)
STATE_TOPICS = (CLOCK, GT, "/simulation/camera_pose_diagnostics/left",
                "/simulation/camera_pose_diagnostics/right")
REQUIRED_FILES = (
    "run_manifest.json", "effective_config.json", "workbook_parameters.json",
    "flight_reference.json", "controller_result.json", "events.jsonl",
    "raw_capture_summary.json", "state_capture_summary.json",
    "image_index_summary.json", "image_index.jsonl", "pair_index.jsonl",
    "raw_state_index.jsonl", "px4_parameters_pre.json", "px4_parameters_post.json",
    "collection_contract.json", "collector_code_snapshot.json", "descent_limit_readback.json",
    "px4_message_definitions/manifest.json",
)
RUNTIME_REQUIRED_FILES = ("runtime_request.json", "runtime_evidence.json", "runtime_admission.json")


def required_files(contract):
    """Versioned input inventory; the frozen contract selects the stricter gate."""
    return REQUIRED_FILES + (RUNTIME_REQUIRED_FILES if contract.get("schema_version") == "1.1" else ())


SHA256 = re.compile(r"[0-9a-f]{64}\Z")


def _sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _relative_file(root, name):
    if not isinstance(name, str) or not name or Path(name).is_absolute():
        raise ValueError("artifact path must be relative")
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("artifact is absent or outside attempt")
    return path


def _json(root, name, errors, *, rows=False):
    def reject_constant(value):
        raise ValueError(f"non-finite JSON constant: {value}")

    try:
        path = _relative_file(root, name)
        with path.open(encoding="utf-8") as handle:
            if rows:
                result = []
                for line in handle:
                    if not line.endswith("\n"):
                        raise ValueError("unterminated JSONL row")
                    item = json.loads(line, parse_constant=reject_constant)
                    if not isinstance(item, dict):
                        raise TypeError("JSONL row must be an object")
                    result.append(item)
                return result
            result = json.load(handle, parse_constant=reject_constant)
        if not isinstance(result, dict):
            raise TypeError("JSON document must be an object")
        return result
    except (OSError, ValueError, TypeError):
        errors.append(f"missing_or_invalid:{name}")
        return [] if rows else {}


def _integer(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _finite_vector(value, length):
    return (isinstance(value, list) and len(value) == length
            and all(isinstance(v, (int, float)) and not isinstance(v, bool)
                    and math.isfinite(v) for v in value))


def _artifacts(root, capture, errors, required=REQUIRED_FILES):
    """Verify both the inventory and every original, using one hash per file."""
    hashes, inventory, listed = {}, [], {}
    try:
        for line in (root / "checksums.sha256").read_text().splitlines():
            expected, name = line.split("  ", 1)
            if not SHA256.fullmatch(expected) or name in listed:
                raise ValueError("invalid or duplicate checksum")
            path = _relative_file(root, name)
            hashes[name] = _sha256(path)
            listed[name] = expected
            if hashes[name] != expected:
                errors.append(f"checksum_mismatch:{name}")
    except (OSError, ValueError, TypeError):
        errors.append("missing_or_invalid_checksums")
    raw_root = root / "raw_images_or_lossless_bag"
    raw_names = {str(p.relative_to(root)) for p in raw_root.rglob("*") if p.is_file()}
    described = set()
    for stream in ("left", "right", "state", *PX4_STREAM_TOPICS):
        entry = capture.get("streams", {}).get(stream, {})
        files = entry.get("files", [])
        if not files:
            errors.append(f"missing_original_artifacts:{stream}")
        for artifact in files:
            name = artifact.get("path_from_attempt_root")
            try:
                path = _relative_file(root, name)
                if not path.is_relative_to((raw_root / stream).resolve()) or name in described:
                    raise ValueError("wrong stream or duplicate artifact")
                described.add(name)
                if name not in hashes:
                    hashes[name] = _sha256(path)
                digest = hashes[name]
                size = path.stat().st_size
                if digest != artifact.get("sha256") or size != artifact.get("size_bytes"):
                    errors.append(f"original_artifact_mismatch:{name}")
                inventory.append({"path": name, "sha256": digest, "size_bytes": size, "stream": stream})
            except (OSError, ValueError, TypeError):
                errors.append(f"invalid_original_artifact:{stream}")
    if described != raw_names:
        errors.append("original_artifact_inventory_mismatch")
    for name in (*required, *sorted(raw_names)):
        if name not in listed:
            errors.append(f"artifact_not_checksummed:{name}")
    return sorted(inventory, key=lambda row: row["path"]), hashes


def _window(events, controller, errors):
    starts = [row for row in events if row.get("event") == "science_start"]
    ends = [row for row in events if row.get("event") == "science_end"]
    if len(starts) != 1 or len(ends) > 1:
        errors.append("science_window_unavailable")
        return None
    start = starts[0]
    completed = controller.get("controller_status") == "science_completed"
    if not ends and not completed:
        ends = [row for row in events if row.get("event") in
                ("emergency_landing_requested", "emergency_landing_request_failed")
                and row.get("simulation_epoch") == start.get("simulation_epoch")]
    end = ends[-1] if ends else {}
    epoch, first, last = (start.get("simulation_epoch"), start.get("simulation_timestamp_ns"),
                          end.get("simulation_timestamp_ns"))
    if (not all(_integer(v) for v in (epoch, first, last))
            or end.get("simulation_epoch") != epoch or last <= first):
        errors.append("science_window_unavailable")
        return None
    return {"simulation_epoch": epoch, "start_simulation_ns": first, "end_simulation_ns": last,
            "scope": "completed_science" if completed else "recorded_science_prefix"}


def _indexes(frames, pairs, state, summary, capture, parameters, definitions, run_id, attempt_id, errors):
    camera = parameters["CameraModel"]
    tolerance = round(parameters["Capture"]["pair_tolerance_s"] * 1e9)
    by_id, originals, state_originals = {}, set(), set()
    raw_files = {artifact.get("path_from_attempt_root")
                 for entry in capture.get("streams", {}).values() for artifact in entry.get("files", [])}
    for row in frames:
        side, frame_id = row.get("camera_id"), row.get("frame_id")
        reference = row.get("original_image_reference", "")
        original, separator, message_id = reference.partition("#message_id=")
        if (side not in ("left", "right") or not isinstance(frame_id, str) or frame_id in by_id
                or row.get("run_id") != run_id or row.get("attempt_id") != attempt_id
                or not _integer(row.get("simulation_epoch")) or not _integer(row.get("image_timestamp_ns"))
                or row.get("image_width_px") != camera["image_width_px"]
                or row.get("image_height_px") != camera["image_height_px"]
                or not SHA256.fullmatch(str(row.get("image_pixels_sha256", "")))
                or original not in raw_files or not separator or not message_id.isdigit()
                or not original.startswith(f"raw_images_or_lossless_bag/{side}/")
                or reference in originals):
            errors.append("invalid_image_index_row")
            continue
        by_id[frame_id] = row
        originals.add(reference)
    counts = Counter(row.get("camera_id") for row in frames)
    for side in ("left", "right"):
        expected = capture.get("streams", {}).get(side, {}).get("topic_counts", {}).get(f"/{side}_camera/image")
        if not counts[side] or counts[side] != expected or summary.get(side, {}).get("frame_count") != counts[side]:
            errors.append(f"image_index_count_mismatch:{side}")
    used, pair_ids = set(), set()
    for pair in pairs:
        left, right = (by_id.get(pair.get(f"{side}_frame_id")) for side in ("left", "right"))
        if left is None or right is None:
            errors.append("invalid_pair_index_row")
            continue
        delta = right["image_timestamp_ns"] - left["image_timestamp_ns"]
        if (left["camera_id"] != "left" or right["camera_id"] != "right"
                or left["simulation_epoch"] != right["simulation_epoch"]
                or pair.get("simulation_epoch") != left["simulation_epoch"]
                or pair.get("left_image_timestamp_ns") != left["image_timestamp_ns"]
                or pair.get("right_image_timestamp_ns") != right["image_timestamp_ns"]
                or pair.get("pair_midpoint_timestamp_ns") != left["image_timestamp_ns"]+delta//2
                or pair.get("pair_delta_ns") != delta or abs(delta) > tolerance
                or pair.get("pair_id") in pair_ids
                or any(row["frame_id"] in used or row.get("pair_id") != pair.get("pair_id") for row in (left, right))
                or pair.get("run_id") != run_id or pair.get("attempt_id") != attempt_id):
            errors.append("invalid_pair_index_row")
        used.update((left["frame_id"], right["frame_id"]))
        pair_ids.add(pair.get("pair_id"))
    if not pairs or summary.get("pair_count") != len(pairs) or summary.get("pair_tolerance_ns") != tolerance:
        errors.append("pair_index_count_or_tolerance_mismatch")
    previous_stamps = {}
    for row in state:
        reference = row.get("original_reference", "")
        original, separator, message_id = reference.partition("#message_id=")
        if (row.get("topic") not in (*STATE_TOPICS, *PX4_TOPICS) or original not in raw_files
                or not separator or not message_id.isdigit() or reference in state_originals
                or (not _integer(row.get("simulation_epoch"))
                    and not (row.get("topic") in PX4_TOPICS and row.get("simulation_epoch") is None))):
            errors.append("invalid_raw_state_index_row")
        state_originals.add(reference)
        if row.get("topic") in STATE_TOPICS and not original.startswith("raw_images_or_lossless_bag/state/"):
            errors.append("invalid_raw_state_index_row")
        if row.get("topic") in (CLOCK, GT):
            stamp, identity = row.get("simulation_timestamp_ns"), (row.get("topic"), row.get("simulation_epoch"))
            if not _integer(stamp) or (identity in previous_stamps and stamp < previous_stamps[identity]):
                errors.append("raw_state_source_time_decreased_or_invalid")
            elif _integer(stamp):
                previous_stamps[identity] = stamp
        if row.get("topic") in PX4_TOPICS:
            stream = next(name for name, topics in PX4_STREAM_TOPICS.items() if row["topic"] in topics)
            spec = next(spec for spec in topic_specs() if spec["topic"] == row["topic"])
            definition = definitions.get(spec["message_class"], {})
            if (row.get("stream") != "px4" or row.get("device_id") != stream.removeprefix("px4_")
                    or not original.startswith(f"raw_images_or_lossless_bag/{stream}/")
                    or not _integer(row.get("source_timestamp_us"))
                    or row.get("simulation_timestamp_ns") is not None
                    or row.get("simulation_epoch_role") != "clock_reception_context_only"
                    or row.get("source_timestamp_domain") != PX4_TIMESTAMP_DOMAIN
                    or row.get("ros_message_type") != spec["ros_message_type"]
                    or not isinstance(row.get("message_fields"), dict)
                    or row["message_fields"].get("timestamp") != row.get("source_timestamp_us")
                    or row["message_fields"].get("timestamp_sample") != row.get("source_timestamp_sample_us")
                    or row.get("timestamp_sample_in_schema") != ("timestamp_sample" in row["message_fields"])):
                errors.append("raw_px4_source_time_contract_invalid")
            if (set(row.get("message_fields", {})) != set(definition.get("fields", {}))
                    or not definition.get("schema_sha256")
                    or row.get("message_definition_sha256") != definition.get("schema_sha256")):
                errors.append("raw_px4_message_definition_mismatch")
        if row.get("topic") == GT:
            position, quaternion = row.get("position_world_enu_m"), row.get("orientation_world_from_reference_xyzw")
            if (not _integer(row.get("simulation_timestamp_ns")) or not _finite_vector(position, 3)
                    or not _finite_vector(quaternion, 4) or abs(sum(v*v for v in quaternion)-1) > .002):
                errors.append("raw_gt_enu_xyzw_contract_invalid")
    state_counts = Counter(row.get("topic") for row in state)
    for stream, topics in {"state": STATE_TOPICS, **PX4_STREAM_TOPICS}.items():
        for topic in topics:
            expected = capture.get("streams", {}).get(stream, {}).get("topic_counts", {}).get(topic)
            if not state_counts[topic] or state_counts[topic] != expected:
                errors.append(f"raw_state_index_count_mismatch:{topic}")
    return {"left_frames": counts["left"], "right_frames": counts["right"], "pair_count": len(pairs),
            "state_topic_counts": dict(state_counts)}


def _coverage(frames, state, window, parameters, errors):
    if window is None:
        return {}
    epoch, start, end = (window[k] for k in ("simulation_epoch", "start_simulation_ns", "end_simulation_ns"))
    duration = (end-start)/1e9
    rate = parameters["CameraModel"]["camera_rate_hz"]
    gap_ns = round(parameters["Capture"]["max_gt_bracketing_gap_s"]*1e9)
    gt_rate = parameters["Capture"]["min_gt_rate_hz"]
    stamps = defaultdict(set)
    for row in state:
        value = row.get("simulation_timestamp_ns")
        if row.get("simulation_epoch") == epoch and _integer(value):
            stamps[row.get("topic")].add(value)
    gt = sorted(stamps[GT])
    details = {"window": window, "cameras": {}, "state": {}}
    for side in ("left", "right"):
        images = sorted({row["image_timestamp_ns"] for row in frames
                         if row.get("camera_id") == side and row.get("simulation_epoch") == epoch
                         and _integer(row.get("image_timestamp_ns")) and start <= row["image_timestamp_ns"] <= end})
        gaps = [b-a for a, b in zip([start, *images], [*images, end])]
        if not images or max(gaps) > 1.5e9/rate or len(images)+1+1e-9 < rate*duration:
            errors.append(f"science_image_coverage_incomplete:{side}")
        invalid = 0
        for stamp in images:
            i = bisect_left(gt, stamp)
            if i < len(gt) and gt[i] == stamp:
                continue
            if i == 0 or i == len(gt) or gt[i]-gt[i-1] > gap_ns:
                invalid += 1
        if invalid:
            errors.append(f"science_images_lack_raw_gt_brackets:{side}")
        details["cameras"][side] = {"frame_count": len(images), "max_gap_ns": max(gaps),
                                    "images_without_gt_brackets": invalid}
    for topic in (CLOCK, GT):
        inside = sorted(t for t in stamps[topic] if start <= t <= end)
        gaps = [b-a for a, b in zip([start, *inside], [*inside, end])]
        if not inside or (topic in (CLOCK, GT) and max(gaps) > gap_ns):
            errors.append(f"science_state_coverage_incomplete:{topic}")
        if topic == GT and len(inside)+1+1e-9 < gt_rate*duration:
            errors.append("science_raw_gt_rate_below_requested")
        details["state"][topic] = {"sample_count": len(inside), "max_gap_ns": max(gaps),
                                   "first_simulation_ns": inside[0] if inside else None,
                                   "last_simulation_ns": inside[-1] if inside else None}
    details["px4_clock_reception_context"] = {}
    for topic in PX4_TOPICS:
        received = [row for row in state if row.get("topic") == topic and row.get("simulation_epoch") == epoch
                    and _integer(row.get("latest_clock_timestamp_ns"))
                    and start <= row["latest_clock_timestamp_ns"] <= end]
        if not received:
            errors.append(f"science_px4_reception_context_missing:{topic}")
        source_stamps = [row["source_timestamp_us"] for row in received if _integer(row.get("source_timestamp_us"))]
        details["px4_clock_reception_context"][topic] = {
            "sample_count": len(received), "source_timestamp_us_range":
                [min(source_stamps), max(source_stamps)] if source_stamps else None,
            "first_clock_context_ns": min((row["latest_clock_timestamp_ns"] for row in received), default=None),
            "last_clock_context_ns": max((row["latest_clock_timestamp_ns"] for row in received), default=None),
            "measurement_time_alignment_verified": False,
        }
    return details


def validate_collection(attempt_dir: Path, run_id: str, attempt_id: str, planned_source: dict) -> dict:
    root = Path(attempt_dir).resolve()
    contract = planned_source.get("collection_contract", {})
    if contract.get("pipeline_mode") != "raw_only":
        raise ValueError("raw collection QC requires an explicit raw_only collection contract")
    contract = validate_collection_contract(contract)
    errors, protocol, warnings, evidence = [], [], [], {}
    required = required_files(contract)
    documents = {name: _json(root, name, errors) for name in required if name.endswith(".json")}
    rows = {name: _json(root, name, errors, rows=True) for name in required if name.endswith(".jsonl")}
    capture = documents["raw_capture_summary.json"]
    summary = documents["image_index_summary.json"]
    controller = documents["controller_result.json"]
    parameters = planned_source.get("parameters", {})
    streams = capture.get("streams", {})
    if (not isinstance(streams, dict) or any(not isinstance(entry, dict)
            or not isinstance(entry.get("topic_counts", {}), dict)
            or not isinstance(entry.get("files", []), list)
            or any(not isinstance(item, dict) for item in entry.get("files", [])) for entry in streams.values())):
        errors.append("invalid_raw_capture_structure")
        capture = {"streams": {}}
    if documents["collection_contract.json"] != contract:
        protocol.append("collection_contract_file_mismatch")
    for name, status in (("raw_capture_summary.json", "CAPTURE_COMPLETE"),
                         ("state_capture_summary.json", "STATE_CAPTURE_COMPLETE"),
                         ("image_index_summary.json", "INDEX_ONLY")):
        if documents[name].get("status") != status:
            errors.append(f"artifact_not_finalized:{name}")
    for name in ("run_manifest.json", "controller_result.json", "image_index_summary.json"):
        if documents[name].get("run_id") != run_id or documents[name].get("attempt_id") != attempt_id:
            protocol.append(f"identity_mismatch:{name}")
    for name in ("run_manifest.json", "effective_config.json"):
        if documents[name].get("collection_contract") != contract:
            protocol.append(f"collection_contract_mismatch:{name}")
        if documents[name].get("workbook_sha256") != planned_source.get("workbook_sha256"):
            protocol.append(f"workbook_hash_mismatch:{name}")
    if documents["workbook_parameters.json"] != parameters:
        protocol.append("workbook_parameters_mismatch")
    inventory, hashes = _artifacts(root, capture, errors, required)
    evidence["original_artifacts"] = inventory
    evidence["artifact_sha256"] = {name: hashes[name] for name in required if name in hashes}
    code_files = documents["collector_code_snapshot.json"].get("files", {})
    actual_code = {str(p.relative_to(root)) for p in (root / "collector_code").rglob("*") if p.is_file()}
    if not isinstance(code_files, dict) or not code_files or set(code_files) != actual_code:
        errors.append("collector_code_inventory_mismatch")
    elif any(not name.startswith("collector_code/") or hashes.get(name) != digest
             for name, digest in code_files.items()):
        errors.append("collector_code_hash_mismatch")
    evidence["collector_code"] = code_files
    definitions = _message_definitions(root, documents["px4_message_definitions/manifest.json"], hashes, errors)
    definition_receipt = documents["state_capture_summary.json"].get("message_definitions")
    if (not isinstance(definition_receipt, dict)
            or definition_receipt.get("path") != "px4_message_definitions/manifest.json"
            or definition_receipt.get("sha256") != hashes.get("px4_message_definitions/manifest.json")):
        errors.append("px4_message_definition_capture_receipt_mismatch")
    evidence["px4_message_definition_schema_sha256"] = {
        name: entry.get("schema_sha256") for name, entry in definitions.items()}
    window = _window(rows["events.jsonl"], controller, errors)
    evidence["science_window"] = window
    try:
        camera = parameters["CameraModel"]
        for side in ("left", "right"):
            info = summary.get("camera_info", {}).get(side, {})
            expected_k = [camera["fx_px"], 0, camera["cx_px"], 0, camera["fy_px"], camera["cy_px"], 0, 0, 1]
            variants = info.get("variants", [])
            if not info.get("message_count", 0) or not variants:
                errors.append(f"camera_info_missing:{side}")
            if info.get("message_count") != capture.get("streams", {}).get(side, {}).get(
                    "topic_counts", {}).get(f"/{side}_camera/camera_info"):
                errors.append(f"camera_info_count_mismatch:{side}")
            for value in variants:
                if (value.get("width") != camera["image_width_px"] or value.get("height") != camera["image_height_px"]
                        or not _finite_vector(value.get("k"), 9)
                        or any(not math.isclose(a, b, rel_tol=1e-7, abs_tol=1e-6) for a, b in zip(value["k"], expected_k))):
                    protocol.append(f"camera_info_differs_from_workbook:{side}")
        evidence["index_counts"] = _indexes(rows["image_index.jsonl"], rows["pair_index.jsonl"],
            rows["raw_state_index.jsonl"], summary, capture, parameters, definitions, run_id, attempt_id, errors)
        evidence["time_coverage"] = _coverage(rows["image_index.jsonl"], rows["raw_state_index.jsonl"],
                                               window, parameters, errors)
    except (KeyError, TypeError, ValueError, AttributeError, ZeroDivisionError):
        errors.append("invalid_index_or_collection_requirements")
    if contract["schema_version"] == "1.1":
        _runtime_collection(root, documents, rows, hashes, planned_source, run_id, attempt_id,
                            contract, window, errors, protocol, evidence)
    _parameter_snapshots(documents, protocol, warnings, evidence)
    pre_instances = documents["px4_parameters_pre.json"].get("instances", {})
    target = pre_instances.get("target", {}) if isinstance(pre_instances, dict) else {}
    target = target if isinstance(target, dict) else {}
    limit = documents["descent_limit_readback.json"]
    observed = limit.get("readback", {})
    observed = observed if isinstance(observed, dict) else {}
    if (limit.get("required_limit_mps") != 2.0 or limit.get("required_limit_confirmed") is not True
            or observed.get("status") != "READ" or observed.get("value_mps") != 2.0
            or observed.get("parameter_name") != "MPC_Z_VEL_MAX_DN"
            or observed.get("response_mav_param_type") != 9
            or (observed.get("response_source_system"), observed.get("response_source_component")) !=
               (target.get("target_system"), target.get("target_component"))):
        protocol.append("before_arm_descent_limit_unverified")
    flight_status = controller.get("controller_status", "UNKNOWN")
    evidence["flight_outcome"] = {name: controller.get(name) for name in
                                 ("controller_status", "failure_type", "failure_reason", "physical_landing_verified")}
    if flight_status != "science_completed":
        warnings.append("flight_not_completed")
    development = bool(documents["effective_config.json"].get("development")) or run_id.startswith("DEVELOPMENT-")
    ready = not errors and not protocol
    return {"schema_version": "stereo_raw_collection_qc_v1", "run_id": run_id, "attempt_id": attempt_id,
            "status": "RAW_DATA_READY" if ready else "RAW_DATA_INCOMPLETE", "flight_status": flight_status,
            "pipeline_mode": "raw_only", "collection_contract": contract,
            "counted_in_39": False, "counted_in_campaign": ready and not development,
            "development": development, "infrastructure_errors": sorted(set(errors)),
            "protocol_errors": sorted(set(protocol)), "warnings": sorted(set(warnings)), "evidence": evidence}



def _runtime_collection(root, documents, rows, hashes, source, run_id, attempt_id,
                        contract, window, errors, protocol, evidence):
    """Check per-execution custody, not scientific accuracy. Native clocks stay native."""
    from campaigns.stereo_v1_1.runtime_evidence import (
        validate_runtime_evidence, validate_camera_payload, camera_identity_evidence, SCHEMAS,
    )
    manifest, effective = documents["run_manifest.json"], documents["effective_config.json"]
    identity = {
        "campaign_id": source.get("campaign_id"), "revision": str(source.get("revision", "")),
        "run_id": run_id, "attempt_id": attempt_id, "execution_id": manifest.get("execution_id"),
        "workbook_sha256": source.get("workbook_sha256"),
        "collection_contract_sha256": hashes.get("collection_contract.json"),
    }
    if any(not isinstance(value, str) or not value for value in identity.values()):
        protocol.append("runtime_frozen_identity_missing")
    if any(manifest.get(key) != value or effective.get(key) != value for key, value in identity.items()):
        protocol.append("runtime_run_identity_mismatch")
    try:
        runtime = validate_runtime_evidence(root, expected_identity=identity)
        world_sha = runtime["world_sha256"]
        admission = documents["runtime_admission.json"]
        if (admission.get("schema_version") != SCHEMAS["admission"]
                or admission.get("status") != "CONFIRMED" or admission.get("identity") != identity
                or admission.get("request_sha256") != hashes.get("runtime_request.json")
                or admission.get("evidence_sha256") != hashes.get("runtime_evidence.json")
                or not _integer(admission.get("simulation_epoch"))
                or (window and admission.get("simulation_epoch") != window["simulation_epoch"])):
            protocol.append("runtime_admission_mismatch")
        assets = {item["path"]: item["sha256"] for item in runtime["assets"]}
        actual = {str(path.relative_to(root)) for path in (root / "runtime_assets").rglob("*") if path.is_file()}
        if set(assets) != actual:
            errors.append("runtime_asset_inventory_mismatch")
        for name, digest in assets.items():
            if hashes.get(name) != digest:
                errors.append(f"runtime_asset_not_checksummed:{name}")
        admission_rows = admission.get("camera_rows", {})
        if not isinstance(admission_rows, dict) or set(admission_rows) != {"left", "right"}:
            raise ValueError("camera admission rows unavailable")
        admitted_ids = [admission.get("camera_payloads", {}).get(side, {}).get(key)
                        for side in ("left", "right")
                        for key in ("observed_base_link_entity_id", "observed_optical_entity_id")]
        available_ids = [value for value in admitted_ids if isinstance(value, int) and not isinstance(value, bool) and value >= 0]
        if len(set(available_ids)) != len(available_ids):
            raise ValueError("camera entities overlap between sides")
        camera_identity = {side: camera_identity_evidence(admission.get("camera_payloads", {}).get(side, {})) for side in ("left", "right")}
        if admission.get("camera_entity_identity") != camera_identity:
            raise ValueError("camera identity availability receipt mismatch")
        for side in ("left", "right"):
            validate_camera_payload(admission.get("camera_payloads", {}).get(side, {}), side, world_sha)
            admitted = admission["camera_payloads"][side]
            admitted_row = admission_rows[side]
            if (admitted_row.get("camera_id") != side or admitted_row.get("payload") != admitted
                    or admitted_row.get("simulation_epoch") != admission.get("simulation_epoch")
                    or admitted_row.get("position_frame") != "gazebo_world_enu"
                    or admitted_row.get("orientation_parent_frame") != "gazebo_world_enu"
                    or admitted_row.get("orientation_child_frame") != "gazebo_camera_link_flu"
                    or admitted_row.get("quaternion_order") != "xyzw"):
                raise ValueError("camera admission frame/order/epoch mismatch")
            candidates = [row for row in rows["raw_state_index.jsonl"]
                          if row.get("topic") == f"/simulation/camera_pose_diagnostics/{side}"]
            seen_in_epoch = False
            for row in candidates:
                payload = row.get("camera_payload", {})
                validate_camera_payload(payload, side, world_sha)
                if (row.get("orientation_parent_frame") != "gazebo_world_enu"
                        or row.get("orientation_child_frame") != "gazebo_camera_link_flu"
                        or row.get("quaternion_order") != "xyzw"
                        or row.get("source_timestamp_ns") != payload.get("gazebo_stamp_ns")):
                    raise ValueError("camera raw frame/time contract mismatch")
                # A static pose can precede science; it need not be sampled at image rate.
                if window and row.get("simulation_epoch") == window["simulation_epoch"]:
                    if payload["gazebo_stamp_ns"] <= window["end_simulation_ns"]:
                        seen_in_epoch = True
                    for key in ("observed_base_link_entity_id", "observed_optical_entity_id"):
                        if payload[key] != admitted[key]:
                            raise ValueError("camera entity changed after admission")
            if not seen_in_epoch:
                errors.append(f"camera_pose_missing_for_science_epoch:{side}")
        evidence["runtime"] = {"identity": identity, "world_sha256": world_sha,
            "artifact_sha256": {name: hashes.get(name) for name in RUNTIME_REQUIRED_FILES},
            "assets": runtime["assets"], "admission_status": admission.get("status"),
            "seed_verification": runtime.get("seed_verification", {}), "camera_entity_identity": camera_identity}
        content = []
        first = {}
        for row in rows["image_index.jsonl"]:
            side = row.get("camera_id")
            stamp = row.get("image_timestamp_ns")
            if side not in first and _integer(stamp): first[side] = stamp
            if _integer(stamp):
                content.append((side, stamp-first.get(side, stamp), row.get("image_pixels_sha256")))
        gt_content, gt_first = [], {}
        for row in rows["raw_state_index.jsonl"]:
            if row.get("topic") == GT and _integer(row.get("simulation_timestamp_ns")):
                epoch = row.get("simulation_epoch")
                gt_first.setdefault(epoch, row["simulation_timestamp_ns"])
                gt_content.append((epoch, row["simulation_timestamp_ns"]-gt_first[epoch],
                    row.get("position_world_enu_m"), row.get("orientation_world_from_reference_xyzw")))
        evidence["raw_content_fingerprint"] = hashlib.sha256(
            json.dumps({"images": sorted(content), "ground_truth": gt_content},
                       sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        evidence["raw_content_fingerprint_scope"] = "image pixels/exposure offsets and GT poses/time offsets; not proof of independence"
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        errors.append("runtime_or_camera_evidence_invalid")

def _message_definitions(root, manifest, hashes, errors):
    definitions = manifest.get("messages", {})
    expected = {spec["message_class"] for spec in topic_specs()}
    if not isinstance(definitions, dict) or set(definitions) != expected:
        errors.append("px4_message_definition_inventory_invalid")
        return {}
    for name, entry in definitions.items():
        try:
            fields = entry["fields"]
            if not isinstance(fields, dict) or not fields or entry["ros_message_type"] != f"px4_msgs/msg/{name}":
                raise ValueError("invalid fields")
            files = {entry["schema_file"]: entry["schema_sha256"], **entry["definition_files_sha256"]}
            if not entry["definition_files_sha256"]:
                raise ValueError("missing original definition")
            if entry.get("generated_python_file"):
                files[entry["generated_python_file"]] = entry["generated_python_sha256"]
            for filename, digest in files.items():
                if Path(filename).name != filename or hashes.get(f"px4_message_definitions/{filename}") != digest:
                    raise ValueError("definition hash mismatch")
            schema = _json(root, f"px4_message_definitions/{entry['schema_file']}", errors)
            if schema.get("fields") != fields or schema.get("ros_message_type") != entry["ros_message_type"]:
                raise ValueError("schema and manifest differ")
        except (KeyError, TypeError, ValueError, AttributeError):
            errors.append(f"px4_message_definition_invalid:{name}")
    return {name: entry for name, entry in definitions.items() if isinstance(entry, dict)}


def _parameter_snapshots(documents, errors, warnings, evidence):
    """Validate the snapshot producer contract before admitting raw data."""
    # The snapshot schema is kept explicit here; this function never queries PX4.
    snapshots = evidence["parameter_snapshots"] = {}
    role_values = {}
    for phase in ("pre", "post"):
        value = documents[f"px4_parameters_{phase}.json"]
        instances = value.get("instances", {})
        instances = instances if isinstance(instances, dict) else {}
        if (value.get("status") != "COMPLETE" or value.get("phase") != phase
                or value.get("scope") != "all_three" or value.get("parameter_write_performed") is not False
                or set(instances) != {"target", "left", "right"}):
            errors.append(f"parameter_snapshot_incomplete:{phase}")
        snapshots[phase] = {"status": value.get("status"), "instances": {}}
        identities = set()
        for role in ("target", "left", "right"):
            instance = instances.get(role, {})
            instance = instance if isinstance(instance, dict) else {}
            identity = (instance.get("instance"), instance.get("target_system"), instance.get("target_component"))
            listing, parameters = instance.get("native_listing", {}), instance.get("parameters", {})
            listing = listing if isinstance(listing, dict) else {}
            names = listing.get("names", [])
            if (instance.get("status") != "COMPLETE" or listing.get("status") != "COMPLETE"
                    or not names or not isinstance(names, list) or any(not isinstance(name, str) for name in names)
                    or len(set(names)) != len(names) or listing.get("name_count") != len(names)
                    or not isinstance(parameters, dict) or set(names) != set(parameters)
                    or not _integer(identity[0]) or not all(isinstance(v, int) and not isinstance(v, bool)
                        and 0 < v <= 255 for v in identity[1:]) or identity[1:] in identities):
                errors.append(f"parameter_snapshot_inventory_invalid:{phase}:{role}")
                continue
            identities.add(identity[1:])
            raw_values = {}
            for name, parameter in parameters.items():
                try:
                    if not isinstance(parameter, dict):
                        raise TypeError("parameter must be an object")
                    kind, raw = parameter["mav_param_type"], bytes.fromhex(parameter["raw_value_hex"])
                    if kind not in (6, 9) or len(raw) != 4 or parameter.get("status") != "READ":
                        raise ValueError("parameter type or raw length")
                    decoded = struct.unpack("<i" if kind == 6 else "<f", raw)[0]
                    if not math.isfinite(decoded):
                        label = "NaN" if math.isnan(decoded) else "+Infinity" if decoded > 0 else "-Infinity"
                        if parameter.get("value") is not None or parameter.get("nonfinite_value") != label:
                            raise ValueError("nonfinite parameter raw value mismatch")
                        warnings.append(f"nonfinite_parameter_recorded:{phase}:{role}:{name}")
                    elif isinstance(parameter.get("value"), bool) or decoded != parameter["value"]:
                        raise ValueError("parameter raw value mismatch")
                    raw_values[name] = (kind, raw.hex())
                except (KeyError, TypeError, ValueError, struct.error):
                    errors.append(f"parameter_snapshot_value_invalid:{phase}:{role}:{name}")
            descent = parameters.get("MPC_Z_VEL_MAX_DN", {})
            descent = descent if isinstance(descent, dict) else {}
            if role == "target" and (descent.get("value") != 2.0 or descent.get("mav_param_type") != 9):
                errors.append(f"target_descent_limit_mismatch:{phase}")
            snapshots[phase]["instances"][role] = {"identity": list(identity), "parameter_count": len(parameters)}
            role_values[phase, role] = (identity, raw_values)
    changes = {}
    for role in ("target", "left", "right"):
        before, after = role_values.get(("pre", role)), role_values.get(("post", role))
        if before is None or after is None:
            continue
        if before[0] != after[0]:
            errors.append(f"parameter_snapshot_identity_changed:{role}")
        names = sorted(before[1].keys() | after[1].keys())
        changed = [{"name": name, "pre_type_raw": before[1].get(name), "post_type_raw": after[1].get(name)}
                   for name in names if before[1].get(name) != after[1].get(name)]
        if changed:
            warnings.append(f"parameters_changed_during_collection:{role}")
        changes[role] = changed
    evidence["parameter_changes"] = changes


def write_dataset_manifest(attempt_dir: Path, qc: dict) -> Path:
    """Write a new inventory after QC; the caller appends its checksum afterwards."""
    path = Path(attempt_dir) / "dataset_manifest.json"
    manifest = {"schema_version": "stereo_raw_dataset_manifest_v1",
                "run_id": qc["run_id"], "attempt_id": qc["attempt_id"],
                "collection_status": qc["status"], "flight_status": qc["flight_status"],
                "collection_contract": qc["collection_contract"],
                "coordinate_contract": {"gt_position": "gazebo_world_enu [east,north,up] m",
                    "gt_orientation": "world_from_vehicle_reference_link quaternion [x,y,z,w]",
                    "px4_position_velocity": "local NED [north,east,down] m,m/s",
                    "px4_attitude": "device-local NED from device body FRD, quaternion [w,x,y,z]",
                    "camera_pixels": "optical image [u,v] pixels"},
                "time_contract": "simulation ns and epoch; PX4 published message us; bag receive UTC ns are distinct; source clock mapping not assumed",
                "analysis_status": "NOT_RUN", "evidence": qc["evidence"],
                "infrastructure_errors": qc["infrastructure_errors"], "protocol_errors": qc["protocol_errors"],
                "warnings": qc["warnings"]}
    if qc["collection_contract"].get("schema_version") == "1.1":
        manifest["coordinate_contract"].update(
            camera_position="optical center world ENU [east,north,up] m",
            camera_orientation="world ENU from Gazebo camera-link FLU quaternion [x,y,z,w]; explicit conversion to optical RDF required")
    with path.open("x", encoding="utf-8") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    return path
