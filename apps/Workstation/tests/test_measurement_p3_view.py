from types import SimpleNamespace

from PyQt5 import QtWidgets

from Workstation.controllers.drone_telemetry_controller import DroneTelemetryController
from Workstation.status_model import StatusModel
from Workstation.tests.test_workstation_telemetry import _gps
from Workstation.workspace_views.measurement import MeasurementWorkspace


def solver_row(solver, run, distance):
    return dict(method_id="drone_rtk_multiview", solver_id=solver, solver_run_id=run,
                status="VALID", derived={"range_m": distance})


def test_observation_switch_uses_live_drone_and_follows_selected_solver():
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    panel = SimpleNamespace(drone_telemetry_connection_state="CONNECTED", latest_gps={
        "left": _gps("left", longitude_deg=127.0),
        "right": _gps("right", longitude_deg=127.00001),
        "drone": _gps("drone", longitude_deg=127.00010, altitude_m=105.),
    })
    snapshot = DroneTelemetryController(panel).drone_telemetry_snapshot()
    reads = []
    backend = SimpleNamespace(panel=panel, drone_telemetry_snapshot=lambda: reads.append(1) or snapshot)
    workspace = MeasurementWorkspace(backend, StatusModel())
    pane = workspace.method_results_pane
    pane.snapshot = {"measurement_id": "m", "pair_id": "a", "rows": [
        solver_row("SQPNP", "r1", 11), solver_row("EPNP", "r2", 22)]}
    pane.render()
    pane.table.selectRow(1)
    assert not reads and pane.views.currentWidget() is pane.table
    pane.view_combo.setCurrentIndex(1)
    assert pane.method_combo.currentIndex() == 1
    assert "22.000" in pane.method_position.text()
    assert "127.000100000" in pane.drone_position.text()
    assert "MSL 105.000" in pane.drone_position.text()
    assert "Down\u00a0-5.000" in pane.drone_position.text()
    pane.snapshot.update(pair_id="b", rows=[solver_row("SQPNP", "r3", 33)])
    pane.render()
    assert "대기" in pane.method_position.text() and "33.000" not in pane.method_position.text()
    pane.snapshot["rows"].append(solver_row("EPNP", "r4", 44))
    pane.render()
    assert "44.000" in pane.method_position.text()
    pane.method_combo.setCurrentIndex(0)
    assert "33.000" in pane.method_position.text()
    pane.coordinate_combo.setCurrentIndex(2)
    assert "미확보" in pane.method_position.text()
    assert "127.000100000" in pane.drone_position.text()
    snapshot["gnss_baseline_center_frd"]["state"] = "STALE"
    pane.render()
    assert "-5.000" not in pane.drone_position.text()
    assert "127.000100000" in pane.drone_position.text()
    snapshot["position"]["age_s"] = 10
    pane.render()
    assert "지연" in pane.drone_position.text() and "127.000100000" not in pane.drone_position.text()
    snapshot["connection_state"] = "DISCONNECTED"
    pane.render()
    assert "DISCONNECTED" in pane.drone_position.text()
    pane.drone_reader = lambda: 1 / 0
    pane.render()
    assert "조회 실패" in pane.drone_position.text()
    pane.view_combo.setCurrentIndex(0)
    assert pane.views.currentWidget() is pane.table
    assert pane.table.selectionModel().selectedRows()[0].row() == 0
    workspace.close()


def test_narrow_focus_shows_wrapped_positions_and_returns_to_table():
    from Workstation.measurement.measurement_comparison import MeasurementComparisonPane

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    snapshot = dict(measurement_id="m", latest_pair_id="a", pair_id="a",
                    rows=[solver_row("EPNP", "r1", 44)])
    drone = dict(connection_state="LIVE", position=dict(
        state="LIVE", age_s=0.1, fix_type=6, latitude_deg=37., longitude_deg=127., altitude_m=105.))
    pane = MeasurementComparisonPane(lambda *_: snapshot, drone_reader=lambda: drone)
    pane.resize(510, 700)
    pane.show()
    pane.view_combo.setCurrentIndex(1)
    for _ in range(6):
        app.processEvents()
    for label in (pane.method_position, pane.drone_position):
        assert label.isVisible() and label.height() >= label.heightForWidth(label.width())
        assert label.parentWidget().rect().contains(label.geometry())
    pane.view_combo.setCurrentIndex(0)
    assert pane.table.isVisible() and not pane.drone_position.isVisible()
    pane.close()
