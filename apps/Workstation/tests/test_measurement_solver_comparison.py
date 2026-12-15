"""Solver rows remain distinct without applying a pose or converting coordinates."""
from PyQt5 import QtWidgets

from Workstation.measurement.measurement_comparison import MeasurementComparisonPane


def solver_row(solver, run, value, *, config="config-a", nested=False):
    identity = {
        "solver_id": solver, "solver_config_id": config, "solver_run_id": run,
    }
    return {
        "method_id": "drone_rtk_multiview", "status": "VALID",
        **({} if nested else identity),
        "outcome": {**(identity if nested else {}), "result": {"range_m": value}},
    }


def pane_for(rows):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    pane = MeasurementComparisonPane(lambda *_: {})
    pane.snapshot = {"measurement_id": "m1", "pair_id": "p1", "rows": rows}
    pane.render()
    return app, pane


def test_solver_rows_selection_and_details_survive_refresh():
    rows = [solver_row("SQPNP", "r1", 11), solver_row("EPNP", "r2", 22)]
    app, pane = pane_for(rows)
    assert pane.model.rowCount() == 2
    assert [pane.model.item(i, 9).text() for i in range(2)] == ["SQPNP", "EPNP"]
    assert [pane.model.item(i, 3).text() for i in range(2)] == ["11.000", "22.000"]
    pane.table.selectRow(1)
    assert '"solver_run_id": "r2"' in pane.details.toPlainText()
    pane.snapshot["rows"] = list(reversed(rows))
    pane.render()
    assert pane._selected_result == ("drone_rtk_multiview", "EPNP", "config-a", "r2")
    assert pane.table.selectionModel().selectedRows()[0].row() == 1
    assert "range_m=22.000" in pane.details.toPlainText()
    pane.coordinate_combo.setCurrentIndex(1)
    assert "baseline_center_local_level_frd" in pane.frame_label.text()
    assert '"solver_run_id": "r2"' in pane.details.toPlainText()
    pane.close()


def test_same_solver_different_configuration_and_run_are_distinct():
    app, pane = pane_for([
        solver_row("SQPNP", "r1", 11),
        solver_row("SQPNP", "r2", 22, config="config-b", nested=True),
        solver_row("SQPNP", "r3", 33),
    ])
    assert pane.model.rowCount() == 3
    pane.table.selectRow(1)
    assert '"solver_config_id": "config-b"' in pane.details.toPlainText()
    pane.snapshot.update(pair_id="p2", rows=[solver_row("SQPNP", "r4", 44)])
    pane.render()
    assert pane.model.rowCount() == 1
    assert '"solver_run_id": "r4"' in pane.details.toPlainText()
    pane.close()


def test_legacy_method_and_solver_rows_coexist_without_claiming_legacy_solver():
    app, pane = pane_for([
        {"method_id": "drone_rtk_multiview", "status": "BLOCKED", "reason": "legacy input absent"},
        solver_row("SQPNP", "r1", 11),
    ])
    assert pane.model.rowCount() == 2
    assert pane.model.item(0, 9).text() == "legacy_unspecified"
    assert pane.model.item(0, 3).text() == "—"
    assert "legacy input absent" in pane.details.toPlainText()
    pane.close()
