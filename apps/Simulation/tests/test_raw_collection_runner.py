"""Raw collection command/lifecycle contracts; no ROS graph or SITL is started."""
from __future__ import annotations

import io
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

SIM_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_ROOT))
from campaigns.stereo_v1_1 import campaign_run as runner
from campaigns.stereo_v1_1 import campaign_status as status_module
from campaigns.stereo_v1_1 import flight_controller as controller

CONTRACT = {
    "contract_id": "raw_stereo_collection", "schema_version": "1.0",
    "pipeline_mode": "raw_only", "px4_scope": "all_three", "required_descent_limit_mps": 2.0,
}


def _source():
    return {
        "run_id": "G0-P0-R01", "rig_group": "G0", "path_id": "P0", "sequence": 1,
        "protocol_version": "1.2", "workbook_sha256": "fixed", "seed_policy": "none",
        "collection_contract": dict(CONTRACT),
        "parameters": {"Vehicle": {}, "Capture": {"min_gt_rate_hz": 50.0,
                        "max_gt_bracketing_gap_s": .04}, "FrameGate": {}, "Entry": {}},
    }


def test_raw_postprocess_indexes_without_yolo_or_derived_performance(tmp_path, monkeypatch):
    commands = []
    monkeypatch.setattr(runner, "_run_checked", lambda command, *a, **k: commands.append(command))
    runner._postprocess(tmp_path, tmp_path / "attempt", "G0-P0-R01", "a01", _source())
    assert len(commands) == 1
    assert str(runner.CAMPAIGN_ROOT / "bag_index.py") in commands[0]
    assert commands[0][-2:] == ["--collection-contract-json", str(tmp_path / "attempt/collection_contract.json")]
    assert not (tmp_path / "파생_재처리").exists()


def test_legacy_postprocess_retains_yolo_and_gt(tmp_path, monkeypatch):
    commands = []
    monkeypatch.setattr(runner, "_run_checked", lambda command, *a, **k: commands.append(command))
    monkeypatch.setattr(runner, "_copy_verified", lambda *a: None)
    runner._postprocess(tmp_path, tmp_path / "attempt", "G0-P0-R01", "a01", "P0")
    assert len(commands) == 3
    assert str(runner.CAMPAIGN_ROOT / "postprocess_detections.py") in commands[1]
    assert str(runner.CAMPAIGN_ROOT / "align_gt.py") in commands[2]
    assert all("--collection-contract-json" not in c for c in commands)


def test_px4_identity_uses_all_three_launcher_namespaces(tmp_path):
    path = tmp_path / "runtime.log"
    path.write_text("Target PX4 instance 0: model=x namespace=/fmu port=8888\n"
                    "Camera_Left PX4 instance 1: model=l namespace=/camera_left/fmu port=8889\n"
                    "Camera_Right PX4 instance 2: model=r namespace=/camera_right/fmu port=8890\n")
    assert runner._runtime_px4_instances(path) == {"target": 0, "left": 1, "right": 2}
    path.write_text(path.read_text().replace("/camera_right/fmu", "/fmu"))
    with pytest.raises(RuntimeError, match="right"):
        runner._runtime_px4_instances(path)


def test_collector_snapshot_is_copy_and_hash_not_current_source_pointer(tmp_path, monkeypatch):
    source_dir = tmp_path / "source"
    source_dir.mkdir()
    (source_dir / "collect.py").write_text("# original collector\n")
    scripts = tmp_path / "sim/scripts"
    scripts.mkdir(parents=True)
    (scripts / "px4_auto_mission.py").write_text("# runtime helper\n")
    attempt = tmp_path / "attempt"
    attempt.mkdir()
    monkeypatch.setattr(runner, "CAMPAIGN_ROOT", source_dir)
    monkeypatch.setattr(runner, "SIM_ROOT", tmp_path / "sim")
    monkeypatch.setattr(runner, "FROZEN_FILES", ("collect.py",))
    evidence = runner._snapshot_collector_code(attempt)
    (source_dir / "collect.py").write_text("# later edit\n")
    preserved = attempt / "collector_code/campaigns/stereo_v1_1/collect.py"
    assert preserved.read_text() == "# original collector\n"
    for relative, digest in evidence["files"].items():
        assert not Path(relative).is_absolute()
        assert runner._sha256(attempt / relative) == digest
    with pytest.raises(FileExistsError):
        runner._snapshot_collector_code(attempt)


