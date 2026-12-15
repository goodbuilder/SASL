"""Raw collection readiness stays independent of inference and flight outcome."""
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

SIM_ROOT = Path(__file__).resolve().parents[1]
if str(SIM_ROOT) not in sys.path:
    sys.path.insert(0, str(SIM_ROOT))

from campaigns.stereo_v1_1 import collection_qc as qc
from campaigns.stereo_v1_1.qc_attempt import validate
from campaigns.stereo_v1_1.raw_px4 import raw_message_row, snapshot_message_definitions, topic_specs
from test_px4_parameter_snapshot import collect as collect_snapshot
from test_px4_parameter_snapshot import harness as _snapshot_fixture


class SchemaMessage:
    def __init__(self, timestamp):
        self.timestamp = timestamp

    @staticmethod
    def get_fields_and_field_types():
        return {"timestamp": "uint64"}


@pytest.fixture
def snapshot_harness(monkeypatch):
    return _snapshot_fixture.__wrapped__(monkeypatch)


def write_json(root, name, value):
    (root / name).write_text(json.dumps(value) + "\n")


def write_rows(root, name, rows):
    (root / name).write_text("".join(json.dumps(row) + "\n" for row in rows))


def refresh_checksums(root):
    names = sorted(p for p in root.rglob("*") if p.is_file() and p.name != "checksums.sha256")
    (root / "checksums.sha256").write_text("".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(root)}\n" for path in names))


