"""Read-only all-source table keeps pose frames, row identity and source ages."""
from PyQt5 import QtCore, QtWidgets
import pytest

from Workstation.workspace_views.optical_pose_parts.live_reference import LiveRelativePose


METHODS = (("pixhawk_rtk_live", "Attitude + GNSS"), ("pixhawk_rp_gps_baseline_yaw", "Baseline yaw"))


def row(identity, source="FROZEN", method="terrain_pnp", *, state="SUCCEEDED"):
    return {"row_id": identity, "method_id": method, "label": method, "solver_id": "SQPNP",
            "solver_label": "SQPNP / LM", "solver_config_id": "config-" + identity,
            "value_source": source, "state": state,
            "rotation_right_from_left_rdf": ((1., 0., 0.), (0., 1., 0.), (0., 0., 1.)),
            "translation_right_from_left_rdf_m": (-2., 3., -4.),
            "relative_rpy_deg": (1.25, -2.5, 179.5),
            "created_utc_ns": 10_000_000_000, "oldest_sample_s": 98.,
            "age_basis": "created_utc" if source != "LIVE" else "sample_monotonic",
            "warnings": ["left pose includes frozen prior"],
            "observability_by_side": {"left": {"yaw_deg": False}, "right": {"yaw_deg": True}},
            "solver_settings": {"refinement": "LM"}, "candidate_id": identity}


def component(monkeypatch):
    from Workstation.workspace_views.optical_pose_parts import live_reference
    monkeypatch.setattr(live_reference.time, "monotonic", lambda: 100.)
    monkeypatch.setattr(live_reference.time, "time_ns", lambda: 15_000_000_000)
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    host = QtWidgets.QWidget()
    view = LiveRelativePose(METHODS, host)
    layout = QtWidgets.QVBoxLayout(host)
    layout.addWidget(view.live_rt_group)
    return app, host, view


def test_compact_matrix_filter_details_and_frame_labels(monkeypatch, tmp_path):
    app, host, view = component(monkeypatch)
    rows = [row("live", "LIVE", "pixhawk_rtk_live"), row("frozen"), row("failed", state="FAILED")]
    view.set_live_rt_snapshot({"rows": rows})
    table = view.live_rt_table
    assert table.rowCount() == 3 and table.columnCount() == 13
    assert [table.horizontalHeader().logicalIndex(i) for i in range(4)] == [0, 5, 6, 3]
    assert table.isColumnHidden(1) and table.isColumnHidden(2)
    assert table.rowHeight(0) == 28
    assert table.item(0, 4).text() == "2.00"  # live monotonic age
    assert table.item(1, 4).text() == "5.00"  # frozen UTC age
    assert table.item(1, 7).text() == "+1.250"
    assert [table.item(1, col).text() for col in (10, 11, 12)] == ["-2.000000", "+3.000000", "-4.000000"]
    assert all(table.item(2, col).text() == "--" for col in (1, 2, 7, 8, 9, 10, 11, 12))
    table.selectRow(2)
    assert '"translation_right_from_left_rdf_m": null' in view.live_rt_details.toPlainText()
    table.selectRow(1)
    view.live_rt_details_toggle.setChecked(True)
    assert '"refinement": "LM"' in view.live_rt_details.toPlainText()
    assert "frozen prior" in view.live_rt_details.toPlainText()
    assert "t_right_RDF" in view.live_rt_details.toPlainText()
    view.live_rt_matrix_toggle.setChecked(True)
    assert not table.isColumnHidden(1) and table.isColumnHidden(7)
    assert table.rowHeight(1) == 72
    assert table.item(1, 2).text() == "R -2.000000\nD +3.000000\nF -4.000000"
    view.live_rt_computed_only.setChecked(True)
    assert table.isRowHidden(2) and not table.isRowHidden(1)
    view.live_rt_method_filter.setCurrentIndex(view.live_rt_method_filter.findData("terrain_pnp"))
    assert table.isRowHidden(0)
    view.live_rt_computed_only.setChecked(False)
    assert not table.isRowHidden(2)
    view.live_rt_matrix_toggle.setChecked(False)
    host.resize(1500, 660)
    host.show()
    app.processEvents()
    assert host.grab().save(str(tmp_path / "all-relative-pose.png"))
    view.set_setup_mode(True)
    assert table.minimumHeight() == table.maximumHeight() == 196
    view.set_setup_mode(False)
    assert table.minimumHeight() == table.maximumHeight() == 320
    host.close()