@pytest.mark.parametrize("post_failure", [False, True])
def test_raw_runner_orders_snapshots_and_preserves_partial_failure(tmp_path, monkeypatch, post_failure):
    from campaigns.stereo_v1_1 import collection_qc
    source = _source()
    attempt = tmp_path / "attempt"
    attempt.mkdir()
    (tmp_path / "environment_report.json").write_text(json.dumps({"status": "PREFLIGHT_PASS", "workbook_sha256": "fixed", "collection_contract": CONTRACT}))
    (attempt / "flight_reference.json").write_text('{"science_duration_s": 1}')
    (attempt / "collection_contract.json").write_text(json.dumps(CONTRACT))
    (tmp_path / "run_status.json").write_text(json.dumps({"run_slots": [{"run_id": source["run_id"], "attempts": [{}]}]}))
    actions, commands, processes = [], {}, {}

    class Process:
        returncode = 0
        def __init__(self, role):
            self.role = role
            self.running = role != "controller"
        def poll(self):
            return None if self.running else self.returncode

    def spawn(command, log, **kwargs):
        role = {"runtime.log": "operator", "capture_runner.log": "images", "state_recorder.log": "state", "controller.log": "controller"}[log.name]
        actions.append("start_" + role)
        commands[role] = command
        processes[role] = Process(role)
        return processes[role], io.StringIO()

    def stop(process, timeout):
        if process is None:
            return None
        process.running = False
        actions.append("stop_" + process.role)
        return 0

    def snapshot(path, phase, contract):
        actions.append("snapshot_" + phase)
        if phase == "pre":
            assert "images" not in processes and "controller" not in processes
        else:
            assert not processes["controller"].running
            assert not processes["images"].running and not processes["state"].running
            assert processes["operator"].running
        (path / f"px4_parameters_{phase}.json").write_text(json.dumps({"status": "INCOMPLETE" if post_failure and phase == "post" else "COMPLETE"}))
        if post_failure and phase == "post":
            raise RuntimeError("post snapshot incomplete")

    def checked(command, log, **kwargs):
        actions.append("index" if "bag_index.py" in " ".join(command) else "readiness")

    def manifest(path, qc):
        out = path / "dataset_manifest.json"
        out.write_text(json.dumps({"collection_status": qc["status"]}))
        return out

    monkeypatch.setattr(runner, "ROOT_PYTHON", Path(sys.executable))
    monkeypatch.setattr(runner, "YOLO_PYTHON", tmp_path / "missing_yolo_python")
    monkeypatch.setattr(runner, "check_owned_model", lambda: pytest.fail("raw path must not inspect YOLO"))
    monkeypatch.setattr(runner.shutil, "disk_usage", lambda p: SimpleNamespace(free=100_000_000_000))
    monkeypatch.setattr(runner, "_existing_sitl_processes", lambda: [])
    monkeypatch.setattr(runner, "_prepare_attempt", lambda *a: ("a01", attempt, source["run_id"]))
    monkeypatch.setattr(runner, "scenario_environment", lambda *a: {})
    monkeypatch.setattr(runner, "_spawn", spawn)
    monkeypatch.setattr(runner, "_stop_process", stop)
    monkeypatch.setattr(runner, "_wait_token", lambda *a: None)
    monkeypatch.setattr(runner, "_snapshot_parameters", snapshot)
    monkeypatch.setattr(runner, "_run_checked", checked)
    monkeypatch.setattr(runner, "validate_attempt", lambda *a, **k: {
        "run_id": source["run_id"], "attempt_id": "a01", "status": "RAW_DATA_READY",
        "flight_status": "science_completed", "counted_in_campaign": True, "counted_in_39": False,
        "infrastructure_errors": [], "protocol_errors": [], "warnings": []})
    monkeypatch.setattr(collection_qc, "write_dataset_manifest", manifest)
    monkeypatch.setattr(runner, "finish_attempt", lambda *a: actions.append("commit"))
    qc = runner._run_one(tmp_path, source)
    assert actions.index("snapshot_pre") < actions.index("start_images")
    assert actions.index("snapshot_post") < actions.index("stop_operator") < actions.index("index")
    assert actions[-1] == "commit"
    for role in ("images", "state", "controller"):
        assert "--collection-contract-json" in commands[role]
    assert "--descent-limit-mps" not in commands["controller"]
    assert not (attempt / "yolo_processing.log").exists()
    assert qc["status"] == ("RAW_DATA_INCOMPLETE" if post_failure else "RAW_DATA_READY")
    assert (attempt / "dataset_manifest.json").is_file()
    checksums = (attempt / "checksums.sha256").read_text()
    assert "dataset_manifest.json" in checksums and "px4_parameters_post.json" in checksums