@pytest.fixture
def attempt(tmp_path):
    run_id, attempt_id = "G0-P0-R01", "a01"
    contract = {"contract_id": "raw_stereo_collection", "schema_version": "1.0", "pipeline_mode": "raw_only",
                "px4_scope": "all_three", "required_descent_limit_mps": 2.0}
    camera = {"image_width_px": 4, "image_height_px": 3, "fx_px": 100., "fy_px": 110., "cx_px": 2., "cy_px": 1.5,
              "camera_rate_hz": 10.}
    parameters = {"CameraModel": camera, "Capture": {"pair_tolerance_s": .001,
                  "max_gt_bracketing_gap_s": .04, "min_gt_rate_hz": 50.}}
    source = {"run_id": run_id, "workbook_sha256": "a"*64, "parameters": parameters, "collection_contract": contract}
    identity = {"run_id": run_id, "attempt_id": attempt_id}
    for name in ("run_manifest.json", "effective_config.json"):
        write_json(tmp_path, name, {**identity, "workbook_sha256": "a"*64, "collection_contract": contract})
    write_json(tmp_path, "collection_contract.json", contract)
    write_json(tmp_path, "workbook_parameters.json", parameters)
    write_json(tmp_path, "flight_reference.json", {"science_duration_s": 1., "samples": []})
    write_json(tmp_path, "controller_result.json", {**identity, "controller_status": "science_completed"})
    write_rows(tmp_path, "events.jsonl", [{"event": event, "simulation_epoch": 0, "simulation_timestamp_ns": stamp}
                for event, stamp in (("science_start", 1_000_000_000), ("science_end", 2_000_000_000))])
    package = tmp_path.parent / (tmp_path.name + "-installed-message-definitions")
    (package / "msg").mkdir(parents=True)
    classes = {spec["message_class"]: SchemaMessage for spec in topic_specs()}
    for name in classes:
        (package / "msg" / f"{name}.msg").write_text("uint64 timestamp\n")
    definitions = snapshot_message_definitions(tmp_path, classes, package_share=package)
    write_json(tmp_path, "state_capture_summary.json", {"status": "STATE_CAPTURE_COMPLETE", "message_definitions": {
        "path": "px4_message_definitions/manifest.json",
        "sha256": hashlib.sha256((tmp_path / "px4_message_definitions/manifest.json").read_bytes()).hexdigest()}})
    streams = {}
    for stream in ("left", "right", "state", *qc.PX4_STREAM_TOPICS):
        bag = tmp_path / "raw_images_or_lossless_bag" / stream
        bag.mkdir(parents=True)
        path = bag / f"{stream}_0.db3"
        path.write_bytes(f"immutable source fixture for {stream}".encode())
        streams[stream] = {"files": [{"path_from_attempt_root": str(path.relative_to(tmp_path)),
            "size_bytes": path.stat().st_size, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}],
            "topic_counts": {}}
    frames, pairs = [], []
    for number in range(11):
        stamp = 1_000_000_000+number*100_000_000
        pair_id = f"pair-{number}"
        for side in ("left", "right"):
            frames.append({**identity, "camera_id": side, "frame_id": f"{side}-{number}", "pair_id": pair_id,
                "simulation_epoch": 0, "image_timestamp_ns": stamp, "image_width_px": 4, "image_height_px": 3,
                "image_pixels_sha256": "b"*64,
                "original_image_reference": f"raw_images_or_lossless_bag/{side}/{side}_0.db3#message_id={number+1}"})
        pairs.append({**identity, "pair_id": pair_id, "left_frame_id": f"left-{number}",
                      "right_frame_id": f"right-{number}", "simulation_epoch": 0, "pair_delta_ns": 0,
                      "left_image_timestamp_ns": stamp, "right_image_timestamp_ns": stamp,
                      "pair_midpoint_timestamp_ns": stamp})
    write_rows(tmp_path, "image_index.jsonl", frames)
    write_rows(tmp_path, "pair_index.jsonl", pairs)
    state = []
    for topic in qc.STATE_TOPICS:
        stamps = (range(1_000_000_000, 2_000_000_001, 10_000_000)
                  if topic in (qc.CLOCK, qc.GT) else [1_000_000_000])
        for stamp in stamps:
            row = {"topic": topic, "simulation_epoch": 0, "simulation_timestamp_ns": stamp,
                   "original_reference": f"raw_images_or_lossless_bag/state/state_0.db3#message_id={len(state)+1}"}
            if topic == qc.GT:
                row.update(position_world_enu_m=[2., 3., 7.], orientation_world_from_reference_xyzw=[0., 0., 0., 1.])
            state.append(row)
        streams["state"]["topic_counts"][topic] = len(stamps)
    for stream, topics in qc.PX4_STREAM_TOPICS.items():
        for number, topic in enumerate(topics):
            spec = next(spec for spec in topic_specs() if spec["topic"] == topic)
            state.append(raw_message_row(SchemaMessage(987_654), spec, simulation_epoch=0,
                latest_clock_timestamp_ns=1_500_000_000,
                definition_sha256=definitions["messages"][spec["message_class"]]["schema_sha256"],
                original_reference=f"raw_images_or_lossless_bag/{stream}/{stream}_0.db3#message_id={number+1}"))
            streams[stream]["topic_counts"][topic] = 1
    write_rows(tmp_path, "raw_state_index.jsonl", state)
    for side in ("left", "right"):
        streams[side]["topic_counts"] = {f"/{side}_camera/image": 11, f"/{side}_camera/camera_info": 1}
    write_json(tmp_path, "raw_capture_summary.json", {"status": "CAPTURE_COMPLETE", "streams": streams})
    info = {"message_count": 1, "variants": [{"width": 4, "height": 3, "k": [100., 0., 2., 0., 110., 1.5, 0., 0., 1.]}]}
    write_json(tmp_path, "image_index_summary.json", {**identity, "status": "INDEX_ONLY", "pair_count": 11,
        "pair_tolerance_ns": 1_000_000, "left": {"frame_count": 11}, "right": {"frame_count": 11},
        "camera_info": {"left": info, "right": info}})
    for phase in ("pre", "post"):
        instances = {}
        for number, role in enumerate(("target", "left", "right")):
            descent = 2.0 if role == "target" else 1.5
            values = {"MPC_Z_VEL_MAX_DN": {"status": "READ", "value": descent, "mav_param_type": 9,
                       "raw_value_hex": struct.pack("<f", descent).hex()},
                      "TEST_INTEGER": {"status": "READ", "value": 7, "mav_param_type": 6, "raw_value_hex": "07000000"}}
            instances[role] = {"instance": number, "target_system": number+1, "target_component": 1,
                "status": "COMPLETE", "native_listing": {"status": "COMPLETE", "names": list(values), "name_count": 2},
                "parameters": values}
        write_json(tmp_path, f"px4_parameters_{phase}.json", {"status": "COMPLETE", "phase": phase,
            "scope": "all_three", "parameter_write_performed": False, "instances": instances})
    write_json(tmp_path, "descent_limit_readback.json", {"required_limit_mps": 2., "required_limit_confirmed": True,
        "readback": {"status": "READ", "value_mps": 2., "parameter_name": "MPC_Z_VEL_MAX_DN", "response_mav_param_type": 9,
                     "response_source_system": 1, "response_source_component": 1}})
    code = tmp_path / "collector_code" / "campaigns" / "stereo_v1_1" / "collection_qc.py"
    code.parent.mkdir(parents=True)
    code.write_text("# frozen collector fixture\n")
    write_json(tmp_path, "collector_code_snapshot.json", {"files": {
        str(code.relative_to(tmp_path)): hashlib.sha256(code.read_bytes()).hexdigest()}})
    refresh_checksums(tmp_path)
    return tmp_path, source