def test_partial_source_failure_retains_only_failed_source_and_stable_selection(monkeypatch):
    app, host, view = component(monkeypatch)
    view.set_live_rt_snapshot({"rows": [row("live", "LIVE"), row("frozen")]})
    table = view.live_rt_table
    table.selectRow(1)
    chosen = table.item(1, 0)
    updated = row("live", "LIVE")
    updated["translation_right_from_left_rdf_m"] = (11., 12., 13.)
    invalid_frozen = {**row("frozen"), "rotation_right_from_left_rdf": [[float("nan")]]}
    view.set_live_rt_snapshot({"rows": [updated, invalid_frozen], "source_errors": {"FROZEN": "frozen query failed"}})
    assert table.item(0, 10).text() == "+11.000000"
    assert table.item(1, 10).text() == "-2.000000"
    assert table.item(1, 3).text() == "ERROR"
    assert "frozen query failed" in table.item(1, 0).toolTip()
    assert view._selected_row_id == "frozen"
    assert table.item(1, 0) is chosen
    view.set_live_rt_snapshot({"rows": [row("frozen"), updated]})
    assert table.item(1, 3).text() == "SUCCEEDED"
    assert view._selected_row_id == "frozen"
    view.set_live_rt_snapshot({}, error="full query failed")
    assert table.item(0, 10).text() == "+11.000000"
    assert all(table.item(i, 3).text() == "ERROR" for i in range(2))
    host.close()


def test_validation_transaction_and_legacy_fallback(monkeypatch):
    app, host, view = component(monkeypatch)
    assert view.live_rt_table.rowCount() == 2
    old = row("live", "LIVE", METHODS[0][0])
    old.pop("row_id")
    view.set_live_rt_snapshot({"rows": [old]})
    assert view.live_rt_table.item(0, 3).text() == "SUCCEEDED"
    assert view.live_rt_table.item(1, 3).text() == "WAITING"
    bad = row("bad")
    bad["rotation_right_from_left_rdf"] = [None, [0, 1, 0], [0, 0, 1]]
    with pytest.raises(ValueError, match="R matrix"):
        view.set_live_rt_snapshot({"rows": [bad]})
    assert view.live_rt_table.item(0, 2).text().startswith("R -2.")
    host.close()


def test_frozen_query_error_covers_profile_and_none_value_sources(monkeypatch):
    app, host, view = component(monkeypatch)
    rows = [row("live", "LIVE"), row("profile", "PROFILE"), row("none", "NONE", state="NOT_COMPUTED"),
            row("aborted", "FROZEN", state="ABORTED")]
    view.set_live_rt_snapshot({"rows": rows})
    table = view.live_rt_table
    assert all(table.item(index, 10).text() == "--" for index in (2, 3))
    assert table.item(2, 4).text() == "5.00"  # admitted-batch UTC age, not a live sample
    updated = row("live", "LIVE")
    updated["translation_right_from_left_rdf_m"] = (55., 66., 77.)
    view.set_live_rt_snapshot({"rows": [updated], "source_errors": {"FROZEN": "optical owner unavailable"}})
    assert table.rowCount() == 4
    assert table.item(0, 10).text() == "+55.000000"
    assert table.item(1, 10).text() == "-2.000000"
    assert all(table.item(index, 3).text() == "ERROR" for index in (1, 2, 3))
    assert all(table.item(index, 10).text() == "--" for index in (2, 3))
    assert "optical owner unavailable" in table.item(1, 0).toolTip()
    host.close()


