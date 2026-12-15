"""Real immutable pair -> selected method -> single IPv4 loopback report."""
from dataclasses import replace
import json
import socket
from types import SimpleNamespace

import pytest

from Workstation.application.standalone_backend import StandalonePanelBackend
from Workstation.measurement.frozen_inputs import FrozenGeometryInputs, FrozenMethodGeometry, FrozenPairInputs
from Workstation.measurement.gcs import Destination, GcsTransmitter, Unavailable, encode_report, evaluate_target
from Workstation.tests.measurement_fixtures import detection_observation, pixhawk_attempt, frozen_snapshot
from Workstation.ui.settings_workspace import SettingsWorkspace
from Workstation.workstation_core.measurement_methods import MeasurementMethodStatus, PIXHAWK_RTK_LIVE
from Workstation.workstation_core.settings import AppSettings

METHOD = PIXHAWK_RTK_LIVE


def sample():
    a = pixhawk_attempt()
    a = replace(a, left_gps=replace(a.left_gps, altitude_ellipsoid_m=134.0),
                right_gps=replace(a.right_gps, altitude_ellipsoid_m=134.0),
                left_detection=replace(a.left_detection, class_name="드론", confidence=0.94),
                right_detection=replace(a.right_detection, class_name="드론", confidence=0.82))
    status = MeasurementMethodStatus(METHOD, a.measurement_method_instance_id, True,
                                     warnings=("test warning",), requires_live_gnss=True,
                                     component_sources=a.measurement_component_sources)
    context = FrozenGeometryInputs(
        a.geometry_config, (status,), {(METHOD, status.instance_id): FrozenMethodGeometry(a.intrinsics)},
        {}, a.attempt_session_id, "test")
    return FrozenPairInputs(
        physical_key=("pair", 1), snapshot=frozen_snapshot(a), requested_timestamp_basis=a.timestamp_basis,
        timestamp_basis=a.timestamp_basis, timing_fallback_reason="", pair_timing_decision=None,
        left_pairing_timestamp_s=1.0, right_pairing_timestamp_s=1.01,
        created_monotonic_s=1.02, created_wall_s=a.created_wall_s, detection_midpoint_s=1.005,
        left_detection=a.left_detection, right_detection=a.right_detection,
        left_attitude=a.left_attitude, right_attitude=a.right_attitude,
        left_attitude_age_s=0.0, right_attitude_age_s=0.0, left_gps=a.left_gps,
        right_gps=a.right_gps, measurement_start=None, reused_inputs=(), geometry_inputs=context)


class Geoid:
    def undulation_m(self, lat, lon):
        assert lat == pytest.approx(37, abs=0.001)
        assert lon == pytest.approx(127, abs=0.001)
        return 23.5


def test_packet_and_invalid_values():
    outcome = evaluate_target(sample(), Destination("127.0.0.1", 5006, METHOD))
    assert outcome.status == "ESTIMATED"
    report, data = encode_report(outcome, Geoid())
    assert set(report) == {"detected_lat", "detected_lon", "detected_alt", "score", "target", "status", "timestamp"}
    assert len(data) <= 1200 and json.loads(data.decode("utf-8")) == report
    assert report["score"] == 0.82 and report["target"] == "드론" and report["status"] == "detected"
    assert report["detected_alt"] == pytest.approx(outcome.result["target_altitude_ellipsoid_m"] - 23.5)
    assert type(report["timestamp"]) is int
    for key, value in (("target_latitude_deg", 91), ("target_longitude_deg", None),
                       ("target_altitude_ellipsoid_m", True), ("target_altitude_ellipsoid_m", float("nan"))):
        with pytest.raises(ValueError):
            encode_report(SimpleNamespace(result={**outcome.result, key: value},
                                          attempt_payload=outcome.attempt_payload), Geoid())
    for key, value in (("class_name", "드론" * 500), ("confidence", 1.1), ("confidence", False)):
        changed = {**outcome.attempt_payload["left_detection"], key: value}
        with pytest.raises(ValueError):
            encode_report(SimpleNamespace(result=outcome.result, attempt_payload={
                **outcome.attempt_payload, "left_detection": changed}), Geoid())


def test_solver_selection_does_not_fall_back():
    f = sample()
    ctx = f.geometry_inputs
    rows = tuple(replace(ctx.statuses[0], solver_id=k, solver_config_id=k+"-config") for k in ("a", "b"))
    f = replace(f, geometry_inputs=replace(ctx, statuses=rows))
    dest = Destination("127.0.0.1", 5006, METHOD)
    with pytest.raises(Unavailable):
        evaluate_target(f, dest)
    with pytest.raises(Unavailable):
        evaluate_target(f, replace(dest, solver="missing"))
    result = evaluate_target(f, replace(dest, solver="b", config="b-config"))
    assert result.solver_id == "b"


def test_loopback_one_way_and_history():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
        receiver.bind(("127.0.0.1", 0))
        receiver.settimeout(3)
        tx = GcsTransmitter(Destination(*receiver.getsockname(), METHOD), geoid_factory=Geoid)
        try:
            f = sample()
            tx.submit(replace(f, geometry_inputs=None), True)
            tx.submit(f, False)
            before = json.loads(receiver.recv(1201))
            assert not list(tx.drain_events())
            tx.submit(replace(f, snapshot=replace(f.snapshot, pair_id="second", pair_sequence=2)), True)
            last = json.loads(receiver.recv(1201))
            assert tx.snapshot()["count"] == 2
            assert before["timestamp"] <= last["timestamp"]
            assert [e["packet"] for e in tx.drain_events()] == [last]
        finally:
            tx.stop()
        tx.submit(f, False)
        receiver.settimeout(0.2)
        with pytest.raises(socket.timeout):
            receiver.recv(1201)


