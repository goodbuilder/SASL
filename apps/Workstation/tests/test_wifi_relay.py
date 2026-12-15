"""Loopback only. Simulate a serial relay that replies to the GCS source port."""
from ipaddress import ip_interface
import socket
import threading
import time
from types import SimpleNamespace

import pytest
from PyQt5 import QtWidgets
from pymavlink.dialects.v20 import common as mav
from Workstation.workstation_core import wifi_relay


@pytest.fixture
def relay(monkeypatch):
    link = SimpleNamespace(name="wlo1", address=ip_interface("127.0.0.1/24"))
    monkeypatch.setattr(wifi_relay, "local_ipv4_interfaces", lambda **kw: [link])
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.2", 14550))
    sock.settimeout(.05)
    stop = threading.Event()
    seen = []
    systems = [2]
    fixed = []

    def serve():
        while not stop.is_set():
            try:
                data, peer = sock.recvfrom(4096)
            except socket.timeout:
                continue
            if data[0] != 253 or data[7:10] != bytes(3):
                continue
            seen.append(peer)
            if fixed and peer[1] != 14550:
                continue
            for sysid in systems:
                encoder = mav.MAVLink(None, srcSystem=sysid, srcComponent=1)
                packet = mav.MAVLink_heartbeat_message(2, 12, 0, 0, 4, 3).pack(encoder)
                sock.sendto(packet[:7], peer)
                sock.sendto(packet[7:], peer)

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    try:
        yield systems, seen, fixed
    finally:
        stop.set()
        thread.join(1)
        sock.close()


def test_relay_identity_and_active_port_isolation(relay):
    systems, seen, fixed = relay
    def scan(busy=()):
        return wifi_relay.discover_wifi_relays(
            ("127.0.0.2",), ("udpin:0.0.0.0:14550",), busy, timeout=.15)
    assert not scan((14550,)) and not seen
    assert scan()[0]["system_id"] == 2
    fixed.append(True)
    assert scan()[0]["relay_url"] == "wifi:127.0.0.2:14550"
    fixed.clear()
    systems[:] = [1]
    assert scan()[0]["system_id"] == 1
    systems[:] = [1, 2]
    assert not scan()
    systems[:] = [3]
    assert not scan()


