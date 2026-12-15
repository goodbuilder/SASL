"""Explicit representative selection never fires during snapshot refresh."""
from PyQt5 import QtWidgets

from Workstation.application.status_model import StatusModel
from Workstation.workspace_views.measurement import MeasurementWorkspace
from Workstation.tests.test_measurement_fill_policy_ui import _Backend
from Workstation.tests.test_measurement_record_solver_identity import setup_record


class Backend(_Backend):
    def __init__(self):
        super().__init__()
        self.solver_calls = []
        method = self.snapshot["ready_methods"][0]
        self.snapshot["solver_methods"] = [
            {**method, "solver_id": "TLS", "solver_config_id": "tls"},
            {**method, "solver_id": "RANSAC", "solver_config_id": "ransac"},
            {**method, "solver_id": "Spherical", "solver_config_id": "sphere", "ready": False, "reasons": ["height missing"]},
            {**method, "method_id": "terrain_pnp", "solver_id": "SQPNP", "solver_config_id": "sqp"},
        ]
        self.snapshot["selected_solver_id"] = "TLS"
        self.snapshot["selected_solver_config_id"] = "tls"

    def select_measurement_solver(self, payload):
        self.solver_calls.append(dict(payload))
        self.snapshot.update(selected_solver_id=payload["solver_id"], selected_solver_config_id=payload["solver_config_id"])
        return self.snapshot


def test_solver_combo_filters_variants_blocks_unready_and_emits_explicit_selection():
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    backend = Backend()
    workspace = MeasurementWorkspace(backend, StatusModel())
    workspace._refresh_measurement_methods()
    combo = workspace.measurement_solver_combo
    assert combo.count() == 3
    assert combo.currentData() == "tls"
    assert not combo.model().item(2).isEnabled()
    assert combo.itemData(2, 3) == "height missing"
    assert backend.solver_calls == []
    original_item = combo.model().item(1)
    workspace._refresh_measurement_methods()
    assert combo.model().item(1) is original_item
    combo.setCurrentIndex(1)
    assert backend.solver_calls == [{"method_id": "horizon_hybrid", "solver_id": "RANSAC", "solver_config_id": "ransac"}]
    workspace._refresh_measurement_methods()
    assert combo.currentData() == "ransac"
    assert len(backend.solver_calls) == 1
    workspace.deleteLater()


def test_ambiguous_solver_choice_requires_operator_and_legacy_is_disabled():
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    backend = Backend()
    backend.snapshot.update(selected_solver_id="", selected_solver_config_id="")
    backend.snapshot["ready_methods"] *= 2
    workspace = MeasurementWorkspace(backend, StatusModel())
    workspace._refresh_measurement_methods()
    assert workspace.measurement_method_combo.count() == 1
    assert workspace.measurement_solver_combo.currentData() is None
    assert backend.solver_calls == []
    backend.snapshot.pop("solver_methods")
    workspace._refresh_measurement_methods()
    assert not workspace.measurement_solver_combo.isEnabled()
    assert backend.solver_calls == []
    workspace.deleteLater()


def test_record_representative_selection_journal_and_validation():
    record, *_ = setup_record()
    entries = []
    record._journal_sink = lambda entry: entries.append(entry) or True
    record.set_selected_solver(method_id="horizon_hybrid", solver_id="TLS", solver_config_id="tls")
    assert (record.selected_method_id, record.selected_solver_id, record.selected_solver_config_id) == ("horizon_hybrid", "TLS", "tls")
    record.set_selected_solver(method_id="horizon_hybrid", solver_id="TLS", solver_config_id="tls")
    assert len(entries) == 1
    assert entries[0]["kind"] == "solver_selection"
    assert entries[0]["payload"]["solver_config_id"] == "tls"
    record.set_selected_solver(method_id="horizon_hybrid", solver_id="", solver_config_id="")
    assert record.selected_solver_id == ""