def test_gcs_settings_auto_start_stop_and_independent_solver(workstation_qapplication, monkeypatch):
    panel = SimpleNamespace(distance_recording_enabled=True)
    events = []
    panel.append_workstation_data = lambda stream, item, **kw: events.append((stream, item)) or True
    backend = StandalonePanelBackend(panel)
    monkeypatch.setattr(backend, "measurement_methods_snapshot", lambda: {"solver_methods": [
        {"method_id": METHOD, "solver_id": "example", "solver_config_id": "config1"}]})
    monkeypatch.setattr("Workstation.measurement.gcs.GcsTransmitter",
                        lambda dest: GcsTransmitter(dest, geoid_factory=Geoid))
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
        receiver.bind(("127.0.0.1", 0))
        receiver.settimeout(3)
        settings = AppSettings(gcs_method_id=METHOD, gcs_udp_port=receiver.getsockname()[1])
        monkeypatch.setattr(backend, "workstation_settings_snapshot", lambda: vars(settings))
        ui = SettingsWorkspace(backend)
        try:
            assert ui.gcsAuto.isChecked() and not ui.gcsIp.isEnabled()
            panel._gcs_live_pair_observer(sample())
            report = json.loads(receiver.recv(1201))
            ui._poll_gcs()
            assert json.loads(ui.gcsPacket.toPlainText()) == report
            assert events[0][0] == "events" and events[0][1]["payload"]["packet"] == report
            ui.gcsStop.click()
            assert ui.gcsIp.isEnabled() and panel._gcs_live_pair_observer is None
            ui.gcsSolver.setCurrentIndex(1)
            assert ui.settings_payload()["gcs_solver_config_id"] == "config1"
            ui.gcsStart.click()
            assert backend._gcs_tx.destination.solver == "example"
        finally:
            ui.dispose_view_resources()
            ui.close()
        assert panel._gcs_live_pair_observer is None


def test_real_panel_applies_destination_without_recording(tmp_path, monkeypatch, workstation_qapplication):
    from Workstation import standalone_gui
    from Workstation.application.main_window import WorkstationMainWindow
    from Workstation.workstation_core.settings import load_settings

    cls = standalone_gui.WirisStereoDistancePanel
    monkeypatch.setattr(cls, "_initial_status", lambda self: None)
    monkeypatch.setattr(cls, "_auto_load_intrinsics", lambda self: None)
    monkeypatch.setattr("Workstation.measurement.gcs.GcsTransmitter",
                        lambda dest: GcsTransmitter(dest, geoid_factory=Geoid))
    panel = cls(app_root=tmp_path)
    backend = StandalonePanelBackend(panel)
    window = WorkstationMainWindow(backend=backend)
    window.status_adapter.stop()
    ui = window.settings_workspace
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
            receiver.bind(("127.0.0.1", 0))
            receiver.settimeout(3)
            ui.gcsMethod.setCurrentIndex(ui.gcsMethod.findData(METHOD))
            ui.gcsPort.setValue(receiver.getsockname()[1])
            assert window.commands.invoke("settings.save")
            saved = load_settings(panel.settings_path)
            assert saved.gcs_method_id == METHOD and saved.gcs_udp_port == receiver.getsockname()[1]
            assert saved.gcs_auto_start and ui.gcsStop.isEnabled()
            assert not panel.distance_recording_enabled
            capture = panel._measurement_view_controller().services.capture
            from Workstation.workstation_core.sync import MatchedPair

            fixture = sample()
            observed = []
            submit = capture.actions.gcs_observer.get(None)

            def on_pair(pair):
                observed.append(pair)
                submit(fixture)

            monkeypatch.setattr(panel, "_gcs_live_pair_observer", on_pair)
            pair = MatchedPair(
                detection_observation("left", 340, 1, candidates=((300, 0.5, 1), (340, 0.96, 1))),
                detection_observation("right", 300, 1.01), 0.01, 1.005)
            capture._freeze_measurement_pair_inputs(pair)
            capture._freeze_measurement_pair_inputs(pair)
            replay = replace(pair, left=detection_observation("left", 341, 1.02))
            replay.left.timestamp_metadata["replay"] = True
            capture._freeze_measurement_pair_inputs(replay)
            assert len(observed) == 1
            assert observed[0].left_detection.selected_candidate_index == 1
            assert json.loads(receiver.recv(1201))["status"] == "detected"
            assert backend.gcs_tx_snapshot()["count"] == 1
            ui.gcsStop.click()
            assert capture.actions.gcs_observer.get(None) is None
    finally:
        window.close()
        panel.close()
        window.deleteLater()
        panel.deleteLater()
        workstation_qapplication.processEvents()


def test_no_fake_msl_or_retry_after_grid_error():
    from Workstation.workstation_core.geoid import GeoidUnavailable

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
        receiver.bind(("127.0.0.1", 0))
        receiver.settimeout(0.4)

        def missing():
            raise GeoidUnavailable("missing grid")

        tx = GcsTransmitter(Destination(*receiver.getsockname(), METHOD), geoid_factory=missing)
        try:
            tx.submit(sample(), True)
            with pytest.raises(socket.timeout):
                receiver.recv(1201)
            assert tx.snapshot()["errors"] == 1
            assert not list(tx.drain_events())
        finally:
            tx.stop()