def test_wifi_discovery_assignment_and_connect(tmp_path, monkeypatch, relay):
    from Workstation import standalone_gui
    from Workstation.main_window import WorkstationMainWindow
    from Workstation.standalone_backend import StandalonePanelBackend
    from Workstation.workstation_core.settings import load_settings

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    cls = standalone_gui.WirisStereoDistancePanel
    monkeypatch.setattr(cls, "_initial_status", lambda self: None)
    monkeypatch.setattr(cls, "_auto_load_intrinsics", lambda self: None)
    path = tmp_path / "settings.json"
    panel = cls(app_root=tmp_path, settings_path=path)
    panel.left_pixhawk_eth_ip_edit.setText("127.0.0.2")
    wired = panel.right_pixhawk_eth_ip_edit.text()
    window = WorkstationMainWindow(backend=StandalonePanelBackend(panel))
    window.status_adapter.stop()
    view = window.pixhawk
    def wait_for(condition):
        deadline = time.monotonic() + 12
        while not condition() and time.monotonic() < deadline:
            app.processEvents()
            time.sleep(.01)
        assert condition()
    try:
        view.operation_buttons["pixhawk.discover_mavlink_candidates"].click()
        wait_for(lambda: panel.pixhawk_network_discovery_thread is None)
        view.refresh(window.status_adapter.model.snapshot())
        rows = panel._pixhawk_candidate_rows_by_source["network"]
        idx = next(i for i, row in enumerate(rows) if row["kind"] == "WIFI")
        assert view.candidate_model.item(idx, 0).text() == "Wi-Fi"
        assert view.candidate_model.item(idx, 2).text() == "127.0.0.2:14550"
        view.candidate_table.selectRow(idx)
        assert not view.candidate_buttons["left"].isEnabled()
        assert view.candidate_buttons["right"].isEnabled()
        assert not panel.assign_pixhawk_network_candidate(rows[idx]["candidate_id"], "left")
        fixed = dict(rows[idx], relay_url="wifi:127.0.0.2:14550")
        panel._set_pixhawk_candidate_rows([fixed], source="network")
        assert panel.assign_pixhawk_network_candidate(fixed["candidate_id"], "right")
        assert panel._pixhawk_selected_endpoint("right") == "udpin:0.0.0.0:14550"
        assert panel._ensure_mavlink_subscriber().peer_hosts["right"] == "127.0.0.2"
        panel._set_pixhawk_candidate_rows(rows, source="network")
        previous = panel.right_mavlink_url_edit.text(), panel.right_pixhawk_transport
        def fail_save(*args, **kwargs):
            raise OSError("write failed")
        with monkeypatch.context() as patch:
            patch.setattr(cls, "_save_current_settings", fail_save)
            assert not panel.assign_pixhawk_network_candidate(rows[idx]["candidate_id"], "right")
        assert (panel.right_mavlink_url_edit.text(), panel.right_pixhawk_transport) == previous
        view.candidate_buttons["right"].click()
        expected = "udpout:127.0.0.2:14550"
        assert panel.right_mavlink_url_edit.text() == expected, view.candidate_feedback.text()
        assert panel.right_pixhawk_eth_ip_edit.text() == wired
        saved = load_settings(path)
        assert saved.right_pixhawk_transport == "ethernet"
        assert saved.right_mavlink_url == expected
        assert not panel._mavlink_open_sides()
        view.refresh(window.status_adapter.model.snapshot())
        assert view.transport_combos["right"].currentData() == "ethernet"
        view.role_connect_buttons["right"].click()
        wait_for(lambda: "right" in panel._mavlink_open_sides())
        wait_for(lambda: panel.mavlink_pixhawk.mavlink_health_snapshot("right").identity_verified)
        assert panel._mavlink_open_sides() == {"right"}
        assert panel.mavlink_pixhawk.peer_hosts["right"] == "127.0.0.2"
        assert not panel.assign_pixhawk_network_candidate(rows[idx]["candidate_id"], "right")
        panel.discover_pixhawk_network()
        wait_for(lambda: panel.pixhawk_network_discovery_thread is None)
        active = panel._pixhawk_candidate_rows_by_source["network"]
        assert any(row["kind"] == "ACTIVE_UDP" and row["system_id"] == 2 for row in active)
        assert panel._mavlink_open_sides() == {"right"}
    finally:
        wait_for(lambda: panel.pixhawk_connection_thread is None)
        if panel._mavlink_open_sides():
            panel.disconnect_mavlink_pixhawk("right")
            wait_for(lambda: panel.pixhawk_disconnection_thread is None
                     and not panel.pixhawk_shell_threads)
        window.close()
        app.processEvents()
        window.deleteLater()
        app.processEvents()


def test_broadcast_finds_unconfigured_relay(monkeypatch):
    # The isolated namespace has only 127.0.0.0/8. Bind specifically to its
    # broadcast address so this test never listens on a real interface.
    link = SimpleNamespace(name="wlo1", address=ip_interface("127.0.0.2/8"))
    monkeypatch.setattr(wifi_relay, "local_ipv4_interfaces", lambda **kw: [link])
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind(("127.255.255.255", 14551))
        server.settimeout(1)
        def respond():
            data, peer = server.recvfrom(512)
            msg = mav.MAVLink(None).parse_char(data)
            assert msg.get_type() == "HEARTBEAT" and msg.type == mav.MAV_TYPE_GCS
            assert (msg.get_srcSystem(), msg.get_srcComponent()) == (255, 190)
            encoder = mav.MAVLink(None, srcSystem=1, srcComponent=1)
            reply = mav.MAVLink_heartbeat_message(2, 12, 0, 0, 4, 3).pack(encoder)
            server.sendto(reply, peer)
        thread = threading.Thread(target=respond)
        thread.start()
        result = wifi_relay.discover_wifi_relays((), (), timeout=.4)
        thread.join(2)
        assert [(row["system_id"], row["value"]) for row in result] == [(1, "127.0.0.1:14551")]