def check(attempt):
    root, source = attempt
    return validate(root, source["run_id"], "a01", planned_source=source)


def test_raw_readiness_requires_no_yolo_or_tracking_artifacts_and_manifest_is_immutable(attempt):
    root, _ = attempt
    report = check(attempt)
    assert report["status"] == "RAW_DATA_READY", report
    assert report["flight_status"] == "science_completed"
    assert report["counted_in_campaign"] and not report["counted_in_39"]
    assert not (root / "observation_summary.json").exists()
    path = qc.write_dataset_manifest(root, report)
    manifest = json.loads(path.read_text())
    assert manifest["analysis_status"] == "NOT_RUN"
    assert len(manifest["evidence"]["original_artifacts"]) == 6
    assert manifest["evidence"]["artifact_sha256"]["px4_parameters_pre.json"] == hashlib.sha256(
        (root / "px4_parameters_pre.json").read_bytes()).hexdigest()
    with pytest.raises(FileExistsError):
        qc.write_dataset_manifest(root, report)


def test_failed_flight_keeps_ready_prefix_separate_from_flight_status(attempt):
    root, _ = attempt
    controller = json.loads((root / "controller_result.json").read_text())
    controller.update(controller_status="failed", failure_reason="tracking error")
    write_json(root, "controller_result.json", controller)
    events = [json.loads(line) for line in (root / "events.jsonl").read_text().splitlines()]
    events[-1]["event"] = "emergency_landing_requested"
    write_rows(root, "events.jsonl", events)
    refresh_checksums(root)
    report = check(attempt)
    assert report["status"] == "RAW_DATA_READY", report
    assert report["flight_status"] == "failed"
    assert report["evidence"]["science_window"]["scope"] == "recorded_science_prefix"


@pytest.mark.parametrize("filename", ["raw_images_or_lossless_bag/left/left_0.db3",
                                     "collector_code/campaigns/stereo_v1_1/collection_qc.py"])
def test_changed_original_or_collector_source_fails_sha_verification(attempt, filename):
    root, _ = attempt
    with (root / filename).open("ab") as handle:
        handle.write(b"changed")
    report = check(attempt)
    assert report["status"] == "RAW_DATA_INCOMPLETE"
    assert f"checksum_mismatch:{filename}" in report["infrastructure_errors"]


def test_gt_gap_is_recomputed_from_raw_index_despite_healthy_summary(attempt):
    root, _ = attempt
    rows = [json.loads(line) for line in (root / "raw_state_index.jsonl").read_text().splitlines()]
    rows = [row for row in rows if row["topic"] != qc.GT or not 1_400_000_000 < row["simulation_timestamp_ns"] < 1_600_000_000]
    write_rows(root, "raw_state_index.jsonl", rows)
    refresh_checksums(root)
    report = check(attempt)
    assert report["status"] == "RAW_DATA_INCOMPLETE"
    assert "science_images_lack_raw_gt_brackets:left" in report["infrastructure_errors"]