def test_solver_labels_distinguish_settings_and_expose_full_configuration(monkeypatch):
    app, host, view = component(monkeypatch)
    first = {**row("a"), "solver_config_id": "123456789012aaaa"}
    second = {**row("b"), "solver_config_id": "123456789012bbbb"}
    view.set_live_rt_snapshot({"rows": [first, second]})
    table = view.live_rt_table
    assert table.item(0, 5).text() != table.item(1, 5).text()
    for index, config in enumerate((first["solver_config_id"], second["solver_config_id"])):
        assert config in table.item(index, 5).toolTip()
        table.selectRow(index)
        assert config in view.live_rt_details.toPlainText()
    assert table.horizontalHeaderItem(7).text() == "Roll (°)"
    assert table.horizontalHeaderItem(8).text() == "Pitch (°)"
    assert table.horizontalHeaderItem(9).text() == "Yaw (°)"
    # Identical names in different Methods need no configuration suffix.
    other_method = {**second, "method_id": "mountain_gnss"}
    view.set_live_rt_snapshot({"rows": [first, other_method]})
    assert all(table.item(i, 5).text() == "SQPNP / LM" for i in (0, 1))
    host.close()


def test_accepted_rows_own_nested_values_during_later_error_retention(monkeypatch):
    app, host, view = component(monkeypatch)
    incoming = row("owned")
    incoming["rotation_right_from_left_rdf"] = [[1., 0., 0.], [0., 1., 0.], [0., 0., 1.]]
    incoming["translation_right_from_left_rdf_m"] = [-2., 3., -4.]
    view.set_live_rt_snapshot({"rows": [incoming]})
    view.live_rt_table.selectRow(0)
    incoming["rotation_right_from_left_rdf"][0][0] = float("nan")
    incoming["translation_right_from_left_rdf_m"][0] = 999.
    incoming["solver_settings"]["refinement"] = "changed"
    incoming["warnings"].append("caller mutation")
    view.set_live_rt_snapshot({}, error="query failed after caller changed payload")
    table = view.live_rt_table
    assert table.item(0, 1).text().startswith("[+1.00000")
    assert table.item(0, 10).text() == "-2.000000"
    assert '"refinement": "LM"' in view.live_rt_details.toPlainText()
    assert "caller mutation" not in view.live_rt_details.toPlainText()
    assert "NaN" not in view.live_rt_details.toPlainText()
    host.close()


def test_expand_reuses_view_and_restores_filter_selection_and_setup_policy(monkeypatch):
    app,host,view=component(monkeypatch)
    host.resize(1280,900);host.show()
    before=QtWidgets.QLabel('before',host);host.layout().insertWidget(0,before)
    data=[row(str(i)) for i in range(24)]
    view.set_live_rt_snapshot({'rows':data})
    table=view.live_rt_table
    table.selectRow(3);view.live_rt_computed_only.setChecked(True)
    view.live_rt_matrix_toggle.setChecked(True)
    selected=table.item(3,5)
    restored=[];view.placement_restored.connect(lambda:restored.append(True))
    try:
        view.live_rt_expand_button.click();app.processEvents()
        assert view.is_expanded and not view._expanded_dialog.isModal()
        assert host.isEnabled()
        assert view.live_rt_table is table and table.item(3,5) is selected
        assert view.live_rt_group.parentWidget() is view._expanded_dialog
        assert host.layout().indexOf(view.live_rt_group)==-1
        assert table.maximumHeight()==16777215
        updated=[dict(value) for value in data]
        updated[3]['translation_right_from_left_rdf_m']=(-8.,7.,6.)
        view.set_live_rt_snapshot({'rows':updated})
        assert table.item(3,10).text()=='-8.000000'
        view.set_setup_mode(True)
        view.close_expanded();app.processEvents()
        assert not view.is_expanded
        assert view.live_rt_group.parentWidget() is host
        assert host.layout().indexOf(view.live_rt_group)==1
        assert table.maximumHeight()==196
        assert table.item(3,5) is selected
        assert table.currentRow()==3
        assert view.live_rt_computed_only.isChecked() and view.live_rt_matrix_toggle.isChecked()
        assert restored==[True]
        view.live_rt_expand_button.click();app.processEvents()
        assert view.is_expanded
        view.live_rt_expand_button.click();app.processEvents()
        assert not view.is_expanded and restored==[True,True]
    finally:
        view.close_expanded();host.close();app.processEvents()
