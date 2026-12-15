"""Operator-only GCS test modes using isolated loopback and synthetic MAVLink."""
from dataclasses import replace
import json
import socket
import time
from types import SimpleNamespace

from PyQt5.QtTest import QTest
import pytest

from Workstation.application.standalone_backend import StandalonePanelBackend
from Workstation.measurement.gcs import Destination
from Workstation.measurement.gcs_simulation import TestReportSettings as Settings, drone_position
from Workstation.ui.settings_workspace import SettingsWorkspace
from Workstation.workstation_core.measurement_methods import PIXHAWK_RTK_LIVE
from Workstation.workstation_core.pixhawk_attitude import DualPixhawkMavlinkSubscriber
from Workstation.workstation_core.settings import AppSettings


def wait_for_reports(backend, count):
    deadline = time.monotonic() + 3
    while backend.gcs_tx_snapshot().get("count", 0) < count and time.monotonic() < deadline:
        QTest.qWait(20)
    assert backend.gcs_tx_snapshot().get("count", 0) >= count


def position_message(system=3):
    return SimpleNamespace(
        get_type=lambda: "GLOBAL_POSITION_INT", get_srcSystem=lambda: system, get_srcComponent=lambda: 1,
        get_msgId=lambda: 33, get_seq=lambda: 1, lat=370000000, lon=1270000000, alt=121250,
        relative_alt=3250, vx=1, vy=2, vz=3, hdg=9000, time_boot_ms=100)


@pytest.fixture
def endpoint(workstation_qapplication, monkeypatch):
    receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    receiver.bind(("127.0.0.1", 0))
    receiver.settimeout(0.15)
    sub = DualPixhawkMavlinkSubscriber(left_url="", right_url="", drone_url="")
    sub.connections["drone"] = object()
    health = SimpleNamespace(listener_open=True, identity_verified=True, expected_system_id=3,
                             listener_opened_monotonic_s=time.monotonic()-10)
    monkeypatch.setattr(sub, "mavlink_health_snapshot", lambda side: health)
    backend = StandalonePanelBackend(SimpleNamespace(mavlink_pixhawk=sub))
    monkeypatch.setattr(backend, "workstation_settings_snapshot",
                        lambda: vars(AppSettings(gcs_udp_port=receiver.getsockname()[1])))
    ui = SettingsWorkspace(backend)
    ui.tabs.setCurrentWidget(ui.gcsTab)
    ui.show()
    workstation_qapplication.processEvents()
    try:
        yield ui, receiver, sub, health
    finally:
        ui.dispose_view_resources()
        ui.close()
        sub.connections.clear()
        receiver.close()


def test_fixed_manual_and_repeat_do_not_mix_with_live(endpoint):
    ui, receiver, sub, _ = endpoint
    assert ui.gcsSource.count() == 3 and ui.gcsSource.currentData() == "live"
    ui.gcsSource.setCurrentIndex(1)
    assert ui.gcsFixed.isVisible() and not ui.gcsDroneHelp.isVisible()
    assert not ui._gcs_timer.isActive()
    ui.gcsLat.setValue(-3.125)
    ui.gcsLon.setValue(121.23456789)
    ui.gcsAlt.setValue(-9.125)
    ui.gcsScore.setValue(0.79)
    ui.gcsTarget.setText("드론")
    ui.gcsOnce.click()
    packet = json.loads(receiver.recv(1201))
    assert packet.pop("timestamp") > 0
    assert packet == dict(detected_lat=-3.125, detected_lon=121.23456789, detected_alt=-9.125,
                          score=0.79, target="드론", status="detected")
    assert ui.backend.gcs_tx_snapshot() == {}
    with pytest.raises(socket.timeout):
        receiver.recv(1201)
    ui.gcsStart.click()
    assert not ui.gcsOnce.isEnabled() and not ui.gcsSource.isEnabled()
    with pytest.raises(RuntimeError):
        ui.backend.start_gcs_tx(Destination(*receiver.getsockname(), PIXHAWK_RTK_LIVE))
    wait_for_reports(ui.backend, 2)
    count = ui.backend.gcs_tx_snapshot()["count"]
    assert count >= 2
    ui.tabs.setCurrentIndex(0)
    assert not ui.backend._gcs_test_timer.isActive()
    for _ in range(count):
        assert json.loads(receiver.recv(1201))["target"] == "드론"
    with pytest.raises(socket.timeout):
        receiver.recv(1201)


def test_drone_source_msl_age_identity_and_new_samples_only(endpoint):
    ui, receiver, sub, health = endpoint
    ui.gcsSource.setCurrentIndex(2)
    assert ui.gcsDroneHelp.isVisible() and not ui.gcsFixed.isVisible()
    sub._handle_mavlink_message("left", position_message(1))
    sub._handle_mavlink_message("drone", position_message(1))
    assert sub.drone_global_position() is None
    ui.gcsOnce.click()
    assert "Waiting" in ui.gcsStatus.text()
    sub._handle_mavlink_message("drone", position_message(), received_at_s=time.monotonic()-2)
    ui.gcsOnce.click()
    assert "expired" in ui.gcsStatus.text()
    with pytest.raises(socket.timeout):
        receiver.recv(1201)
    sub._handle_mavlink_message("drone", position_message())
    health.identity_verified = False
    assert sub.drone_global_position() is None
    health.identity_verified = True
    ui.gcsOnce.click()
    packet = json.loads(receiver.recv(1201))
    assert packet["detected_alt"] == 121.25
    assert packet["detected_lat"] == pytest.approx(37)
    assert packet["detected_lon"] == pytest.approx(127)
    below_sea_level = position_message()
    below_sea_level.alt = -2375
    sub._handle_mavlink_message("drone", below_sea_level)
    ui.gcsStart.click()
    packet = json.loads(receiver.recv(1201))
    assert packet["detected_lat"] == pytest.approx(37)
    assert packet["detected_lon"] == pytest.approx(127)
    assert packet["detected_alt"] == -2.375
    QTest.qWait(220)
    assert ui.backend.gcs_tx_snapshot()["count"] == 1
    sub._handle_mavlink_message("drone", position_message())
    wait_for_reports(ui.backend, 2)
    assert ui.backend.gcs_tx_snapshot()["count"] == 2
    sub._reset_link_source_state("drone")
    assert sub.drone_global_position() is None
    ui.gcsStop.click()
    assert ui.backend.gcs_tx_snapshot() == {}


def test_invalid_manual_source_and_coordinates():
    config = Settings("127.0.0.1", 5006, "fixed", 0, 0, 0, 0.95, "drone", 10)
    for changes in (dict(source="moving"), dict(rate_hz=0), dict(latitude_deg=91),
                    dict(score=1.1), dict(target=" "), dict(target="가"*500)):
        with pytest.raises(ValueError):
            replace(config, **changes)
    with pytest.raises(ValueError):
        drone_position(dict(mavlink_global_latitude_deg=999, mavlink_global_longitude_deg=1,
                             mavlink_global_altitude_m=1))