def test_px4_receive_clock_cannot_replace_source_timestamp(attempt):
    root, _ = attempt
    rows = [json.loads(line) for line in (root / "raw_state_index.jsonl").read_text().splitlines()]
    px4 = next(row for row in rows if row.get("stream") == "px4")
    px4["simulation_timestamp_ns"] = px4["latest_clock_timestamp_ns"]
    write_rows(root, "raw_state_index.jsonl", rows)
    refresh_checksums(root)
    report = check(attempt)
    assert "raw_px4_source_time_contract_invalid" in report["infrastructure_errors"]


@pytest.mark.parametrize("change,expected", [
    ("missing_parameter", "parameter_snapshot_inventory_invalid:post:right"),
    ("decoded_mismatch", "parameter_snapshot_value_invalid:post:right:TEST_INTEGER"),
    ("target_limit", "target_descent_limit_mismatch:post"),
    ("identity", "parameter_snapshot_identity_changed:right"),
])
def test_parameter_census_wire_values_target_limit_and_identity_are_checked(attempt, change, expected):
    root, _ = attempt
    post = json.loads((root / "px4_parameters_post.json").read_text())
    right = post["instances"]["right"]
    if change == "missing_parameter":
        right["parameters"].pop("TEST_INTEGER")
    elif change == "decoded_mismatch":
        right["parameters"]["TEST_INTEGER"]["value"] = 8
    elif change == "target_limit":
        limit = post["instances"]["target"]["parameters"]["MPC_Z_VEL_MAX_DN"]
        limit.update(value=1.5, raw_value_hex="0000c03f")
    else:
        right["target_system"] = 44
    write_json(root, "px4_parameters_post.json", post)
    refresh_checksums(root)
    report = check(attempt)
    assert report["status"] == "RAW_DATA_INCOMPLETE"
    assert expected in report["protocol_errors"]


def test_camera_parameters_need_not_equal_target_and_changes_are_retained(attempt):
    root, _ = attempt
    post = json.loads((root / "px4_parameters_post.json").read_text())
    post["instances"]["left"]["parameters"]["TEST_INTEGER"].update(value=8, raw_value_hex="08000000")
    write_json(root, "px4_parameters_post.json", post)
    refresh_checksums(root)
    report = check(attempt)
    assert report["status"] == "RAW_DATA_READY", report
    assert "parameters_changed_during_collection:left" in report["warnings"]
    assert report["evidence"]["parameter_changes"]["left"][0]["name"] == "TEST_INTEGER"


def test_missing_science_and_path_escape_never_report_ready(attempt):
    root, _ = attempt
    write_rows(root, "events.jsonl", [])
    refresh_checksums(root)
    with (root / "checksums.sha256").open("a") as handle:
        handle.write(f"{'a'*64}  ../outside\n")
    report = check(attempt)
    assert report["status"] == "RAW_DATA_INCOMPLETE"
    assert "science_window_unavailable" in report["infrastructure_errors"]
    assert "missing_or_invalid_checksums" in report["infrastructure_errors"]


@pytest.mark.parametrize("filename,payload", [
    ("px4_parameters_pre.json", {"status": "COMPLETE", "instances": []}),
    ("raw_capture_summary.json", {"status": "CAPTURE_COMPLETE", "streams": ["left"]}),
])
def test_malformed_artifacts_return_incomplete_report_and_manifest(attempt, filename, payload):
    root, _ = attempt
    write_json(root, filename, payload)
    refresh_checksums(root)
    report = check(attempt)
    assert report["status"] == "RAW_DATA_INCOMPLETE"
    assert qc.write_dataset_manifest(root, report).is_file()


