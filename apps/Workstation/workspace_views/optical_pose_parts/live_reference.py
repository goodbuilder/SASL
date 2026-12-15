"""Read-only all-source relative R,t comparison; no candidate application.

R maps left optical RDF to right optical RDF; t is right-camera RDF metres.
Relative R/P/Y values are supplied by the owner in virtual FRD degrees.
Live monotonic and frozen/profile UTC ages are never mixed.
"""
from __future__ import annotations

import json
import copy
import math
import time
from collections.abc import Mapping
from PyQt5 import QtCore, QtWidgets
from .layouts import load_component_form


_BLANK_STATES = {"WAITING", "PENDING", "QUEUED", "RUNNING", "FAILED", "COMMIT_FAILED", "CANCELLED", "ABORTED", "NOT_COMPUTED", "INPUT_MISSING", "CONDITION_MISMATCH", "DEGENERATE", "START_FAILED", "N/A"}


def _source_group(row):
    # The backend has two query owners: live telemetry and frozen evidence.
    # PROFILE/NONE are value roles of the frozen owner, not query owners.
    return "LIVE" if row.get("value_source", "LIVE") == "LIVE" else "FROZEN"


def _vector(value, size, name):
    if value is not None and (not isinstance(value, (tuple, list)) or len(value) != size
                              or any(isinstance(v, bool) or not math.isfinite(float(v)) for v in value)):
        raise ValueError("invalid " + name)