@pytest.mark.parametrize("status,value,admitted", [("READ", 2.0, True), ("READ", 1.5, False), ("TIMEOUT", None, False)])
def test_controller_requires_own_readback_before_origin_mode_or_arm(tmp_path, monkeypatch, status, value, admitted):
    calls = []
    master = SimpleNamespace(close=lambda: calls.append("closed"))
    bridge = SimpleNamespace(set_clock_handler=lambda _: None, close=lambda: calls.append("bridge_closed"))
    monkeypatch.setattr(controller, "RosObservationBridge", lambda *a, **k: bridge)
    monkeypatch.setattr(controller.mavutil, "mavlink_connection", lambda *a, **k: master)
    monkeypatch.setattr(controller, "wait_heartbeat", lambda *a: None)
    monkeypatch.setattr(controller, "GcsHeartbeat", lambda *a: SimpleNamespace(start=lambda: None, stop=lambda: None))
    monkeypatch.setattr(controller, "read_descent_parameter", lambda *a, **k: {"status": status, "value_mps": value})
    monkeypatch.setattr(controller, "apply_descent_limit", lambda *a, **k: pytest.fail("raw controller cannot write parameters"))
    monkeypatch.setattr(controller, "set_mode", lambda *a: pytest.fail("test must not set mode"))
    monkeypatch.setattr(controller, "arm", lambda *a: pytest.fail("test must not arm"))
    def origin(*a):
        calls.append("origin")
        return SimpleNamespace(as_xyz=lambda: [0, 0, 0]), None, {}
    monkeypatch.setattr(controller, "_collect_origin", origin)
    args = SimpleNamespace(collection_contract=CONTRACT, descent_limit_mps=None, setpoint_hz=50.0,
                           entry_timeout_s=30.0, entry_lead_m=5.0, land_timeout_s=30.0,
                           protocol_version="1.1", connect="unused", heartbeat_timeout_s=1.0, preflight_only=True)
    log = controller.AttemptLog(tmp_path, "run", "a01")
    samples = [{"t_science_s": 0.0, "velocity_world_enu_mps": [0.0, -1.0, -1.7]}]
    try:
        if admitted:
            assert controller._fly(args, samples, log)["controller_status"] == "preflight_complete"
        else:
            with pytest.raises(RuntimeError, match="independently confirmed"):
                controller._fly(args, samples, log)
    finally:
        log.finish("test")
    saved = json.loads((tmp_path / "descent_limit_readback.json").read_text())
    assert saved["required_limit_mps"] == 2.0
    assert saved["required_limit_confirmed"] is admitted
    assert ("origin" in calls) is admitted
    assert "closed" in calls and "bridge_closed" in calls


def test_raw_status_keeps_collection_and_flight_outcomes_separate(tmp_path):
    status_module.initialize(tmp_path)
    path = tmp_path / "run_status.json"
    status = json.loads(path.read_text())
    slot = next(row for row in status["run_slots"] if row["run_id"] == "G0-P0-R01")
    slot["collection_contract"] = CONTRACT
    path.write_text(json.dumps(status))
    attempt, _ = status_module.begin_attempt(tmp_path, slot["run_id"])
    status_module.finish_attempt(tmp_path, slot["run_id"], attempt["attempt_id"], {
        "run_id": slot["run_id"], "attempt_id": attempt["attempt_id"], "status": "RAW_DATA_READY",
        "flight_status": "failed", "infrastructure_errors": [], "protocol_errors": [],
        "evidence": {"controller_status": "failed", "controller_failure_reason": "entry aborted"}})
    updated = json.loads(path.read_text())
    assert updated["valid_run_count"] == 0 and updated["raw_data_ready_count"] == 1
    final = next(row for row in updated["run_slots"] if row["run_id"] == slot["run_id"])
    assert final["collection_status"] == "RAW_DATA_READY" and final["flight_status"] == "failed"
    with pytest.raises(ValueError, match="already exists"):
        status_module.begin_attempt(tmp_path, slot["run_id"])