def test_pair_midpoint_is_checked_against_source_frame_time(attempt):
    root, _ = attempt
    pairs = [json.loads(line) for line in (root / "pair_index.jsonl").read_text().splitlines()]
    pairs[0]["pair_midpoint_timestamp_ns"] += 2_000_000
    write_rows(root, "pair_index.jsonl", pairs)
    refresh_checksums(root)
    assert "invalid_pair_index_row" in check(attempt)["infrastructure_errors"]


def test_unused_nonfinite_real32_stays_lossless_without_becoming_missing_readback(attempt):
    root, _ = attempt
    for phase in ("pre", "post"):
        snapshot = json.loads((root / f"px4_parameters_{phase}.json").read_text())
        for instance in snapshot["instances"].values():
            instance["parameters"]["UNUSED_FLOAT"] = {"status": "READ", "value": None, "mav_param_type": 9,
                                                     "raw_value_hex": "0000c07f", "nonfinite_value": "NaN"}
            instance["native_listing"]["names"].append("UNUSED_FLOAT")
            instance["native_listing"]["name_count"] += 1
        write_json(root, f"px4_parameters_{phase}.json", snapshot)
    refresh_checksums(root)
    report = check(attempt)
    assert report["status"] == "RAW_DATA_READY", report
    assert "nonfinite_parameter_recorded:pre:target:UNUSED_FLOAT" in report["warnings"]


def test_actual_parameter_snapshot_producer_flows_into_collection_qc(attempt, snapshot_harness):
    root, _ = attempt
    for phase in ("pre", "post"):
        path = root / f"px4_parameters_{phase}.json"
        path.unlink()
        produced = collect_snapshot(snapshot_harness, path, phase)
        assert produced["status"] == "COMPLETE"
        assert produced["instances"]["target"]["parameters"]["TEST_INT"]["value"] == 2139095041
    refresh_checksums(root)
    report = check(attempt)
    assert report["status"] == "RAW_DATA_READY", report
    assert report["evidence"]["parameter_snapshots"]["pre"]["instances"]["target"]["parameter_count"] == 3
    assert report["evidence"]["parameter_changes"] == {"target": [], "left": [], "right": []}


def test_raw_px4_fields_must_match_the_recorded_definition(attempt):
    root, _ = attempt
    rows = [json.loads(line) for line in (root / "raw_state_index.jsonl").read_text().splitlines()]
    next(row for row in rows if row.get("stream") == "px4")["message_fields"]["unrecorded_field"] = 12
    write_rows(root, "raw_state_index.jsonl", rows)
    refresh_checksums(root)
    assert "raw_px4_message_definition_mismatch" in check(attempt)["infrastructure_errors"]


def test_px4_warmup_before_first_clock_is_preserved_without_claiming_time_alignment(attempt):
    root, _ = attempt
    rows = [json.loads(line) for line in (root / "raw_state_index.jsonl").read_text().splitlines()]
    early = dict(next(row for row in rows if row.get("stream") == "px4"))
    early.update(simulation_epoch=None, latest_clock_timestamp_ns=None,
                 original_reference="raw_images_or_lossless_bag/px4_target/px4_target_0.db3#message_id=99")
    rows.insert(0, early)
    write_rows(root, "raw_state_index.jsonl", rows)
    capture = json.loads((root / "raw_capture_summary.json").read_text())
    capture["streams"]["px4_target"]["topic_counts"][early["topic"]] += 1
    write_json(root, "raw_capture_summary.json", capture)
    refresh_checksums(root)
    report = check(attempt)
    assert report["status"] == "RAW_DATA_READY", report
    context = report["evidence"]["time_coverage"]["px4_clock_reception_context"][early["topic"]]
    assert context["sample_count"] == 1  # The context-free warmup is not a science-time measurement.
    assert context["measurement_time_alignment_verified"] is False