class LiveRelativePose(QtCore.QObject):
    placement_restored = QtCore.pyqtSignal()

    def __init__(self, methods, parent=None):
        super().__init__(parent)
        self._methods = tuple(methods)
        load_component_form("optical_pose_live_reference.ui", self, "live_reference")
        self._live_rt_rows = {}
        self._row_order = []
        self._selected_row_id = ""
        self._catalog_mode = False
        self._full_error = ""
        self._method_filter_signature = None
        self._setup_mode = False
        self._expanded_dialog = None
        self._expanded_placement = None
        self._expanded_scroll = (0, 0)
        self.live_rt_method_filter.currentIndexChanged.connect(self._render)
        self.live_rt_computed_only.toggled.connect(self._render)
        self.live_rt_matrix_toggle.toggled.connect(self._set_matrix_mode)
        self.live_rt_details_toggle.toggled.connect(self._toggle_details)
        self.live_rt_expand_button.clicked.connect(self._toggle_expanded)
        self.live_rt_table.itemSelectionChanged.connect(self._selection_changed)
        self.live_rt_details.hide()
        header = self.live_rt_table.horizontalHeader()
        for visual, logical in enumerate((0, 5, 6, 3, 7, 8, 9, 10, 11, 12, 1, 2, 4)):
            header.moveSection(header.visualIndex(logical), visual)
        self.live_rt_table.verticalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Fixed)
        self._set_matrix_mode(False)
        self.set_live_rt_snapshot({"rows": []})
        self.destroyed.connect(self.live_rt_group.deleteLater)

    def set_setup_mode(self, enabled: bool) -> None:
        self._setup_mode = bool(enabled)
        height = 196 if self._setup_mode else 320
        if self.is_expanded:
            self.live_rt_table.setMinimumHeight(196)
            self.live_rt_table.setMaximumHeight(16777215)
            return
        self.live_rt_table.setMinimumHeight(height)
        self.live_rt_table.setMaximumHeight(height)

    @property
    def is_expanded(self) -> bool:
        return self._expanded_dialog is not None

    def _toggle_expanded(self):
        if self.is_expanded:
            self.close_expanded()
            return
        group = self.live_rt_group
        parent = group.parentWidget()
        layout = parent.layout() if parent is not None else None
        index = layout.indexOf(group) if layout is not None else -1
        stretch = layout.stretch(index) if isinstance(layout, QtWidgets.QBoxLayout) and index >= 0 else 0
        self._expanded_placement = (parent, layout, index, stretch)
        self._expanded_scroll = (self.live_rt_table.verticalScrollBar().value(), self.live_rt_table.horizontalScrollBar().value())
        window = group.window()
        dialog = QtWidgets.QDialog(window if window is not group else None)
        dialog.setWindowTitle("R,t · 전체 비교")
        dialog.setWindowFlags(QtCore.Qt.Dialog | QtCore.Qt.WindowTitleHint | QtCore.Qt.WindowSystemMenuHint
                              | QtCore.Qt.WindowMinMaxButtonsHint | QtCore.Qt.WindowCloseButtonHint)
        dialog.setWindowModality(QtCore.Qt.NonModal)
        dialog_layout = QtWidgets.QVBoxLayout(dialog)
        dialog_layout.setContentsMargins(6, 6, 6, 6)
        if layout is not None:
            layout.removeWidget(group)
        dialog_layout.addWidget(group)
        self._expanded_dialog = dialog
        self.live_rt_expand_button.setText("기본 화면으로")
        self.set_setup_mode(self._setup_mode)
        dialog.finished.connect(self._restore_expanded)
        dialog.showMaximized()

    def close_expanded(self) -> None:
        if self._expanded_dialog is not None:
            self._expanded_dialog.close()

    def _restore_expanded(self, _result=0):
        dialog = self._expanded_dialog
        if dialog is None:
            return
        group = self.live_rt_group
        parent, layout, index, stretch = self._expanded_placement
        dialog.layout().removeWidget(group)
        group.setParent(parent)
        if isinstance(layout, QtWidgets.QBoxLayout) and index >= 0:
            layout.insertWidget(index, group, stretch)
        elif layout is not None:
            layout.addWidget(group)
        self._expanded_dialog = None
        self._expanded_placement = None
        self.live_rt_expand_button.setText("크게 보기")
        self.set_setup_mode(self._setup_mode)
        group.show()
        if layout is not None:
            layout.activate()
        self.live_rt_table.verticalScrollBar().setValue(self._expanded_scroll[0])
        self.live_rt_table.horizontalScrollBar().setValue(self._expanded_scroll[1])
        dialog.deleteLater()
        self.placement_restored.emit()

    def _set_matrix_mode(self, enabled):
        for column in (1, 2):
            self.live_rt_table.setColumnHidden(column, not enabled)
        for column in range(7, 13):
            self.live_rt_table.setColumnHidden(column, bool(enabled))
        height = 72 if enabled else 28
        self.live_rt_table.verticalHeader().setDefaultSectionSize(height)
        for row in range(self.live_rt_table.rowCount()):
            self.live_rt_table.setRowHeight(row, height)

    def _toggle_details(self, expanded):
        self.live_rt_details.setVisible(bool(expanded))
        self.live_rt_details_toggle.setArrowType(QtCore.Qt.DownArrow if expanded else QtCore.Qt.RightArrow)
        self._render_details()

    def set_live_rt_snapshot(self, snapshot: Mapping[str, object], *, error: str = "") -> None:
        """Transactionally accept rows; source failures retain only their old data."""
        if not error:
            rows = snapshot.get("rows")
            if not isinstance(rows, (tuple, list)):
                raise ValueError("live R,t snapshot rows missing")
            errors = snapshot.get("source_errors") or {}
            if not isinstance(errors, Mapping):
                raise ValueError("invalid R,t source errors")
            checked = {}
            catalog_mode = self._catalog_mode or any(isinstance(row, Mapping) and row.get("row_id") for row in rows)
            for value in rows:
                if not isinstance(value, Mapping):
                    raise ValueError("invalid live R,t row")
                row = copy.deepcopy(dict(value))
                if _source_group(row) in errors:
                    # The source is explicitly unavailable; its incoming
                    # payload must not prevent independent sources updating.
                    continue
                key = str(row.get("row_id") or row.get("method_id") or "")
                if not key or key in checked:
                    raise ValueError("missing or duplicate R,t row identity")
                rotation = row.get("rotation_right_from_left_rdf")
                if rotation is not None:
                    if not isinstance(rotation, (tuple, list)) or len(rotation) != 3:
                        raise ValueError("invalid live R matrix")
                    for line in rotation:
                        if line is None:
                            raise ValueError("invalid live R matrix")
                        _vector(line, 3, "live R matrix")
                for field in ("translation_right_from_left_rdf_m", "right_origin_in_left_rdf_m", "relative_rpy_deg"):
                    _vector(row.get(field), 3, field)
                for field in ("oldest_sample_s", "created_utc_ns"):
                    stamp = row.get(field)
                    if stamp is not None and (isinstance(stamp, bool) or not math.isfinite(float(stamp))):
                        raise ValueError("invalid R,t timestamp")
                row.setdefault("value_source", "LIVE")
                row["row_id"] = key
                if _source_group(row) not in errors:
                    checked[key] = row
            for key, previous in self._live_rt_rows.items():
                source = _source_group(previous)
                if source in errors:
                    retained = dict(previous)
                    if str(previous.get("state") or "").upper() in _BLANK_STATES:
                        for field in ("rotation_right_from_left_rdf", "translation_right_from_left_rdf_m", "right_origin_in_left_rdf_m", "relative_rpy_deg"):
                            retained[field] = None
                    checked[key] = {**retained, "state": "ERROR", "reason": str(errors[source])}
            if not catalog_mode:
                for method, label in self._methods:
                    checked.setdefault(method, {"row_id": method, "method_id": method, "label": label, "value_source": "LIVE", "state": "WAITING"})
            self._catalog_mode = catalog_mode
            self._live_rt_rows = checked
            self._row_order = [key for key in self._row_order if key in checked]
            self._row_order.extend(key for key in checked if key not in self._row_order)
            self._refresh_filter()
        self._full_error = str(error)
        self._render()

    def _refresh_filter(self):
        methods = {}
        for row in self._live_rt_rows.values():
            method = str(row.get("method_id") or "")
            methods.setdefault(method, str(row.get("label") or dict(self._methods).get(method, method)))
        signature = tuple(methods.items())
        if signature == self._method_filter_signature:
            return
        self._method_filter_signature = signature
        selected = self.live_rt_method_filter.currentData()
        blocker = QtCore.QSignalBlocker(self.live_rt_method_filter)
        self.live_rt_method_filter.clear()
        self.live_rt_method_filter.addItem("전체 Method", "")
        for method, label in methods.items():
            self.live_rt_method_filter.addItem(label, method)
        index = self.live_rt_method_filter.findData(selected)
        self.live_rt_method_filter.setCurrentIndex(max(0, index))
        del blocker

    @staticmethod
    def _values(row):
        if str(row.get("state") or "").upper() in _BLANK_STATES:
            return None, None, None
        return row.get("rotation_right_from_left_rdf"), row.get("translation_right_from_left_rdf_m"), row.get("relative_rpy_deg")

    @staticmethod
    def _age(row):
        timestamp = row.get("oldest_sample_s")
        if row.get("value_source", "LIVE") == "LIVE" and isinstance(timestamp, (int, float)):
            return max(0., time.monotonic() - timestamp)
        created = row.get("created_utc_ns")
        if row.get("value_source") != "LIVE" and isinstance(created, (int, float)):
            return max(0., (time.time_ns() - created) / 1.e9)
        return None

    def _render(self, *_args):
        table = self.live_rt_table
        vertical, horizontal = table.verticalScrollBar().value(), table.horizontalScrollBar().value()
        selected_method = self.live_rt_method_filter.currentData() or ""
        visible = []
        for key in self._row_order:
            row = self._live_rt_rows[key]
            rotation, translation, _ = self._values(row)
            visible.append(not (selected_method and row.get("method_id") != selected_method)
                           and not (self.live_rt_computed_only.isChecked() and (rotation is None or translation is None)))
        blocker = QtCore.QSignalBlocker(table)
        if table.rowCount() != len(self._row_order):
            table.setRowCount(len(self._row_order))
        now_labels = dict(self._methods)
        label_configs = {}
        for row in self._live_rt_rows.values():
            label = str(row.get("solver_label") or row.get("solver_id") or "—")
            config = str(row.get("solver_config_id") or "")
            if config:
                label_configs.setdefault((row.get("method_id"), label), set()).add(config)
        for index, key in enumerate(self._row_order):
            row = self._live_rt_rows[key]
            rotation, translation, relative = self._values(row)
            r_text = "--" if rotation is None else "\n".join("[" + ", ".join(f"{float(v):+.5f}" for v in line) + "]" for line in rotation)
            t_text = "--" if translation is None else "\n".join(f"{axis} {float(v):+.6f}" for axis, v in zip(("R", "D", "F"), translation))
            state = "ERROR" if self._full_error else str(row.get("state", "WAITING"))
            age = self._age(row)
            label = str(row.get("label") or now_labels.get(row.get("method_id"), row.get("method_id", "")))
            solver_label = str(row.get("solver_label") or row.get("solver_id") or "—")
            configurations = label_configs.get((row.get("method_id"), solver_label), set())
            config_id = str(row.get("solver_config_id") or "")
            if len(configurations) > 1 and config_id:
                short = config_id[:12]
                if sum(config.startswith(short) for config in configurations) > 1:
                    short = config_id
                solver_label += " · " + short
            cells = (label, r_text, t_text, state, "--" if age is None else f"{age:.2f}",
                     solver_label, str(row.get("value_source") or "NONE"),
                     *("--" if relative is None else f"{float(v):+.3f}" for v in (relative or (None,) * 3)),
                     *("--" if translation is None else f"{float(v):+.6f}" for v in (translation or (None,) * 3)))
            tooltip = str(self._full_error or row.get("reason") or "") + f"\nR:\n{r_text}\nt [R,D,F] m:\n{t_text}"
            tooltip += f"\nAge basis: {row.get('age_basis') or ('live monotonic' if row.get('value_source') == 'LIVE' else 'created UTC')}"
            tooltip += f"\nP1/P2 attitude, GNSS ages: {row.get('input_ages_s', '--')} s"
            tooltip += f"\nSolver config: {config_id or '—'}"
            tooltip += f"\nSolver run: {row.get('solver_run_id') or '—'}"
            if row.get("yaw_selection"):
                yaw = row["yaw_selection"]
                tooltip += f"\nYaw={yaw.get('selected_yaw_deg')} deg; Reverse={yaw.get('reverse')}"
            for column, text in enumerate(cells):
                item = table.item(index, column)
                if item is None:
                    item = QtWidgets.QTableWidgetItem()
                    table.setItem(index, column, item)
                if item.text() != text:
                    item.setText(text)
                item.setToolTip(tooltip)
                item.setData(QtCore.Qt.UserRole, key)
                if column in (4, 7, 8, 9, 10, 11, 12):
                    item.setTextAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
            table.setRowHidden(index, not visible[index])
            table.setRowHeight(index, 72 if self.live_rt_matrix_toggle.isChecked() else 28)
        if self._selected_row_id not in self._row_order:
            self._selected_row_id = ""
            table.clearSelection()
        if self._selected_row_id:
            index = self._row_order.index(self._selected_row_id)
            if visible[index]:
                table.setCurrentCell(index, 0)
            else:
                table.clearSelection()
        table.verticalScrollBar().setValue(vertical)
        table.horizontalScrollBar().setValue(horizontal)
        del blocker
        self._render_details()

    def _selection_changed(self):
        rows = self.live_rt_table.selectionModel().selectedRows()
        if rows:
            item = self.live_rt_table.item(rows[0].row(), 0)
            self._selected_row_id = str(item.data(QtCore.Qt.UserRole) or "")
        self._render_details()

    def _render_details(self):
        row = self._live_rt_rows.get(self._selected_row_id)
        if row is None:
            text = "행을 선택하면 전체 R,t와 설정·식별자·경고·관측 DOF를 확인할 수 있습니다."
        else:
            detail = dict(row)
            if str(row.get("state") or "").upper() in _BLANK_STATES:
                for name in ("rotation_right_from_left_rdf", "translation_right_from_left_rdf_m", "right_origin_in_left_rdf_m", "relative_rpy_deg"):
                    detail[name] = None
            detail["coordinate_contract"] = "X_right_RDF = R_right_from_left_RDF * X_left_RDF + t_right_RDF; t metres; R/P/Y right virtual FRD relative to left virtual FRD degrees"
            if self._full_error:
                detail.update(state="ERROR", query_error=self._full_error)
            text = json.dumps(detail, ensure_ascii=False, indent=2, default=str)
        if text != self.live_rt_details.toPlainText():
            scroll = self.live_rt_details.verticalScrollBar().value()
            self.live_rt_details.setPlainText(text)
            self.live_rt_details.verticalScrollBar().setValue(scroll)
