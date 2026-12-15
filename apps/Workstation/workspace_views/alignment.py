"""Alignment workspace composing optical pose and baseline setup panes."""

from __future__ import annotations

from typing import Callable, Mapping
from PyQt5 import QtCore, QtWidgets
from Workstation.ui.designer import load_form
from Workstation.application.status_model import RuntimeStatus, StatusModel
from .optical_pose import OpticalPosePane


class AlignmentWorkspace(QtWidgets.QWidget):
    """Post-Devices workspace for measuring and comparing camera R,t."""

    inspection_requested = QtCore.pyqtSignal(object)
    optical_pose_command_requested = QtCore.pyqtSignal(str, object)
    open_measurement_requested = QtCore.pyqtSignal()
    inspection_clear_requested = QtCore.pyqtSignal(str)

    def __init__(
        self,
        backend: object,
        status_model: StatusModel,
        open_advanced: Callable[[], None],
        invoke_command: Callable[[str], bool] | None = None,
        parent: QtWidgets.QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.backend = backend
        self.status_model = status_model
        self._initial_optical_snapshot_loaded = False
        self._initial_optical_snapshot_error = False
        # This page is hosted by a horizontally non-scrolling QScrollArea.
        # Wide method tabs and evidence tables have a large size hint, but
        # that hint must not keep the page wider than the central viewport
        # when the Inspector dock opens.
        self.setMinimumWidth(0)
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored,
            QtWidgets.QSizePolicy.Expanding,
        )
        load_form("alignment.ui", self)

        # Alignment owns R,t evidence only. Device connection, Survey-in, and
        # their command surfaces stay in Devices; this page compares geometry
        # candidates below.
        self.operation_tabs = self._build_operation_tabs(invoke_command)
        # The Alignment page itself lives in the workspace host's outer scroll
        # area.  Common readiness/frozen evidence stays above the promoted
        # method tabs owned by OpticalPosePane.
        self.optical_pose_pane.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored,
            QtWidgets.QSizePolicy.Expanding,
        )
        self.workspaceLayout.replaceWidget(self.opticalPoseHost, self.optical_pose_pane)
        self.opticalPoseHost.hide()
        self.opticalPoseHost.deleteLater()
    def _build_operation_tabs(
        self,
        _invoke_command: Callable[[str], bool] | None = None,
    ) -> QtWidgets.QTabWidget:
        self.operation_buttons: dict[str, QtWidgets.QPushButton] = {}
        self.optical_pose_pane = OpticalPosePane()
        operation_tabs = self.optical_pose_pane.method_tabs
        operation_tabs.tabBar().moveTab(1, 0)
        mountain_page = operation_tabs.widget(0)
        from Workstation.ui.baseline_yaw90_pane import BaselineYaw90Pane

        self.baseline_yaw90_pane = BaselineYaw90Pane(self.backend, _invoke_command)
        self.baseline_yaw90_pane.inspection_requested.connect(self.inspection_requested.emit)
        self.baseline_yaw90_pane.open_measurement.connect(self.open_measurement_requested.emit)
        self.baseline_yaw90_index = operation_tabs.insertTab(0, self.baseline_yaw90_pane, "Baseline Yaw90")
        operation_tabs.setCurrentWidget(mountain_page)
        self._last_setup_tab = False
        self._optical_scroll_position = 0
        operation_tabs.currentChanged.connect(self._setup_tab_changed)
        self.optical_pose_pane.command_requested.connect(
            self.optical_pose_command_requested.emit
        )
        self.operation_buttons.update(self.optical_pose_pane.solver_buttons)
        self.operation_buttons["alignment.pose.apply_candidate"] = (
            self.optical_pose_pane.apply_button
        )
        self.operation_buttons["alignment.pose.revert"] = (
            self.optical_pose_pane.revert_button
        )
        self.operation_buttons["alignment.pose.reset"] = (
            self.optical_pose_pane.reset_button
        )
        self.optical_pose_scroll = None
        return operation_tabs

    def _setup_tab_changed(self, index: int) -> None:
        setup = index == self.baseline_yaw90_index
        if self._last_setup_tab and not setup:
            self.inspection_clear_requested.emit("baseline_yaw90")
        parent = self.parentWidget()
        while parent is not None and not isinstance(parent, QtWidgets.QScrollArea):
            parent = parent.parentWidget()
        if parent is not None:
            scrollbar = parent.verticalScrollBar()
            if setup and not self._last_setup_tab:
                scrollbar.setValue(0)
        self._last_setup_tab = setup
        if setup:
            self.baseline_yaw90_pane.refresh(self.status_model.snapshot())

    def open_baseline_yaw90(self) -> None:
        self.operation_tabs.setCurrentIndex(self.baseline_yaw90_index)

    def refresh(self, snapshot: dict[str, RuntimeStatus]) -> None:
        # The catalog is independent of capture/calibration readiness. Load
        # it when Alignment first becomes visible, rather than requiring a
        # successful Solve/Capture command to populate the solver controls.
        # Later command results own updates; don't rebuild selection on each
        # live-reference status tick or copy native images for this read.
        if not self._initial_optical_snapshot_loaded:
            reader = getattr(self.backend, "optical_pose_snapshot", None)
            if callable(reader):
                try:
                    optical = reader(include_frames=False)
                    if not isinstance(optical, Mapping):
                        raise TypeError("optical pose snapshot must be a mapping")
                    self.optical_pose_pane.apply_snapshot(optical)
                except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
                    self._initial_optical_snapshot_error = True
                    self.optical_pose_pane.set_solver_batch_error("초기 Solver 목록 읽기 실패: " + str(exc))
                else:
                    self._initial_optical_snapshot_loaded = True
                    if self._initial_optical_snapshot_error:
                        self.optical_pose_pane.set_solver_batch_error("")
                        self._initial_optical_snapshot_error = False
        if self.operation_tabs.currentIndex() == self.baseline_yaw90_index:
            self.baseline_yaw90_pane.refresh(snapshot)
        self.refresh_rt_comparison()

    def refresh_rt_comparison(self) -> None:
        """Update only R,t when its expanded view is visible over another page."""
        try:
            reader = getattr(self.backend, "alignment_rt_comparison_snapshot", None)
            if not callable(reader):
                reader = getattr(self.backend, "alignment_live_rt_snapshot", None)
            if callable(reader):
                live = reader()
            else:
                from Workstation.controllers.alignment_rt_controller import alignment_live_rt_snapshot
                live = alignment_live_rt_snapshot(getattr(self.backend, "panel", self.backend))
            self.optical_pose_pane.set_live_rt_snapshot(live)
        except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
            self.optical_pose_pane.set_live_rt_snapshot({}, error=str(exc))

    def select_tab_for_context(self, _context_id: str) -> None:
        """Alignment has one promoted method surface; preserve its local tab."""

        return