def test_legacy_qc_is_selected_without_explicit_raw_only_contract(tmp_path):
    report = validate(tmp_path, "G0-P0-R01", "a01")
    assert report["status"] == "INFRASTRUCTURE_FAILED"
    assert "missing_observation_summary" in report["infrastructure_errors"]
    with pytest.raises(ValueError, match="explicit raw_only"):
        qc.validate_collection(tmp_path, "G0-P0-R01", "a01", {})


def test_standalone_qc_cli_can_load_raw_contract_without_pythonpath(attempt):
    root, source = attempt
    write_json(root, "planned_source.json", source)
    result = subprocess.run([sys.executable, "-B", str(SIM_ROOT / "campaigns/stereo_v1_1/qc_attempt.py"),
        "--attempt-dir", str(root), "--run-id", source["run_id"], "--attempt-id", "a01",
        "--planned-source-json", str(root / "planned_source.json")],
        cwd=root, env={**os.environ, "PYTHONPATH": "", "PYTHONDONTWRITEBYTECODE": "1"},
        text=True, capture_output=True, timeout=10, check=False)
    assert result.returncode == 0, result.stderr
    assert json.loads((root / "qc_report.json").read_text())["status"] == "RAW_DATA_READY"


def test_stored_bags_and_parameter_producers_reach_ready_without_analysis(attempt, snapshot_harness, monkeypatch):
    from campaigns.stereo_v1_1 import bag_index, capture_streams
    from test_raw_px4_collection import make_raw_attempt

    root, source = attempt
    # Replace only this test's synthetic originals with the storage producer fixture.
    shutil.rmtree(root / "raw_images_or_lossless_bag")
    shutil.rmtree(root / "px4_message_definitions")
    for name in ("image_index.jsonl", "pair_index.jsonl", "raw_state_index.jsonl", "image_index_summary.json"):
        (root / name).unlink()
    make_raw_attempt(root, monkeypatch)
    write_json(root, "state_capture_summary.json", {"status": "STATE_CAPTURE_COMPLETE", "message_definitions": {
        "path": "px4_message_definitions/manifest.json",
        "sha256": hashlib.sha256((root / "px4_message_definitions/manifest.json").read_bytes()).hexdigest()}})
    source["parameters"]["CameraModel"].update(image_width_px=2, image_height_px=2, fy_px=100.,
                                               cx_px=1., cy_px=1., camera_rate_hz=50.)
    write_json(root, "workbook_parameters.json", source["parameters"])
    write_json(root, "flight_reference.json", {"science_duration_s": .02, "samples": []})
    write_rows(root, "events.jsonl", [{"event": name, "simulation_epoch": 0, "simulation_timestamp_ns": stamp}
        for name, stamp in (("science_start", 1_000_000_000), ("science_end", 1_020_000_000))])
    capture = json.loads((root / "raw_capture_summary.json").read_text())
    capture["streams"] = {}
    for directory in (root / "raw_images_or_lossless_bag").iterdir():
        capture["streams"][directory.name] = {
            "topic_counts": capture_streams.metadata_counts(directory / "metadata.yaml"),
            "files": [{"path_from_attempt_root": str(path.relative_to(root)), "size_bytes": path.stat().st_size,
                       "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in sorted(directory.iterdir())],
        }
    write_json(root, "raw_capture_summary.json", capture)
    index = bag_index.index_attempt(root, source["run_id"], "a01", collection_contract=source["collection_contract"])
    assert index["raw_px4_message_count"] == 9
    for phase in ("pre", "post"):
        path = root / f"px4_parameters_{phase}.json"
        path.unlink()
        assert collect_snapshot(snapshot_harness, path, phase)["status"] == "COMPLETE"
    refresh_checksums(root)
    report = check(attempt)
    assert report["status"] == "RAW_DATA_READY", report
    manifest = json.loads(qc.write_dataset_manifest(root, report).read_text())
    assert manifest["evidence"]["index_counts"]["pair_count"] == 2
    assert manifest["analysis_status"] == "NOT_RUN"
    assert len(manifest["evidence"]["original_artifacts"]) == 12  # Six DBs plus six metadata files.