@pytest.mark.parametrize("command,extra", [("all", []), ("resume", []), ("run", ["--run-id", "G0-P0-R01"])])
def test_legacy_runner_cannot_start_raw_workbook_root(tmp_path, monkeypatch, command, extra):
    (tmp_path / "run_status.json").write_text(json.dumps({"run_slots": [_source()]}))
    monkeypatch.setattr(sys, "argv", ["campaign_run.py", command, "--output-root", str(tmp_path), *extra])
    monkeypatch.setattr(runner, "_run_one", lambda *a: pytest.fail("implicit legacy route must not run"))
    with pytest.raises(SystemExit) as error:
        runner.main()
    assert error.value.code == 2


def test_raw_preflight_does_not_read_model_or_probe_yolo_runtime(tmp_path, monkeypatch):
    from campaigns.stereo_v1_1 import campaign_preflight as preflight
    from campaigns.stereo_v1_1 import workbook_campaign as workbook
    source = _source()
    source["parameters"]["Motion"] = {"acceleration_limit_mps2": 3.0}
    source["reference_preview"] = {"peak_acceleration_mps2": 1.0, "minimum_camera_edge_margin_px": 50}
    plan = {"planned_runs": [source], "planned_run_count": 1,
            "workbook_sha256": "fixed", "collection_contract": CONTRACT}
    commands = []
    monkeypatch.setattr(workbook, "build_workbook_plan", lambda p: plan)
    monkeypatch.setattr(preflight, "OUTPUT_PARENT", tmp_path)
    # No model_manifest.json: raw preflight must not even try to read it.
    monkeypatch.setattr(preflight, "CAMPAIGN_ROOT", tmp_path / "no_yolo_assets")
    monkeypatch.setattr(preflight, "evaluate_environment_contract", lambda *a, **k: {
        "checks": [{"name": "test_no_live_probe", "status": "FAIL", "detail": "unit isolation"}]})
    monkeypatch.setattr(preflight, "_command_version", lambda *a, **k: {"available": True, "version": "test"})
    monkeypatch.setattr(preflight, "_existing_sitl_processes", lambda: [])
    monkeypatch.setattr(preflight, "run_group", lambda *a, **k: pytest.fail("no SITL in unit test"))
    monkeypatch.setattr(preflight.subprocess, "run", lambda command, **k: commands.append(command) or
                        SimpleNamespace(returncode=0, stdout="", stderr=""))
    monkeypatch.setenv("SASL_WORKSTATION_DATA_ROOT", str(tmp_path))
    monkeypatch.setenv("STEREO_V1_1_ROOT_PYTHON", sys.executable)
    monkeypatch.setenv("STEREO_V1_1_YOLO_PYTHON", sys.executable)
    report = preflight.collect(tmp_path / "out", workbook_path=tmp_path / "input.xlsx")
    assert report["collection_contract"] == CONTRACT
    assert "isolated_yolo_python_and_device" not in {r["name"] for r in report["checks"]}
    assert "pinned_yolo_model" not in {r["name"] for r in report["checks"]}
    assert all("ultralytics" not in " ".join(command) for command in commands)
    assert report["software"]["yolo_device_requested"] is None


@pytest.mark.parametrize("phase", ["pre", "post"])
def test_parameter_snapshot_owns_temporary_connections_and_closes_them(tmp_path, monkeypatch, phase):
    from campaigns.stereo_v1_1 import px4_parameter_snapshot as snapshots
    from campaigns.stereo_v1_1 import descent_limit_readback as readback
    from campaigns.stereo_v1_1 import descent_limit_override as override
    import px4_auto_mission
    calls = []
    monkeypatch.setattr(runner, "_runtime_px4_instances", lambda p: {"target": 0, "left": 1, "right": 2})
    def connect(endpoint):
        calls.append(("open", endpoint))
        return SimpleNamespace(close=lambda: calls.append(("close", endpoint)))
    monkeypatch.setattr(controller.mavutil, "mavlink_connection", connect)
    monkeypatch.setattr(px4_auto_mission, "wait_heartbeat", lambda *a: None)
    monkeypatch.setattr(readback, "read_descent_parameter", lambda master: {"status": "READ", "value_mps": 1.5})
    monkeypatch.setattr(override, "apply_descent_limit", lambda master, value, initial:
                        calls.append(("apply", value)) or {"confirmation_status": "CONFIRMED"})
    def snapshot(**kwargs):
        calls.append(("snapshot", kwargs["phase"]))
        assert kwargs["native_param_binary"].name == "px4-param"
        report = {"status": "COMPLETE", "instances": {role: {"status": "COMPLETE"} for role in ("target", "left", "right")}}
        kwargs["output_path"].write_text(json.dumps(report))
        return report
    monkeypatch.setattr(snapshots, "snapshot_all_three", snapshot)
    assert runner._snapshot_parameters(tmp_path, phase, CONTRACT)["status"] == "COMPLETE"
    assert [entry[1] for entry in calls if entry[0] == "open"] == [
        "udpin:0.0.0.0:14540", "udpin:0.0.0.0:14541", "udpin:0.0.0.0:14542"]
    assert len([entry for entry in calls if entry[0] == "close"]) == 3
    assert (("apply", 2.0) in calls) is (phase == "pre")


def test_parameter_connection_failure_is_saved_and_open_connections_close(tmp_path, monkeypatch):
    from campaigns.stereo_v1_1 import px4_parameter_snapshot
    import px4_auto_mission
    closed = []
    monkeypatch.setattr(runner, "_runtime_px4_instances", lambda p: {"target": 0, "left": 1, "right": 2})
    monkeypatch.setattr(controller.mavutil, "mavlink_connection", lambda endpoint: SimpleNamespace(close=lambda: closed.append(endpoint)))
    monkeypatch.setattr(px4_auto_mission, "wait_heartbeat", lambda *a: (_ for _ in ()).throw(RuntimeError("no heartbeat")))
    monkeypatch.setattr(px4_parameter_snapshot, "snapshot_all_three", lambda **kw: pytest.fail("no unidentified snapshot"))
    with pytest.raises(RuntimeError, match="no heartbeat"):
        runner._snapshot_parameters(tmp_path, "pre", CONTRACT)
    assert closed == ["udpin:0.0.0.0:14540"]
    assert json.loads((tmp_path / "px4_parameters_pre.json").read_text())["status"] == "INCOMPLETE"


def test_prepare_raw_attempt_freezes_contract_and_actual_collector_sources(tmp_path, monkeypatch):
    source = _source()
    source.update(parameter_sources={}, repetition=1, role="calibration", shape="straight",
                  use_for_calibration=True, use_for_final_evaluation=False)
    monkeypatch.setattr(runner, "_reference", lambda source: {"length_3d_m": 100.0, "science_duration_s": 20.0})
    monkeypatch.setattr(runner, "write_scenario_environment", lambda path, *a: path.write_text("# frozen fixture\n"))
    _, attempt, _ = runner._prepare_attempt(tmp_path, source, True)
    effective = json.loads((attempt / "effective_config.json").read_text())
    manifest = json.loads((attempt / "run_manifest.json").read_text())
    inventory = json.loads((attempt / "collector_code_snapshot.json").read_text())
    assert effective["actual_yolo_mode"] == "not_run_raw_collection"
    for document in (effective, manifest):
        assert document["collection_contract"] == CONTRACT
        assert document["collection_contract_sha256"] == runner._sha256(attempt / "collection_contract.json")
    assert "collector_code/campaigns/stereo_v1_1/raw_px4.py" in inventory["files"]
    assert "collector_code/campaigns/stereo_v1_1/px4_parameter_snapshot.py" in inventory["files"]
    for relative, digest in inventory["files"].items():
        assert runner._sha256(attempt / relative) == digest
