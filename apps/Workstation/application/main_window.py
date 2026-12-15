from __future__ import annotations
from Workstation.optical_pose.auto_runtime import OpticalAutoSelectionRuntime
from Workstation.optical_pose.solver_runtime import OpticalSolverBatchRuntime
from Workstation.command_bindings.camera import register_camera_primary, register_camera
from Workstation.command_bindings.measurement import register_measurement_primary, register_measurement_alignment
from Workstation.command_bindings.recording import register_recording_primary
from Workstation.command_bindings.devices import register_devices, register_device_resets, register_device_completion
from Workstation.command_bindings.telemetry import register_telemetry
from Workstation.command_bindings.gnss import register_gnss
from Workstation.command_bindings.time_sync import register_time_sync
from Workstation.command_bindings.calibration import register_calibration
from Workstation.command_bindings.settings import register_settings
from Workstation.command_bindings.advanced import register_advanced
from Workstation.command_bindings.navigation import register_navigation
from Workstation.command_bindings.completion import register_completion

import logging
import hashlib
import json
from pathlib import Path

import inspect
import time
from collections.abc import Mapping

from PyQt5 import QtCore, QtGui, QtWidgets
from Workstation.ui.designer import load_form

from Workstation.workstation_core.theme import (
    APP_BG,
    FONT_FAMILY,
    PANEL_ALT_BG,
    PANEL_BORDER,
    TEXT_MAIN,
    TEXT_MUTED,
)

from Workstation.application.standalone_backend import create_standalone_backend
from Workstation.application.command_registry import CommandRegistry, CommandSpec
from Workstation.ui.components import StatusIndicator
from Workstation.ui.inspector import InspectorWidget
from Workstation.ui.navigation import NavigationTree, canonical_context_id
from Workstation.workers.optical_pose_workers import OpticalPoseAutoSelectWorker
from Workstation.ui.settings_workspace import SettingsWorkspace
from Workstation.application.status_model import BackendStatusAdapter, RuntimeStatus
from Workstation.workstation_core.mavlink_liveness import MAVLINK_QUALIFICATION_S
from Workstation.workstation_core.px4_calibration_groups import PX4_CALIBRATION_GROUPS
from Workstation.workspace_views.alignment import AlignmentWorkspace
from Workstation.workspace_views.advanced import AdvancedWorkspace
from Workstation.workspace_views.base_gnss import BaseGnssWorkspace
from Workstation.workspace_views.camera import CameraWorkspace
from Workstation.workspace_views.calibration import CalibrationWorkspace
from Workstation.workspace_views.diagnostics import DiagnosticsContent
from Workstation.workspace_views.recording import DataWorkspace
from Workstation.workspace_views.experiment import ExperimentWorkspace
from Workstation.workspace_views.measurement import MeasurementWorkspace
from Workstation.workspace_views.overview import OverviewWorkspace
from Workstation.workspace_views.pixhawk import PixhawkWorkspace
from Workstation.workspace_views.telemetry import TelemetryWorkspace
from Workstation.workspace_views.time_sync import TimeWorkspace


_NAVIGATION_EDGE_TRIGGER_WIDTH = 5
_NAVIGATION_AUTO_HIDE_DELAY_MS = 400
_NAVIGATION_POINTER_POLL_INTERVAL_MS = 100


def _call_pnp_capture_method(capture_method: object, purpose: str) -> object:
    """Call a PnP HR/OZ capture method, tolerating a legacy zero-arg facade.

    ``capture_method`` is normally ``capture_pnp_hr_photos``/``capture_pnp_oz_photos``,
    which accept a single ``purpose`` argument. A few test/legacy facades
    expose a zero-argument version instead. We inspect the callable's
    signature to decide *before* calling it which form applies, rather than
    calling with ``purpose`` and blindly retrying on any ``TypeError`` --
    the latter would also swallow a ``TypeError`` raised by a real bug
    inside the capture implementation itself and silently retry the
    capture, which for HR risks an unintended second physical capture
    (camera reboot).
    """

    try:
        signature = inspect.signature(capture_method)
    except (TypeError, ValueError):
        signature = None
    if signature is not None:
        try:
            signature.bind(purpose)
        except TypeError:
            try:
                signature.bind()
            except TypeError:
                # Neither call form matches the declared signature (e.g. an
                # unusual facade); fall back to the documented call shape so
                # any resulting error surfaces as a real failure instead of
                # being swallowed.
                pass
            else:
                return capture_method()
    return capture_method(purpose)


class WorkstationMainWindow(QtWidgets.QMainWindow):
    """Industrial engineering shell around the standalone Workstation owner."""

    _optical_pose_auto_thread = property(
        lambda window: window._optical_auto_runtime.worker_thread,
        lambda window, value: setattr(window._optical_auto_runtime, "worker_thread", value),
    )
    _optical_pose_auto_worker = property(
        lambda window: window._optical_auto_runtime.worker,
        lambda window, value: setattr(window._optical_auto_runtime, "worker", value),
    )
    _optical_pose_auto_command_id = property(
        lambda window: window._optical_auto_runtime.command_id,
        lambda window, value: setattr(window._optical_auto_runtime, "command_id", value),
    )

    def __init__(
        self,
        *,
        backend: object | None = None,
        auto_start: bool = False,
        auto_start_pixhawk: bool = False,
        parent: QtWidgets.QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowFlags(
            self.windowFlags()
            | QtCore.Qt.WindowMinimizeButtonHint
            | QtCore.Qt.WindowMaximizeButtonHint
            | QtCore.Qt.WindowCloseButtonHint
        )
        self.backend = backend or create_standalone_backend(
            auto_start=auto_start,
            auto_start_pixhawk=auto_start_pixhawk,
        )
        self.status_adapter = BackendStatusAdapter(self.backend, self)
        self.commands = CommandRegistry(self)
        self._current_context = "overview"
        self._closing = False
        self._navigation_pinned_visible = True
        self._navigation_auto_revealed = False
        self._navigation_auto_visibility_change = False
        self._navigation_visibility_ready = False
        self._navigation_pointer_poll_timer = QtCore.QTimer(self)
        self._navigation_pointer_poll_timer.setInterval(
            _NAVIGATION_POINTER_POLL_INTERVAL_MS
        )
        self._navigation_pointer_poll_timer.timeout.connect(
            self._poll_navigation_edge_reveal
        )
        self._navigation_auto_hide_timer = QtCore.QTimer(self)
        self._navigation_auto_hide_timer.setSingleShot(True)
        self._navigation_auto_hide_timer.setInterval(
            _NAVIGATION_AUTO_HIDE_DELAY_MS
        )
        self._navigation_auto_hide_timer.timeout.connect(
            self._finish_navigation_auto_hide
        )
        self._optical_auto_runtime = OpticalAutoSelectionRuntime(
            self, worker_factory=OpticalPoseAutoSelectWorker,
            completed=self._handle_optical_pose_auto_completed,
            failed=self._handle_optical_pose_auto_failed,
            retired=self._optical_pose_auto_retired,
        )
        self._optical_solver_runtime = OpticalSolverBatchRuntime(
            self, received=self._handle_optical_solver_run,
            failed=self._handle_optical_solver_failed,
            retired=self._optical_solver_retired,
        )
        self._active_solver_batch_id = ""
        self._solver_batch_failure = ""
        self._close_after_optical_pose_auto = False
        self._close_requested_monotonic_s: float | None = None
        self._build_commands()
        self._build_shell()
        self._build_workspaces()
        application = getattr(getattr(self.backend, "panel", None), "application", None)
        if application is not None:
            application.register_optical_auto_runtime(self._optical_auto_runtime)
            application.register_optical_auto_runtime(self._optical_solver_runtime)
        self.inspector.command_requested.connect(self._handle_inspector_command)
        self._apply_style()
        self._ui_settings = QtCore.QSettings("SASL", "StereoWIRIS Workstation")
        self._restore_ui_state()
        self._navigation_pointer_poll_timer.start()
        self.status_adapter.model.changed.connect(self._refresh_from_status)
        self.status_adapter.polled.connect(self._refresh_evidence_from_poll)
        self.commands.accepted.connect(self._show_command_accepted)
        self.commands.failed.connect(self._show_command_error)
        self.status_adapter.start()

    def _build_commands(self) -> None:
        register_camera_primary(self.commands, toggle_camera=self._toggle_camera)
        register_measurement_primary(self.commands, toggle_detection=self._toggle_detection)
        register_recording_primary(self.commands, toggle_recording=self._toggle_recording)
        register_camera(
            self.commands,
            camera_apply_oz_only_image_format=self._camera_apply_oz_only_image_format,
            camera_auto_connect=self._camera_auto_connect,
            camera_check_control=self._camera_check_control,
            camera_check_rtsp=self._camera_check_rtsp,
            camera_discover_host_ip=self._camera_discover_host_ip,
            camera_enable_rtsp=self._camera_enable_rtsp,
            camera_reactivate=self._camera_reactivate,
            camera_refresh_image_format_status=self._camera_refresh_image_format_status,
            camera_save_settings=self._camera_save_settings,
            camera_swap=self._camera_swap,
        )
        register_devices(
            self.commands,
            pixhawk_board_rotation_refresh=self._pixhawk_board_rotation_refresh,
            pixhawk_connect_mavlink=self._pixhawk_connect_mavlink,
            pixhawk_disconnect_mavlink=self._pixhawk_disconnect_mavlink,
            pixhawk_discover_host_ip=self._pixhawk_discover_host_ip,
            pixhawk_discover_mavlink_candidates=self._pixhawk_discover_mavlink_candidates,
            pixhawk_discover_usb=self._pixhawk_discover_usb,
            pixhawk_mag_apply=self._pixhawk_mag_apply,
            pixhawk_mag_refresh=self._pixhawk_mag_refresh,
            pixhawk_recover_eth_mavlink=self._pixhawk_recover_eth_mavlink,
            pixhawk_refresh_parameters=self._pixhawk_refresh_parameters,
            pixhawk_reset_level_calibration=self._pixhawk_reset_level_calibration,
            pixhawk_toggle_mavlink=self._pixhawk_toggle_mavlink,
        )
        register_telemetry(
            self.commands,
            telemetry_apply=self._telemetry_apply,
            telemetry_connect=self._telemetry_connect,
            telemetry_disconnect=self._telemetry_disconnect,
            telemetry_discover_network=self._telemetry_discover_network,
            telemetry_discover_usb=self._telemetry_discover_usb,
            telemetry_save_settings=self._telemetry_save_settings,
            telemetry_use_network_candidate=self._telemetry_use_network_candidate,
        )
        register_gnss(
            self.commands,
            gnss_base_connect=self._gnss_base_connect,
            gnss_base_disconnect=self._gnss_base_disconnect,
            gnss_base_discover=self._gnss_base_discover,
            gnss_ntrip_forget_password=self._gnss_ntrip_forget_password,
            gnss_ntrip_start=self._gnss_ntrip_start,
            gnss_ntrip_stop=self._gnss_ntrip_stop,
            gnss_survey_start=self._gnss_survey_start,
            gnss_survey_stop=self._gnss_survey_stop,
        )
        register_device_resets(
            self.commands, pixhawk_reset_calibration=self._pixhawk_reset_calibration
        )
        register_time_sync(
            self.commands,
            time_apply_settings=self._time_apply_settings,
            time_check_sync=self._time_check_sync,
            time_save_settings=self._time_save_settings,
            time_set_pc=self._time_set_pc,
        )
        register_calibration(
            self.commands,
            calibration_apply_bundle=self._calibration_apply_bundle,
            calibration_capture_images=self._calibration_capture_images,
            calibration_capture_images_wiris_ftp=self._calibration_capture_images_wiris_ftp,
            calibration_capture_images_wiris_ftp_oz=self._calibration_capture_images_wiris_ftp_oz,
            calibration_capture_images_wiris_oz_capture_only=self._calibration_capture_images_wiris_oz_capture_only,
            calibration_load_extrinsics=self._calibration_load_extrinsics,
            calibration_load_intrinsics=self._calibration_load_intrinsics,
            calibration_run_extrinsics=self._calibration_run_extrinsics,
            calibration_run_intrinsic=self._calibration_run_intrinsic,
            calibration_save_extrinsics=self._calibration_save_extrinsics,
            calibration_save_intrinsics=self._calibration_save_intrinsics,
            calibration_sync_images_wiris_oz_ftp=self._calibration_sync_images_wiris_oz_ftp,
            calibration_toggle_auto_capture=self._calibration_toggle_auto_capture,
        )
        register_measurement_alignment(
            self.commands,
            alignment_load_profile=self._alignment_load_profile,
            alignment_save_profile=self._alignment_save_profile,
            alignment_scan_sources=self._alignment_scan_sources,
            alignment_start_sampling=self._alignment_start_sampling,
            alignment_stop_sampling=self._alignment_stop_sampling,
            alignment_swap_pixhawks=self._alignment_swap_pixhawks,
            calibration_apply_setup=self._calibration_apply_setup,
            calibration_save_setup=self._calibration_save_setup,
            measurement_apply_settings=self._measurement_apply_settings,
            measurement_save_settings=self._measurement_save_settings,
        )
        register_settings(
            self.commands,
            settings_apply=self._settings_apply,
            settings_save=self._settings_save,
        )
        register_advanced(
            self.commands,
            advanced_baseline_scan=self._advanced_baseline_scan,
            advanced_media_open_video=self._advanced_media_open_video,
            advanced_preview_refresh=self._advanced_preview_refresh,
            advanced_px4_apply_mag=self._advanced_px4_apply_mag,
            advanced_px4_reboot=self._advanced_px4_reboot,
            advanced_px4_refresh_attitude=self._advanced_px4_refresh_attitude,
            advanced_px4_refresh_mag=self._advanced_px4_refresh_mag,
            advanced_px4_save_mag=self._advanced_px4_save_mag,
            advanced_px4_shell=self._advanced_px4_shell,
            advanced_watch_add_mavlink=self._advanced_watch_add_mavlink,
            advanced_watch_discover_mavlink=self._advanced_watch_discover_mavlink,
            advanced_watch_remove=self._advanced_watch_remove,
            advanced_wiris_send=self._advanced_wiris_send,
            advanced_zoom=self._advanced_zoom,
        )
        register_navigation(self.commands, select_context=self._select_context)
        register_completion(self.commands)
        register_device_completion(self.commands)

    def _build_shell(self) -> None:
        load_form("main_window.ui", self)
        self.navigation_dock = self.navigationDock
        self.inspector_dock = self.inspectorDock
        self.diagnostics_dock = self.diagnosticsDock
        self.workspace_host = self.workspaceHost
        # Designer placeholders are replaced by their existing runtime owners.
        for dock in (self.navigation_dock, self.inspector_dock, self.diagnostics_dock):
            dock.widget().deleteLater()
        self.navigation = NavigationTree(self.navigation_dock)
        self.navigation_dock.setWidget(self.navigation)
        self.navigation_dock.visibilityChanged.connect(
            self._on_navigation_visibility_changed
        )
        self.resizeDocks([self.navigation_dock], [240], QtCore.Qt.Horizontal)

        self.inspector = InspectorWidget(
            self.backend,
            lambda: self._select_context("tasks.advanced"),
        )
        self.inspector_scroll = self._scroll_container(self.inspector, "inspectorScroll", self.inspector_dock)
        self.inspector_dock.setWidget(self.inspector_scroll)
        self.resizeDocks([self.inspector_dock], [310], QtCore.Qt.Horizontal)

        self.diagnostics = DiagnosticsContent(self.backend, self.status_adapter.model, self.diagnostics_dock)
        self.diagnostics_dock.setWidget(self.diagnostics)
        self.resizeDocks([self.diagnostics_dock], [210], QtCore.Qt.Vertical)

        self.navigation.context_changed.connect(self._select_context)

        toolbar = self.primaryToolbar
        toolbar.addAction(self.commands.action("camera.toggle"))
        toolbar.addAction(self.commands.action("detection.toggle"))
        toolbar.addSeparator()
        toolbar.addAction(self.navigation_dock.toggleViewAction())
        toolbar.addAction(self.inspector_dock.toggleViewAction())
        toolbar.addAction(self.diagnostics_dock.toggleViewAction())
        self.toolbar = toolbar

        self._build_menus()
        self.status_widgets: dict[str, StatusIndicator] = {}
        for key, label in (
            ("camera.left", "CAM L"),
            ("camera.right", "CAM R"),
            ("pixhawk.left", "P1"),
            ("pixhawk.right", "P2"),
            ("pixhawk.drone", "Drone"),
            ("gnss", "RTK"),
            ("gnss.ntrip", "NTRIP"),
            ("detection", "DET"),
            ("measurement", "MEAS"),
            ("recording", "REC"),
            ("fps", "FPS"),
        ):
            indicator = StatusIndicator(label, compact=True)
            self.statusBar().addPermanentWidget(indicator)
            self.status_widgets[key] = indicator
        self.statusBar().setSizeGripEnabled(True)

    def _build_menus(self) -> None:
        file_menu = self.fileMenu
        file_menu.addAction("Quit", self.close, "Ctrl+Q")
        view_menu = self.viewMenu
        view_menu.addAction(self.navigation_dock.toggleViewAction())
        view_menu.addAction(self.inspector_dock.toggleViewAction())
        view_menu.addAction(self.diagnostics_dock.toggleViewAction())
        device_menu = self.deviceMenu
        device_menu.addAction(self.commands.action("camera.toggle"))
        device_menu.addAction(self.commands.action("camera.auto_connect"))
        device_menu.addAction(self.commands.action("pixhawk.connect_mavlink"))
        device_menu.addAction(self.commands.action("pixhawk.disconnect_mavlink"))
        device_menu.addAction(self.commands.action("pixhawk.reset_level_calibration"))
        device_menu.addAction(self.commands.action("pixhawk.recover_eth_mavlink.p1"))
        device_menu.addAction(self.commands.action("pixhawk.recover_eth_mavlink.p2"))
        device_menu.addAction(self.commands.action("pixhawk.discover_usb"))
        device_menu.addAction(self.commands.action("pixhawk.discover_mavlink_candidates"))
        measurement_menu = self.runMenu
        measurement_menu.addAction(self.commands.action("detection.toggle"))
        tools_menu = self.toolsMenu
        tools_menu.addAction(self.commands.action("advanced.open"))
        tools_menu.addAction(self.commands.action("settings.apply"))
        tools_menu.addAction(self.commands.action("settings.save"))
        diagnostics_menu = self.diagnosticsMenu
        diagnostics_menu.addAction(self.diagnostics_dock.toggleViewAction())

    def _build_workspaces(self) -> None:
        owner_widget = getattr(self.backend, "owner_widget", None)
        factory = getattr(owner_widget, "_live_drone_calibration_controller", None)
        self._live_drone_calibration = factory() if callable(factory) else None
        self.overview = OverviewWorkspace(self.backend, self.status_adapter.model)
        self.experiment = ExperimentWorkspace(self.backend)
        self.camera = CameraWorkspace(self.backend, self.status_adapter.model, self.commands.invoke)
        self.time_workspace = TimeWorkspace(self.backend, self.commands.invoke)
        self.measurement = MeasurementWorkspace(
            self.backend,
            self.status_adapter.model,
            self.commands.invoke,
            lambda: self._select_context("tasks.recording"),
        )
        self.recording = DataWorkspace(
            self.backend,
            self.status_adapter.model,
            lambda: self._select_context("tasks.advanced"),
            self.commands.invoke,
            open_measurement=lambda: self._select_context("processing.measurement"),
        )
        self.sessions = self.recording
        self.data = self.recording
        self.session = self.recording.current_session
        self.experiment.attach_run_preparation(
            self.recording.preflight_group,
            self.recording,
        )
        self.recording.hr_command_requested.connect(self._handle_hr_command)
        self.recording.ulog_command_requested.connect(self._handle_ulog_command)
        self.recording.inspection_requested.connect(
            lambda selection: self._inspect_selection("tasks.data", selection)
        )
        self.session.inspection_requested.connect(
            lambda selection: self._inspect_selection("tasks.data", selection)
        )
        self.pixhawk = PixhawkWorkspace(
            self.backend,
            self.status_adapter.model,
            self.commands.invoke,
        )
        self.telemetry = TelemetryWorkspace(
            self.backend,
            self.commands.invoke,
        )
        self.base_gnss = BaseGnssWorkspace(
            self.backend,
            self.commands.invoke,
        )
        self.alignment = AlignmentWorkspace(
            self.backend,
            self.status_adapter.model,
            lambda: self._select_context("tasks.advanced"),
            self.commands.invoke,
        )
        self.alignment.open_measurement_requested.connect(
            lambda: self._select_context("processing.measurement")
        )
        self.pixhawk.inspection_requested.connect(
            lambda selection: self._inspect_selection("devices.pixhawk", selection)
        )
        self.camera.inspection_requested.connect(
            lambda selection: self._inspect_selection("devices.cameras", selection)
        )
        self.base_gnss.inspection_requested.connect(
            lambda selection: self._inspect_selection("devices.gnss", selection)
        )
        self.alignment.inspection_requested.connect(
            lambda selection: self._inspect_selection("processing.alignment", selection)
        )
        self.alignment.inspection_clear_requested.connect(
            lambda owner: self.inspector.clear_selection("processing.alignment", owner=owner)
        )
        self.alignment.optical_pose_command_requested.connect(
            self._handle_optical_pose_command
        )
        self.measurement.inspection_requested.connect(
            lambda selection: self._inspect_selection("processing.measurement", selection)
        )
        self.calibration = CalibrationWorkspace(
            self.backend,
            self._open_advanced_zoom,
            self.commands.invoke,
            live_drone_controller=self._live_drone_calibration,
        )
        self.advanced = AdvancedWorkspace(
            self.backend,
            self.status_adapter.model,
            self.commands.invoke,
        )
        self.settings_workspace = SettingsWorkspace(
            self.backend,
            self.commands.invoke,
        )
        self._owner_host = QtWidgets.QWidget(self)
        self._owner_host.hide()
        owner_widget = getattr(self.backend, "owner_widget", None)
        if isinstance(owner_widget, QtWidgets.QWidget):
            owner_widget.setParent(self._owner_host)
            owner_widget.hide()
        self._workspace_indexes: dict[str, int] = {}
        self.workspace_scrolls: dict[str, QtWidgets.QScrollArea] = {}
        for context_id, widget in (
            ("overview", self.overview),
            ("experiment", self.experiment),
            ("camera", self.camera),
            ("time", self.time_workspace),
            ("measurement", self.measurement),
            ("sessions", self.sessions),
            ("pixhawk", self.pixhawk),
            ("telemetry", self.telemetry),
            ("base_gnss", self.base_gnss),
            ("alignment", self.alignment),
            ("calibration", self.calibration),
            ("advanced", self.advanced),
            ("settings", self.settings_workspace),
        ):
            scroll = self._scroll_container(widget, f"{context_id.replace('.', '_')}WorkspaceScroll", self.workspace_host)
            self.workspace_scrolls[context_id] = scroll
            self._workspace_indexes[context_id] = self.workspace_host.addWidget(scroll)
        self.overview.open_context.connect(self._select_context)
        self.experiment.open_context.connect(self._select_context)
        self._select_context("overview")

    def _handle_hr_command(self, command_id: str, payload: object) -> None:
        """Route camera still work while keeping file selection outside the workspace.

        The dialog returns only a source path.  Exact-byte copy, decoding,
        hashing, serial checks, and append-only event creation remain owned by
        ``RecordingController`` behind the backend facade.
        """

        values = dict(payload) if isinstance(payload, dict) else {}
        try:
            if command_id in {"recording.hr.capture", "recording.oz.capture"}:
                capture_method = (
                    self.backend.capture_pnp_hr_photos
                    if command_id == "recording.hr.capture"
                    else self.backend.capture_pnp_oz_photos
                )
                result = _call_pnp_capture_method(
                    capture_method, str(values.get("purpose") or "unspecified")
                )
            elif command_id == "recording.hr.import":
                source_path, _selected_filter = QtWidgets.QFileDialog.getOpenFileName(
                    self,
                    f"Import {str(values.get('side') or '').title()} HR image",
                    "",
                    "Images (*.png *.jpg *.jpeg *.tif *.tiff);;All files (*)",
                )
                if not source_path:
                    self.statusBar().showMessage("HR import cancelled", 2500)
                    return
                result = self.backend.import_hr_files(
                    str(values.get("capture_id") or ""),
                    side=str(values.get("side") or ""),
                    path=source_path,
                    purpose=str(values.get("purpose") or "unspecified"),
                )
            else:
                raise RuntimeError(f"unknown camera still command: {command_id}")
        except Exception as exc:
            status_label = (
                self.recording.pnp_capture_status_label
                if command_id.startswith("recording.hr")
                else self.recording.oz_capture_status_label
            )
            status_label.setText(f"{command_id.rsplit('.', 2)[-2].upper()} ERROR · {exc}")
            self.statusBar().showMessage(f"{command_id}: {exc}", 6000)
            return
        state = "in progress" if command_id.endswith("capture") else "imported"
        if result is False:
            state = "rejected"
        elif isinstance(result, dict):
            state = str(result.get("state", state) or state)
        status_label = (
            self.recording.pnp_capture_status_label
            if command_id.startswith("recording.hr")
            else self.recording.oz_capture_status_label
        )
        channel_label = "HR" if command_id.startswith("recording.hr") else "OZ"
        status_label.setText(f"{channel_label} {state}")
        self.statusBar().showMessage(f"{command_id}: {state}", 3000)

    def _handle_ulog_command(self, command_id: str, payload: object) -> None:
        if command_id != "recording.ulog.import":
            return
        values = dict(payload) if isinstance(payload, dict) else {}
        source_path, _selected_filter = QtWidgets.QFileDialog.getOpenFileName(
            self,
            f"Import {str(values.get('source') or '').upper()} ULog",
            "",
            "PX4 ULog (*.ulg *.ulog);;All files (*)",
        )
        if not source_path:
            self.recording.ulog_status_label.setText("ULog import cancelled")
            return
        values["path"] = source_path
        try:
            result = self.backend.ulog_import(values)
        except Exception as exc:
            self.recording.ulog_status_label.setText(f"ULog ERROR · {exc}")
            self.statusBar().showMessage(f"ULog import: {exc}", 6000)
            return
        self.recording.apply_ulog_snapshot(result)
        self.statusBar().showMessage("ULog imported and hash-verified", 3500)

    def _import_optical_solver_inputs(self) -> None:
        pane = self.alignment.optical_pose_pane
        if self._optical_solver_runtime.busy or self._optical_auto_runtime.busy:
            self.statusBar().showMessage("광학 계산이 끝난 뒤 입력을 가져오세요", 3000)
            return
        source, _selected_filter = QtWidgets.QFileDialog.getOpenFileName(
            self, "Solver 입력 JSON 가져오기", "", "JSON (*.json);;All files (*)"
        )
        if not source:
            return
        try:
            # Engineering admission bound; the read itself is bounded to
            # avoid a stat/read race. Workers never open imported paths.
            limit = 16 * 1024 * 1024
            with Path(source).open("rb") as handle:
                raw = handle.read(limit + 1)
            if len(raw) > limit:
                raise ValueError("Solver 입력 JSON은 16 MiB 이하이어야 합니다")
            def reject_nonfinite(value):
                raise ValueError("Solver 입력 JSON에는 유한한 수만 허용됩니다: " + value)
            values = json.loads(raw.decode("utf-8-sig"), parse_constant=reject_nonfinite)
            if not isinstance(values, dict):
                raise ValueError("Solver 입력 JSON의 최상위 값은 객체여야 합니다")
            pane.set_solver_input_payload(values, hashlib.sha256(raw).hexdigest(), Path(source).name)
        except Exception as exc:
            pane.set_solver_batch_error(str(exc))
            self.statusBar().showMessage("Solver 입력 가져오기 실패 · " + str(exc), 10000)

    def _start_optical_solver_batch(self, payload: dict[str, object]) -> None:
        pane = self.alignment.optical_pose_pane
        if self._optical_solver_runtime.busy or self._optical_auto_runtime.busy:
            self.statusBar().showMessage("기존 광학 계산이 끝난 뒤 실행하세요", 3000)
            return
        job = None
        try:
            prepare = getattr(self.backend, "optical_pose_prepare_solver_batch", None)
            if not callable(prepare):
                raise RuntimeError("solver batch admission owner is not available")
            job = prepare(dict(payload))
            self._active_solver_batch_id = str(job.batch_id)
            self._solver_batch_failure = ""
            pane.set_solver_batch_busy(True, str(job.batch_id))
            pending_records = getattr(job, "pending_records", None)
            if callable(pending_records):
                pane.set_solver_run_records(pending_records())
            self._optical_solver_runtime.start(job)
        except Exception as exc:
            message = str(exc)
            if job is not None:
                if self._optical_solver_runtime.busy:
                    self._optical_solver_runtime.cancel()
                else:
                    abort = getattr(self.backend, "optical_pose_abort_solver_batch", None)
                    try:
                        if not callable(abort):
                            raise RuntimeError("solver batch abort owner is not available")
                        snapshot = abort({"batch_id": str(job.batch_id), "reason": message})
                        if isinstance(snapshot, Mapping):
                            pane.apply_snapshot(snapshot)
                    except Exception as abort_error:
                        message += "; abort failed: " + str(abort_error)
            pane.set_solver_batch_busy(self._optical_solver_runtime.busy)
            self._handle_optical_solver_failed(message)

    def _handle_optical_solver_run(self, result: object) -> None:
        commit = getattr(self.backend, "optical_pose_commit_solver_run", None)
        if not callable(commit):
            raise RuntimeError("solver batch commit owner is not available")
        # Commit is called by a queued relay on this GUI owner thread.
        snapshot = commit(result)
        pane = self.alignment.optical_pose_pane
        if isinstance(snapshot, Mapping):
            pane.apply_snapshot(snapshot)
        to_record = getattr(result, "to_record", None)
        if callable(to_record):
            pane.set_solver_run_records([to_record()])

    def _handle_optical_solver_failed(self, message: str) -> None:
        if self._optical_solver_runtime.busy:
            self._solver_batch_failure = str(message)
        self.alignment.optical_pose_pane.set_solver_batch_error(message)
        self.statusBar().showMessage("Solver 계산 오류 · " + str(message), 10000)
        logging.getLogger(__name__).error("solver batch: %s", message)

    def _optical_solver_retired(self) -> None:
        # Native computation has actually exited. Terminalize any admitted
        # runs that could not be committed after an infrastructure failure.
        if self._solver_batch_failure and self._active_solver_batch_id:
            abort = getattr(self.backend, "optical_pose_abort_solver_batch", None)
            try:
                if not callable(abort):
                    raise RuntimeError("solver batch abort owner is not available")
                snapshot = abort({"batch_id": self._active_solver_batch_id, "reason": self._solver_batch_failure, "status": "ABORTED"})
                if isinstance(snapshot, Mapping):
                    self.alignment.optical_pose_pane.apply_snapshot(snapshot)
            except Exception as exc:
                self._handle_optical_solver_failed(self._solver_batch_failure + "; abort failed: " + str(exc))
        self._active_solver_batch_id = ""
        self._solver_batch_failure = ""
        self.alignment.optical_pose_pane.set_solver_batch_busy(False)
        if self._close_requested_monotonic_s is not None:
            QtCore.QTimer.singleShot(0, self.close)

    def _start_optical_pose_auto_selection(
        self,
        command_id: str,
        payload: dict[str, object],
    ) -> None:
        if self._optical_auto_runtime.busy:
            self.statusBar().showMessage("An optical-pose auto-selection is already running", 3000)
            return
        mode = {
            "alignment.pose.auto_select_horizon": "horizon",
            "alignment.pose.auto_select_mountain": "mountain",
            "alignment.pose.auto_select_cloud": "cloud",
        }.get(command_id, "mountain")
        prepare = getattr(self.backend, "optical_pose_prepare_auto_select", None)
        if not callable(prepare):
            self._handle_optical_pose_auto_failed(
                command_id,
                "background auto-selection owner is not available",
            )
            return
        try:
            job = prepare(mode, dict(payload))
        except Exception as exc:
            self._handle_optical_pose_auto_failed(command_id, str(exc))
            return

        self.alignment.optical_pose_pane.set_auto_suggestion_busy(True, mode)
        try:
            self._optical_auto_runtime.start(command_id, job)
        except Exception as exc:
            self.alignment.optical_pose_pane.set_auto_suggestion_busy(self._optical_auto_runtime.busy, mode)
            self._handle_optical_pose_auto_failed(command_id, str(exc))

    def _handle_optical_pose_auto_completed(self, command_id: str, result: object) -> None:
        try:
            if not isinstance(result, dict):
                raise RuntimeError("background auto-selection returned an invalid result")
            commit = getattr(self.backend, "optical_pose_commit_auto_select", None)
            if not callable(commit):
                raise RuntimeError("background auto-selection commit owner is not available")
            snapshot = commit(dict(result))
            if not isinstance(snapshot, dict):
                snapshot = self.backend.optical_pose_snapshot()
            if isinstance(snapshot, dict):
                self.alignment.optical_pose_pane.apply_snapshot(snapshot)
            self.inspector.refresh(self._current_context, self.status_adapter.model)
        except Exception as exc:
            self._handle_optical_pose_auto_failed(command_id, str(exc))
            return

        message = f"{command_id}: accepted"
        duration_ms = 3000
        suggestions = snapshot.get("auto_suggestions") if isinstance(snapshot, dict) else None
        latest = suggestions[-1] if isinstance(suggestions, list) and suggestions else None
        if isinstance(latest, dict):
            pose_state = str(latest.get("state") or "UNKNOWN")
            confidence = latest.get("confidence")
            confidence_text = f"{float(confidence):.2f}" if isinstance(confidence, (int, float)) else "--"
            if latest.get("eligible", False):
                message = f"{command_id}: {pose_state} (confidence={confidence_text})"
            else:
                reason = str(latest.get("failure_reason") or "no eligible detection")
                message = f"{command_id}: {pose_state} — {reason}"
                duration_ms = 8000
        self.statusBar().showMessage(message, duration_ms)

    def _handle_optical_pose_auto_failed(self, command_id: str, message: str) -> None:
        self.statusBar().showMessage(f"{command_id}: failed — {message}", 10000)
        self.alignment.optical_pose_pane.set_auto_suggestion_error(command_id, message)

    def _clear_optical_pose_auto_selection(self, thread: QtCore.QThread) -> None:
        self._optical_auto_runtime.clear_finished_legacy(thread)

    def _optical_pose_auto_retired(self) -> None:
        self.alignment.optical_pose_pane.set_auto_suggestion_busy(False)
        if self._close_after_optical_pose_auto:
            self._close_after_optical_pose_auto = False
            QtCore.QTimer.singleShot(0, self.close)

    def _handle_optical_pose_command(self, command_id: str, payload: object) -> None:
        """Route typed OpticalPosePane requests through backend owner facades."""

        values = dict(payload) if isinstance(payload, dict) else {}
        if command_id == "alignment.pose.import_solver_inputs":
            self._import_optical_solver_inputs()
            return
        if command_id == "alignment.pose.cancel_solve_batch":
            self._optical_solver_runtime.cancel()
            self.alignment.optical_pose_pane.solverBatchStatus.setText("취소 요청 · 진행 중인 계산의 반환을 기다립니다")
            return
        if command_id == "alignment.pose.solve_all":
            self._start_optical_solver_batch(values)
            return
        if self._optical_solver_runtime.busy:
            self.statusBar().showMessage("Solver 일괄 계산이 끝난 뒤 실행하세요", 3000)
            return
        if command_id.startswith("alignment.pose.solve_") and "solver_config_ids" in values:
            if not values["solver_config_ids"]:
                self.statusBar().showMessage("계산할 Solver를 하나 이상 선택하세요", 3000)
                return
            self._start_optical_solver_batch(values)
            return
        auto_selection_running = (
            self._optical_auto_runtime.busy
        )
        if auto_selection_running and (
            command_id.startswith("alignment.pose.")
            or command_id in {
                "alignment.mountain_ridge_margin.set",
                "alignment.mountain_max_points.set",
            }
        ) and command_id not in {
            "alignment.pose.auto_select_horizon",
            "alignment.pose.auto_select_mountain",
            "alignment.pose.auto_select_cloud",
        }:
            self.statusBar().showMessage("Wait for the optical-pose auto-selection to finish", 3000)
            return
        if command_id in {
            "alignment.pose.auto_select_horizon",
            "alignment.pose.auto_select_mountain",
            "alignment.pose.auto_select_cloud",
        }:
            self._start_optical_pose_auto_selection(command_id, values)
            return
        try:
            if command_id == "alignment.pose.apply_candidate":
                result = self.backend.optical_pose_apply_candidate(values)
            elif command_id == "alignment.pose.revert":
                result = self.backend.optical_pose_revert(values)
            elif command_id == "alignment.pose.reset":
                result = self.backend.optical_pose_reset()
            elif command_id == "alignment.pose.capture_burst":
                # Native burst acquisition is retained as an explicit owner
                # boundary; capture cannot be faked from the downscaled UI.
                method = getattr(self.backend, "optical_pose_capture_burst", None)
                if not callable(method):
                    raise RuntimeError("native frozen-burst owner is not available")
                result = method(values)
            elif command_id == "alignment.pose.import_burst":
                method = getattr(self.backend, "optical_pose_import_burst", None)
                if not callable(method):
                    raise RuntimeError("frozen-burst import owner is not available")
                result = method(values)
            elif command_id == "alignment.pose.capture_burst_wiris_ftp":
                # Same native-owner boundary as capture_burst: the capture and
                # FTP download run on a background thread owned by the panel,
                # not the UI process.
                method = getattr(self.backend, "optical_pose_capture_burst_wiris_ftp", None)
                if not callable(method):
                    raise RuntimeError("WIRIS FTP frozen-burst capture owner is not available")
                result = method(values)
            elif command_id == "alignment.pose.capture_burst_wiris_ftp_oz":
                method = getattr(self.backend, "optical_pose_capture_burst_wiris_ftp_oz", None)
                if not callable(method):
                    raise RuntimeError("WIRIS FTP (OZ) frozen-burst capture owner is not available")
                result = method(values)
            elif command_id == "alignment.pose.use_suggestion":
                method = getattr(self.backend, "optical_pose_accept_suggestion", None)
                if not callable(method):
                    raise RuntimeError("automatic suggestion approval owner is not available")
                result = method(values)
            elif command_id == "alignment.pose.annotation_changed":
                method = getattr(self.backend, "optical_pose_record_annotation", None)
                if not callable(method):
                    raise RuntimeError("optical-pose annotation persistence owner is not available")
                result = method(values)
            elif command_id == "alignment.pose.clear_auto_suggestions":
                method = getattr(self.backend, "optical_pose_clear_auto_suggestions", None)
                if not callable(method):
                    raise RuntimeError("automatic suggestion clear owner is not available")
                result = method(values)
            elif command_id == "alignment.pose.register_reference":
                method = getattr(self.backend, "optical_pose_register_reference_candidate", None)
                if not callable(method):
                    raise RuntimeError("reference candidate owner is not available")
                result = method(values)
            elif command_id == "alignment.mountain_ridge_margin.set":
                method = getattr(self.backend, "optical_pose_set_mountain_ridge_margin", None)
                if not callable(method):
                    raise RuntimeError("Mountain ridge margin owner is not available")
                result = method(values)
            elif command_id == "alignment.mountain_max_points.set":
                method = getattr(self.backend, "optical_pose_set_mountain_max_points", None)
                if not callable(method):
                    raise RuntimeError("Mountain max points owner is not available")
                result = method(values)
            elif command_id == "alignment.pose.import_terrain":
                method = getattr(self.backend, "optical_pose_import_terrain", None)
                if not callable(method):
                    raise RuntimeError("terrain GeoTIFF import owner is not available")
                source_path, _selected_filter = QtWidgets.QFileDialog.getOpenFileName(
                    self,
                    "Import terrain GeoTIFF",
                    "",
                    "GeoTIFF (*.tif *.tiff);;All files (*)",
                )
                if not source_path:
                    self.statusBar().showMessage("Terrain GeoTIFF import cancelled", 2500)
                    return
                vertical_datum, confirmed = QtWidgets.QInputDialog.getText(
                    self,
                    "Terrain vertical datum",
                    "Vertical datum of this GeoTIFF's height values (e.g. EGM96, WGS84 "
                    "ellipsoid). Leave blank only if genuinely unknown -- Terrain PnP "
                    "solving stays blocked until this is set to something other than "
                    "unknown.",
                )
                if not confirmed:
                    self.statusBar().showMessage("Terrain GeoTIFF import cancelled", 2500)
                    return
                values["path"] = source_path
                values["vertical_datum"] = vertical_datum.strip() or "unknown"
                result = method(values)
            else:
                method_name = {
                    "alignment.pose.solve_horizon": "optical_pose_solve_horizon",
                    "alignment.pose.solve_terrain": "optical_pose_solve_terrain",
                    "alignment.pose.solve_gnss_mountain": "optical_pose_solve_gnss_mountain",
                    "alignment.pose.solve_cloud_rotation": "optical_pose_solve_cloud_rotation",
                    "alignment.pose.solve_drone_yaw": "optical_pose_solve_drone_yaw",
                    "alignment.pose.solve_drone_rtk_multiview": "optical_pose_solve_drone_rtk_multiview",
                    "alignment.pose.solve_combined": "optical_pose_solve_combined",
                }.get(command_id)
                method = getattr(self.backend, str(method_name), None)
                if not method_name or not callable(method):
                    raise RuntimeError(f"pose solver owner is not available: {command_id}")
                if command_id == "alignment.pose.solve_drone_yaw" and not (
                    values.get("drone_yaw") or values.get("observations")
                ):
                    source_path, _selected_filter = QtWidgets.QFileDialog.getOpenFileName(
                        self,
                        "Import Drone RTK yaw observation JSON",
                        "",
                        "JSON (*.json);;All files (*)",
                    )
                    if not source_path:
                        self.statusBar().showMessage(
                            "Drone RTK observation import cancelled", 2500
                        )
                        return
                    values["drone_yaw_path"] = source_path
                if command_id == "alignment.pose.solve_terrain" and not (
                    values.get("correspondences") or values.get("correspondences_path")
                ):
                    source_path, _selected_filter = QtWidgets.QFileDialog.getOpenFileName(
                        self,
                        "Import Terrain PnP object-point correspondences JSON",
                        "",
                        "JSON (*.json);;All files (*)",
                    )
                    if not source_path:
                        self.statusBar().showMessage(
                            "Terrain PnP correspondence import cancelled", 2500
                        )
                        return
                    values["correspondences_path"] = source_path
                result = method(values)
        except Exception as exc:
            # This is the *only* feedback when a command never produces a
            # suggestion/candidate at all (e.g. auto-select failing before
            # _require_frozen_intrinsics() clears) -- give it as much room as
            # the "not eligible" case below, not the default 3s toast.
            self.statusBar().showMessage(f"{command_id}: failed — {exc}", 10000)
            # The toast fades; the Diagnostics log and run.log (traceback)
            # are where a "Solve did nothing" report gets diagnosed.
            logging.getLogger(__name__).error(
                "optical pose command %s failed: %s: %s",
                command_id,
                type(exc).__name__,
                exc,
                exc_info=True,
            )
            panel = getattr(self.backend, "panel", None)
            logger = getattr(panel, "_log", None)
            if callable(logger):
                try:
                    logger(f"[명령] {command_id} 실패: {type(exc).__name__}: {exc}")
                except Exception:
                    pass
            if command_id in {
                "alignment.pose.auto_select_horizon",
                "alignment.pose.auto_select_mountain",
                "alignment.pose.auto_select_cloud",
            }:
                # The status bar toast fades in 10s; keep the reason visible
                # next to the Auto-select buttons until the next attempt.
                self.alignment.optical_pose_pane.set_auto_suggestion_error(command_id, str(exc))
            return
        snapshot = result if isinstance(result, dict) and "candidates" in result else self.backend.optical_pose_snapshot()
        if isinstance(snapshot, dict):
            self.alignment.optical_pose_pane.apply_snapshot(snapshot)
        self.inspector.refresh(self._current_context, self.status_adapter.model)
        message = f"{command_id}: accepted"
        duration_ms = 3000
        if command_id in {
            "alignment.pose.auto_select_horizon",
            "alignment.pose.auto_select_mountain",
            "alignment.pose.auto_select_cloud",
        } and isinstance(snapshot, dict):
            suggestions = snapshot.get("auto_suggestions")
            latest = suggestions[-1] if isinstance(suggestions, list) and suggestions else None
            if isinstance(latest, dict):
                pose_state = str(latest.get("state") or "UNKNOWN")
                confidence = latest.get("confidence")
                confidence_text = f"{float(confidence):.2f}" if isinstance(confidence, (int, float)) else "--"
                if latest.get("eligible", False):
                    message = f"{command_id}: {pose_state} (confidence={confidence_text})"
                else:
                    reason = str(latest.get("failure_reason") or "no eligible detection")
                    message = f"{command_id}: {pose_state} — {reason}"
                    duration_ms = 8000
        self.statusBar().showMessage(message, duration_ms)

    def _handle_inspector_command(self, command_id: str, payload: object) -> None:
        """Route Inspector actions through the same owner/command boundaries."""

        if str(command_id).startswith("alignment.pose.") or command_id in (
            "alignment.mountain_ridge_margin.set",
            "alignment.mountain_max_points.set",
        ):
            self._handle_optical_pose_command(command_id, payload)
            return
        try:
            self.commands.invoke(str(command_id))
        except Exception as exc:
            self.statusBar().showMessage(f"{command_id}: {exc}", 6000)
            return
        self._refresh_visible_surfaces(self.status_adapter.model.snapshot())
        self.inspector.refresh(self._current_context, self.status_adapter.model)

    @staticmethod
    def _scroll_container(
        widget: QtWidgets.QWidget,
        object_name: str,
        parent: QtWidgets.QWidget | None = None,
    ) -> QtWidgets.QScrollArea:
        scroll = QtWidgets.QScrollArea(parent)
        scroll.setObjectName(object_name)
        scroll.setFrameShape(QtWidgets.QFrame.NoFrame)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        scroll.setWidget(widget)
        return scroll

    def _restore_ui_state(self) -> None:
        geometry = self._ui_settings.value("geometry")
        if isinstance(geometry, (bytes, bytearray)):
            self.restoreGeometry(bytes(geometry))
        state = self._ui_settings.value("dock_state")
        if isinstance(state, (bytes, bytearray)):
            self.restoreState(bytes(state))
        saved_navigation_visibility = self._ui_settings.value("navigation_visible")
        if saved_navigation_visibility is not None:
            if isinstance(saved_navigation_visibility, str):
                saved_navigation_visibility = saved_navigation_visibility.strip().lower() in {
                    "1", "true", "yes", "on"
                }
            self.navigation_dock.setVisible(bool(saved_navigation_visibility))
        context = str(self._ui_settings.value("last_context", "overview") or "overview")
        self.navigation.select_context(context)
        if canonical_context_id(context) == "tasks.data":
            review_contexts = {
                "tasks.recording",
                "tasks.session_details",
                "tasks.playback",
                "tasks.export",
            }
            saved_tab = str(
                self._ui_settings.value("sessions_tab", "current") or "current"
            )
            self.sessions.select_tab(
                "review" if context in review_contexts else saved_tab
            )
        self._navigation_pinned_visible = not self.navigation_dock.isHidden()
        self._navigation_auto_revealed = False
        self._navigation_visibility_ready = True

    def _save_ui_state(self) -> None:
        self._ui_settings.setValue("geometry", self.saveGeometry())
        was_auto_revealed = self._navigation_auto_revealed
        if was_auto_revealed:
            self._set_navigation_auto_revealed(False)
        try:
            self._ui_settings.setValue("dock_state", self.saveState())
        finally:
            if was_auto_revealed:
                self._set_navigation_auto_revealed(True)
        self._ui_settings.setValue("last_context", self._current_context)
        self._ui_settings.setValue("sessions_tab", self.sessions.current_tab_id())
        self._ui_settings.setValue("navigation_visible", self._navigation_pinned_visible)
        self._ui_settings.sync()

    def _on_navigation_visibility_changed(self, visible: bool) -> None:
        if not self._navigation_visibility_ready or self._navigation_auto_visibility_change:
            return
        self._navigation_pinned_visible = bool(visible)
        self._navigation_auto_revealed = False
        self._navigation_auto_hide_timer.stop()

    def _navigation_pointer_position(self) -> QtCore.QPoint:
        return QtGui.QCursor.pos()

    def _navigation_pointer_over_dock(self, global_position: QtCore.QPoint) -> bool:
        if self.navigation_dock.isHidden():
            return False
        local_position = self.navigation_dock.mapFromGlobal(global_position)
        return self.navigation_dock.rect().contains(local_position)

    def _navigation_pointer_in_reveal_zone(self, global_position: QtCore.QPoint) -> bool:
        local_position = self.mapFromGlobal(global_position)
        return (
            self.rect().contains(local_position)
            and local_position.x() < _NAVIGATION_EDGE_TRIGGER_WIDTH
        )

    def _set_navigation_auto_revealed(self, visible: bool) -> None:
        self._navigation_auto_hide_timer.stop()
        self._navigation_auto_visibility_change = True
        try:
            if visible:
                self.navigation_dock.show()
            else:
                self.navigation_dock.hide()
        finally:
            self._navigation_auto_visibility_change = False
        self._navigation_auto_revealed = visible

    def _poll_navigation_edge_reveal(
        self,
        global_position: QtCore.QPoint | None = None,
        *,
        active: bool | None = None,
    ) -> None:
        if not self._navigation_visibility_ready or self._closing or not self.isVisible():
            return
        if active is None:
            active = self.isActiveWindow()
        if not active:
            if self._navigation_auto_revealed:
                self._set_navigation_auto_revealed(False)
            return

        if global_position is None:
            global_position = self._navigation_pointer_position()
        if self._navigation_auto_revealed:
            if self._navigation_pointer_over_dock(global_position):
                self._navigation_auto_hide_timer.stop()
            elif not self._navigation_auto_hide_timer.isActive():
                self._navigation_auto_hide_timer.start()
            return

        if (
            not self._navigation_pinned_visible
            and self.navigation_dock.isHidden()
            and self._navigation_pointer_in_reveal_zone(global_position)
        ):
            self._set_navigation_auto_revealed(True)

    def _finish_navigation_auto_hide(
        self, global_position: QtCore.QPoint | None = None
    ) -> None:
        if global_position is None:
            global_position = self._navigation_pointer_position()
        if (
            self._navigation_auto_revealed
            and not self._navigation_pointer_over_dock(global_position)
        ):
            self._set_navigation_auto_revealed(False)

    def event(self, event: QtCore.QEvent) -> bool:
        if (
            event.type() == QtCore.QEvent.WindowDeactivate
            and getattr(self, "_navigation_auto_revealed", False)
        ):
            self._set_navigation_auto_revealed(False)
        return super().event(event)

    def _apply_style(self) -> None:
        self.setStyleSheet(
            f"""
            QWidget#workstationMainWindow {{ background: {APP_BG}; color: {TEXT_MAIN}; }}
            QMainWindow, QDockWidget, QToolBar, QStatusBar {{ font-family: {FONT_FAMILY}; }}
            QDockWidget::title {{ background: {PANEL_ALT_BG}; border: 1px solid {PANEL_BORDER}; padding: 4px 6px; }}
            QToolBar#primaryToolbar {{ spacing: 3px; padding: 2px 4px; border-bottom: 1px solid {PANEL_BORDER}; }}
            QToolButton {{ min-height: 26px; padding: 2px 8px; }}
            QTreeView {{ background: #ffffff; border: 1px solid {PANEL_BORDER}; }}
            QGroupBox {{ border: 1px solid {PANEL_BORDER}; margin-top: 7px; padding-top: 5px; }}
            QGroupBox::title {{ subcontrol-origin: margin; left: 7px; padding: 0 3px; color: {TEXT_MUTED}; }}
            QFrame#workstationHeader {{ border-bottom: 1px solid {PANEL_BORDER}; }}
            QLabel#engineeringLabel {{ color: {TEXT_MUTED}; }}
            QLabel#workspaceSubtitle,
            QLabel#engineeringMeta,
            QLabel#cameraPreviewMeta,
            QLabel#statusIndicatorDetail,
            QLabel#statusStrip,
            QLabel#compactContract,
            QLabel#protocolCheck {{ color: {TEXT_MUTED}; }}
            QLabel#sessionWorkspaceFeedback {{ color: {TEXT_MUTED}; }}
            QLabel#sessionWorkspaceFeedback[severity="error"] {{ color: #641018; }}
            QFrame#cameraPreview {{ background: #161616; border: 1px solid #525252; }}
            QLabel#cameraPreviewTitle, QLabel#cameraPreviewMeta {{ color: #ffffff; }}
            QLabel#cameraPreviewImage {{ background: #262626; color: #c6c6c6; }}
            QLabel#measurementResultStatus {{ padding: 6px; border: 1px solid {PANEL_BORDER}; background: #ffffff; }}
            """
        )

    def _select_context(self, context_id: str) -> None:
        requested_context = str(context_id or "")
        context_id = canonical_context_id(context_id)
        sessions_tab: str | None = None
        if context_id.startswith("diagnostics"):
            # Diagnostics is a dock-local view, not a replacement logical
            # workspace.  Preserve _current_context and the Inspector's
            # current row selection so workspace inspection remains usable.
            self.diagnostics_dock.show()
            self.diagnostics.select_tab_for_context(context_id)
            self.diagnostics.refresh(self.status_adapter.model.snapshot())
            return
        self._current_context = context_id
        if context_id == "overview":
            page = "overview"
        elif context_id == "processing.experiment":
            page = "experiment"
        elif context_id.startswith("devices.cameras") or context_id in {"processing.detection"}:
            page = "camera"
        elif context_id == "devices.time":
            page = "time"
        elif context_id in {"processing.measurement"}:
            page = "measurement"
        elif context_id == "tasks.data":
            page = "sessions"
            review_contexts = {
                "tasks.recording",
                "tasks.session_details",
                "tasks.playback",
                "tasks.export",
            }
            sessions_tab = "current"
            self.sessions.select_tab(sessions_tab)
        elif context_id in {"devices.pixhawk", "devices.pixhawk.p1", "devices.pixhawk.p2"}:
            page = "pixhawk"
        elif context_id == "devices.telemetry":
            page = "telemetry"
        elif context_id == "devices.gnss":
            page = "base_gnss"
        elif context_id == "processing.alignment":
            page = "alignment"
        elif context_id in {"tasks.calibration"}:
            page = "calibration"
        elif context_id in {"tasks.advanced", "tasks.playback", "tasks.export"}:
            page = "advanced"
        elif context_id in {"tasks.settings"}:
            self.settings_workspace.refresh_from_backend()
            page = "settings"
        else:
            page = "overview"
        if isinstance(page, str):
            self.workspace_host.setCurrentIndex(self._workspace_indexes[page])
        if page == "measurement":
            QtCore.QTimer.singleShot(0, self.measurement.refresh_preview_layout)
        if page == "alignment":
            self.alignment.select_tab_for_context(context_id)
        self._refresh_visible_surfaces(self.status_adapter.model.snapshot())
        self.inspector.refresh(context_id, self.status_adapter.model)
        if context_id not in {"overview"} and self.navigation.currentIndex().data(QtCore.Qt.UserRole) != context_id:
            self.navigation.select_context(context_id)
        if sessions_tab is not None:
            self.sessions.select_tab(sessions_tab)

    def _open_advanced_zoom(self) -> None:
        """Open the shared Advanced camera-control surface for physical zoom."""

        self._select_context("tasks.advanced")
        if hasattr(self, "advanced") and hasattr(self.advanced, "tabs"):
            self.advanced.tabs.setCurrentIndex(0)

    def _inspect_selection(self, context_id: str, selection: object) -> None:
        if not isinstance(selection, dict):
            return
        context_id = canonical_context_id(context_id)
        if context_id != self._current_context:
            return
        self.inspector.inspect_selection(context_id, selection, self.status_adapter.model)

    def _toggle_camera(self) -> object:
        return self.backend.toggle_camera()

    def _toggle_detection(self) -> object:
        run_state = ""
        run_reader = getattr(self.backend, "measurement_run_snapshot", None)
        if callable(run_reader):
            try:
                run_snapshot = run_reader()
            except Exception:
                run_snapshot = {}
            if isinstance(run_snapshot, Mapping):
                run_state = str(run_snapshot.get("state") or "").upper()
        runtime_panel = getattr(self.backend, "panel", None)
        detection_active = bool(getattr(runtime_panel, "yolo_enabled", False))
        detection_active = detection_active or run_state in {
            "QUEUED",
            "STARTING",
            "RUNNING",
            "STOPPING",
        }
        if not detection_active:
            # SettingsWorkspace is a separate edit surface from the hidden
            # panel that owns CameraPane/YOLO. Bind the displayed model to
            # that runtime owner before begin_measurement snapshots config.
            weights_widget = self.settings_workspace.settings_widgets.get(
                "yolo_weights_path"
            )
            weights_reader = getattr(weights_widget, "text", None)
            selected_weights = (
                str(weights_reader() or "").strip()
                if callable(weights_reader)
                else ""
            )
            if not selected_weights:
                raise RuntimeError(
                    "YOLO model is not selected; choose weights in "
                    "Settings > YOLO / RTSP"
                )
            applied = self.backend.apply_workstation_system_settings(
                {"yolo_weights_path": selected_weights}
            )
            if applied is False:
                raise RuntimeError(
                    "selected YOLO model was rejected by the runtime owner"
                )
        return self.backend.toggle_detection()

    def _toggle_recording(self) -> object:
        return self.backend.toggle_recording()

    def _camera_discover_host_ip(self) -> object:
        return self.backend.camera_discover_host_ip()

    def _camera_auto_connect(self) -> object:
        return self.backend.camera_auto_connect()

    def _camera_check_rtsp(self) -> object:
        return self.backend.camera_check_rtsp()

    def _camera_check_control(self) -> object:
        return self.backend.camera_check_control()

    def _camera_enable_rtsp(self) -> object:
        return self.backend.camera_enable_rtsp()

    def _camera_reactivate(self, camera: str) -> object:
        return self.backend.camera_reactivate(camera)

    def _camera_swap(self) -> object:
        return self.backend.camera_swap()

    def _camera_save_settings(self) -> object:
        return self.backend.camera_save_settings()

    def _camera_refresh_image_format_status(self) -> object:
        return self.backend.camera_refresh_image_format_status()

    def _camera_apply_oz_only_image_format(self) -> object:
        return self.backend.camera_apply_oz_only_image_format()

    def _time_set_pc(self) -> object:
        return self.backend.time_set_pc()

    def _time_check_sync(self) -> object:
        return self.backend.time_check_sync()

    def _time_apply_settings(self) -> object:
        return self.backend.apply_measurement_settings(self.time_workspace.settings_payload())

    def _time_save_settings(self) -> object:
        applied = self.backend.apply_measurement_settings(
            self.time_workspace.settings_payload()
        )
        if applied is False:
            raise RuntimeError("time/synchronization settings apply was rejected")
        return self.backend.save_measurement_settings()

    def _pixhawk_toggle_mavlink(self) -> object:
        return self.backend.pixhawk_toggle_mavlink()

    def _pixhawk_connect_mavlink(self) -> object:
        return self.backend.pixhawk_connect_mavlink()

    def _pixhawk_disconnect_mavlink(self) -> object:
        return self.backend.pixhawk_disconnect_mavlink()

    def _pixhawk_reset_level_calibration(self) -> object:
        return self.backend.pixhawk_reset_level_calibration()

    def _pixhawk_refresh_parameters(self, camera: str) -> object:
        return self.backend.advanced_refresh_px4_calibration_params(camera, read_params=True)

    def _pixhawk_mag_refresh(self, camera: str) -> object:
        return self.backend.advanced_refresh_px4_mag(camera, read_params=True)

    def _pixhawk_board_rotation_refresh(self, camera: str) -> object:
        return self.backend.advanced_refresh_px4_board_rotation(camera)

    def _pixhawk_mag_apply(self, camera: str) -> object:
        return self.backend.advanced_apply_px4_mag_priorities(
            camera,
            self.pixhawk.mag_priority_payload(camera),
        )

    def _pixhawk_reset_calibration(self, camera: str, group: str) -> object:
        return self.backend.pixhawk_reset_calibration(camera, group)

    def _pixhawk_recover_eth_mavlink(self, camera: str) -> object:
        return self.backend.pixhawk_recover_eth_mavlink(camera)

    def _pixhawk_discover_usb(self) -> object:
        return self.backend.pixhawk_discover_usb()

    def _pixhawk_discover_mavlink_candidates(self) -> object:
        return self.backend.pixhawk_discover_mavlink_candidates()

    def _pixhawk_discover_host_ip(self) -> object:
        return self.backend.pixhawk_discover_host_ip()

    def _telemetry_apply(self) -> object:
        result = self.backend.drone_telemetry_configure(self.telemetry.payload())
        self.telemetry.accept_endpoint(result)
        return result

    def _telemetry_connect(self) -> object:
        result = self.backend.drone_telemetry_connect(self.telemetry.payload())
        self.telemetry.accept_endpoint(result)
        return result

    def _telemetry_disconnect(self) -> object:
        return self.backend.drone_telemetry_disconnect()

    def _telemetry_save_settings(self) -> object:
        result = self.backend.drone_telemetry_save_settings(self.telemetry.payload())
        self.telemetry.accept_endpoint(result)
        return result

    def _telemetry_discover_usb(self) -> object:
        return self.backend.drone_telemetry_discover_usb()

    def _telemetry_discover_network(self) -> object:
        return self.backend.drone_telemetry_discover_network()

    def _telemetry_use_network_candidate(self) -> object:
        candidate_id = self.telemetry.selected_network_candidate_id()
        result = self.backend.drone_telemetry_use_network_candidate(candidate_id)
        self.telemetry.set_candidate_endpoint(result)
        return result

    def _gnss_base_discover(self) -> object:
        return self.backend.gnss_base_discover()

    def _gnss_base_connect(self) -> object:
        return self.backend.gnss_base_connect()

    def _gnss_base_disconnect(self) -> object:
        return self.backend.gnss_base_disconnect()

    def _gnss_survey_start(self) -> object:
        return self.backend.gnss_survey_start()

    def _gnss_survey_stop(self) -> object:
        return self.backend.gnss_survey_stop()

    def _gnss_ntrip_start(self) -> object:
        return self.backend.gnss_ntrip_start()

    def _gnss_ntrip_stop(self) -> object:
        return self.backend.gnss_ntrip_stop()

    def _gnss_ntrip_forget_password(self) -> object:
        return self.backend.gnss_ntrip_forget_password()

    def _calibration_capture_images(self) -> object:
        setup = self.calibration.setup_payload()
        self.backend.calibration_apply_setup(
            {"pair_max_delta_ms": setup.get("pair_max_delta_ms", 100.0)}
        )
        return self.backend.calibration_capture_images()

    def _calibration_capture_images_wiris_ftp(self) -> object:
        return self.backend.calibration_capture_images_wiris_ftp()

    def _calibration_capture_images_wiris_ftp_oz(self) -> object:
        return self.backend.calibration_capture_images_wiris_ftp_oz()

    def _calibration_capture_images_wiris_oz_capture_only(self) -> object:
        return self.backend.calibration_capture_images_wiris_oz_capture_only()

    def _calibration_sync_images_wiris_oz_ftp(self) -> object:
        return self.backend.calibration_sync_images_wiris_oz_ftp()

    def _calibration_toggle_auto_capture(self) -> object:
        panel = getattr(self.backend, "panel", None)
        controller = getattr(panel, "_calibration_workflow_controller_owner", None)
        active = bool(getattr(controller, "_auto_capture_active", False))
        if not active:
            self.backend.calibration_apply_setup(self.calibration.setup_payload())
        return self.backend.calibration_toggle_auto_capture()

    def _calibration_run_intrinsic(self) -> object:
        if not self.calibration.apply_selected_calibration_session():
            return False
        if not getattr(self.calibration, "_last_calibration_session_apply_performed", False):
            self.backend.calibration_apply_setup(self.calibration.setup_payload())
        return self.backend.calibration_run_intrinsic(
            self.calibration.calibration_input_request()
        )

    def _calibration_run_extrinsics(self) -> object:
        if not self.calibration.apply_selected_calibration_session():
            return False
        if not getattr(self.calibration, "_last_calibration_session_apply_performed", False):
            self.backend.calibration_apply_setup(self.calibration.setup_payload())
        return self.backend.calibration_run_extrinsics(
            self.calibration.calibration_input_request()
        )

    def _calibration_save_intrinsics(self) -> object:
        confirmed = bool(
            getattr(self.calibration, "_calibration_quality_warning_confirmed", False)
        )
        return (
            self.backend.calibration_save_intrinsics(quality_warning_confirmed=True)
            if confirmed
            else self.backend.calibration_save_intrinsics()
        )

    def _calibration_save_extrinsics(self) -> object:
        confirmed = bool(
            getattr(self.calibration, "_calibration_quality_warning_confirmed", False)
        )
        return (
            self.backend.calibration_save_extrinsics(quality_warning_confirmed=True)
            if confirmed
            else self.backend.calibration_save_extrinsics()
        )

    def _calibration_load_intrinsics(self) -> object:
        return self.backend.calibration_load_intrinsics()

    def _calibration_load_extrinsics(self) -> object:
        return self.backend.calibration_load_extrinsics()

    def _calibration_apply_bundle(self) -> object:
        confirmed = bool(
            getattr(self.calibration, "_calibration_quality_warning_confirmed", False)
        )
        return (
            self.backend.calibration_apply_bundle(quality_warning_confirmed=True)
            if confirmed
            else self.backend.calibration_apply_bundle()
        )

    def _measurement_apply_settings(self) -> object:
        return self.backend.apply_measurement_settings(self.measurement.settings_payload())

    def _open_baseline_yaw90(self) -> None:
        self._select_context("processing.alignment")
        self.alignment.open_baseline_yaw90()

    def _measurement_save_settings(self) -> object:
        applied = self.backend.apply_measurement_settings(
            self.measurement.settings_payload()
        )
        if applied is False:
            raise RuntimeError("measurement settings apply was rejected")
        return self.backend.save_measurement_settings()

    def _settings_apply(self) -> object:
        # The NTRIP password field lives only on this workspace widget, never
        # in settings_payload()'s JSON-safe dict (see NetworkConfig /
        # ntrip_credentials.py). It needs its own explicit handoff here,
        # where both this workspace and the backend are in scope.
        payload = self.settings_workspace.settings_payload()
        if bool(getattr(self.settings_workspace, "_gnss_network_password_explicit", False)):
            network = payload["gnss_operation"]["network"]
            password_applied = self.backend.set_gnss_ntrip_session_password(
                self.settings_workspace.gnss_network_password_edit.text(),
                caster_host=str(network.get("caster_host", "")),
                mountpoint=str(network.get("mountpoint", "")),
                username=str(network.get("username", "")),
            )
            if password_applied is False:
                raise RuntimeError("NTRIP session password apply was rejected")
        result = self.backend.apply_workstation_system_settings(payload)
        if result is not False:
            self.settings_workspace.gcs_settings_applied()
        return result

    def _settings_save(self) -> object:
        applied = self._settings_apply()
        if applied is False:
            raise RuntimeError("system settings apply was rejected")
        return self.backend.save_workstation_system_settings()

    def _calibration_apply_setup(self) -> object:
        return self.backend.calibration_apply_setup(self.calibration.setup_payload())

    def _calibration_save_setup(self) -> object:
        self.backend.calibration_apply_setup(self.calibration.setup_payload())
        return self.backend.calibration_save_setup()

    def _alignment_scan_sources(self) -> object:
        return self.backend.alignment_scan_sources()

    def _alignment_start_sampling(self) -> object:
        return self.backend.alignment_start_sampling()

    def _alignment_stop_sampling(self) -> object:
        return self.backend.alignment_stop_sampling()

    def _alignment_save_profile(self) -> object:
        return self.backend.alignment_save_profile()

    def _alignment_load_profile(self) -> object:
        return self.backend.alignment_load_profile()

    def _alignment_swap_pixhawks(self) -> object:
        return self.backend.alignment_swap_pixhawks()

    def _advanced_wiris_send(self) -> object:
        return self.backend.advanced_send_wiris_command(
            str(self.advanced.wiris_target_combo.currentData() or "both"),
            self.advanced.wiris_command_edit.text(),
            str(self.advanced.wiris_terminator_combo.currentData() or "\n"),
        )

    def _advanced_zoom(self, action: str) -> object:
        level = self.advanced.zoom_level_spin.value() if action == "set" else None
        return self.backend.advanced_send_zoom(
            str(self.advanced.zoom_target_combo.currentData() or "both"),
            action,
            level,
        )

    def _advanced_watch_add_mavlink(self) -> object:
        result = self.backend.advanced_add_custom_mavlink_watch(
            self.advanced.watch_name_edit.text(),
            self.advanced.watch_message_edit.text(),
            self.advanced.watch_field_edit.text(),
        )
        self.advanced._refresh_custom_watch_selector()
        return result

    def _advanced_watch_discover_mavlink(self) -> object:
        result = self.backend.advanced_discover_custom_mavlink_watch()
        self.advanced._refresh_custom_watch_selector()
        return result

    def _advanced_watch_remove(self) -> object:
        key = str(self.advanced.watch_remove_combo.currentData() or "")
        result = self.backend.advanced_remove_custom_mavlink_watch(key)
        self.advanced._refresh_custom_watch_selector()
        return result

    def _advanced_baseline_scan(self) -> object:
        result = self.backend.advanced_refresh_baseline_fields()
        self.advanced.apply_baseline_snapshot(result)
        return result

    def _advanced_px4_refresh_mag(self) -> object:
        return self.backend.advanced_refresh_px4_mag(self.advanced._selected_px4_side(), read_params=True)

    def _advanced_px4_refresh_attitude(self) -> object:
        return self.backend.advanced_refresh_px4_attitude_cal(
            self.advanced._selected_px4_side(), read_params=True
        )

    def _advanced_px4_shell(self) -> object:
        return self.backend.advanced_open_px4_shell(self.advanced._selected_px4_side())

    def _advanced_px4_apply_mag(self) -> object:
        return self.backend.advanced_apply_px4_mag_priorities(
            self.advanced._selected_px4_side(), self.advanced.px4_priority_payload()
        )

    def _advanced_px4_save_mag(self) -> object:
        return self.backend.advanced_save_px4_mag_params(self.advanced._selected_px4_side())

    def _advanced_px4_reboot(self) -> object:
        return self.backend.advanced_reboot_px4(self.advanced._selected_px4_side())

    def _advanced_preview_refresh(self) -> object:
        result = self.backend.advanced_refresh_calibration_preview()
        self.advanced.apply_preview_snapshot(result)
        return result

    def _advanced_media_open_video(self) -> object:
        return self.advanced.media_open_video()

    def _refresh_from_status(self, snapshot: object) -> None:
        if not isinstance(snapshot, dict):
            snapshot = self.status_adapter.model.snapshot()
        for key, indicator in self.status_widgets.items():
            indicator.set_status(snapshot.get(key))
        recording = snapshot.get("recording")
        recording_state = recording.state if recording else "IDLE"
        recording_locked = recording_state in {"ACTIVE", "FINALIZING"}
        panel = getattr(self.backend, "panel", self.backend)
        stus_operation = getattr(panel, "_camera_sync_stus_operation", None)
        clock_change_active = (
            getattr(panel, "wiris_time_sync_thread", None) is not None
            or (
                isinstance(stus_operation, dict)
                and bool(stus_operation.get("active"))
            )
        )
        automatic_recording = bool(
            getattr(panel, "_automatic_session_recording", False)
        )
        camera_recovery_allowed = not recording_locked or automatic_recording
        source_connection_allowed = not recording_locked or automatic_recording
        # These controls are safety gates shared by several hidden pages, so
        # keep their enabled state current without rebuilding those pages.
        self.measurement.refresh_run_controls(snapshot, panel)
        rtsp_operation_active = any(
            getattr(panel, attribute, None) is not None
            for attribute in ("_rtsp_reactivation_side", "rtsp_enable_thread", "rtsp_check_thread")
        )
        for command_id in (
            "camera.swap",
            "camera.save_settings",
        ):
            button = self.camera.operation_buttons.get(command_id)
            if button is not None:
                button.setEnabled(not recording_locked)
        for command_id in ("camera.reactivate_left", "camera.reactivate_right"):
            button = self.camera.operation_buttons.get(command_id)
            if button is not None:
                button.setEnabled(camera_recovery_allowed and not rtsp_operation_active)
        time_set_button = self.time_workspace.operation_buttons.get("time.set_pc")
        if time_set_button is not None:
            time_set_button.setEnabled(not clock_change_active)
        swap_button = self.alignment.operation_buttons.get("alignment.swap_pixhawks")
        if swap_button is not None:
            swap_button.setEnabled(not recording_locked)
        reset_level_button = self.alignment.operation_buttons.get("pixhawk.reset_level_calibration")
        self.commands.set_enabled("camera.toggle", not recording_locked)
        self.commands.set_enabled("camera.auto_connect", not recording_locked)
        self.commands.set_enabled("camera.swap", not recording_locked)
        self.commands.set_enabled("camera.save_settings", not recording_locked)
        self.commands.set_enabled("camera.reactivate_left", camera_recovery_allowed and not rtsp_operation_active)
        self.commands.set_enabled("camera.reactivate_right", camera_recovery_allowed and not rtsp_operation_active)
        self.commands.set_enabled("alignment.swap_pixhawks", not recording_locked)
        self.commands.set_enabled("pixhawk.toggle_mavlink", source_connection_allowed)
        pixhawk_state_by_side = {
            side: str(snapshot.get(f"pixhawk.{side}").state).upper()
            for side in ("left", "right")
            if snapshot.get(f"pixhawk.{side}") is not None
        }
        open_sides_reader = getattr(panel, "_mavlink_open_sides", None)
        open_sides = (
            set(open_sides_reader())
            if callable(open_sides_reader)
            else {
                side
                for side, state in pixhawk_state_by_side.items()
                if state in {"LIVE", "CONNECTED", "STARTING"}
            }
        )
        pixhawk_connected = bool(open_sides)
        pixhawk_connecting = getattr(panel, "pixhawk_connection_thread", None) is not None
        pixhawk_active = pixhawk_connected or pixhawk_connecting
        configured_reader = getattr(panel, "_configured_mavlink_sides", None)
        configured_sides = (
            set(configured_reader()) if callable(configured_reader) else {"left", "right"}
        )
        has_disconnected_target = bool(configured_sides - open_sides)
        self.commands.set_enabled(
            "pixhawk.connect_mavlink",
            source_connection_allowed and not pixhawk_connecting and has_disconnected_target,
        )
        self.commands.set_enabled("pixhawk.disconnect_mavlink", source_connection_allowed and pixhawk_active)
        managers = getattr(panel, "px4_mag_managers", {}) or {}
        disarmed_open_sides = {
            side
            for side in open_sides
            if not bool(getattr(managers.get(side), "armed", False))
        }
        level_reset_enabled = (
            bool(open_sides)
            and disarmed_open_sides == open_sides
            and not recording_locked
        )
        self.commands.set_enabled("pixhawk.reset_level_calibration", level_reset_enabled)
        if reset_level_button is not None:
            reset_level_button.setEnabled(level_reset_enabled)
        for side_code, side in (("p1", "left"), ("p2", "right")):
            for calibration in PX4_CALIBRATION_GROUPS:
                if calibration.resettable:
                    self.commands.set_enabled(
                        f"pixhawk.reset_calibration.{side_code}.{calibration.key}",
                        side in disarmed_open_sides
                        and not recording_locked,
                    )
        recovery_active = getattr(panel, "pixhawk_usb_recovery_thread", None) is not None
        for side_code, side in (("p1", "left"), ("p2", "right")):
            self.commands.set_enabled(
                f"pixhawk.recover_eth_mavlink.{side_code}",
                not recording_locked
                and not recovery_active
                and pixhawk_state_by_side.get(side) == "ETH MAVLINK RX STALLED",
            )
        self.commands.set_enabled("time.set_pc", not clock_change_active)
        # Never hide a Measurement start/stop request behind presentation
        # state.  The backend command boundary owns the fail-closed checks and
        # reports why an unsafe lifecycle or writer transition was rejected.
        self.commands.set_enabled("detection.toggle", True)
        manual_record_enabled = (
            not automatic_recording
            and recording_state not in {"FINALIZING", "RECOVERABLE"}
        )
        self.commands.set_enabled("recording.toggle", manual_record_enabled)
        manual_record_button = self.advanced.operation_buttons.get("recording.toggle")
        if manual_record_button is not None:
            manual_record_button.setEnabled(manual_record_enabled)
        camera_state = snapshot.get("camera.left")
        self.commands.set_text("camera.toggle", "Stop preview" if camera_state and camera_state.state in {"LIVE", "STARTING"} else "Preview")
        detection = snapshot.get("detection")
        self.commands.set_text(
            "detection.toggle",
            "측정 종료"
            if detection and detection.state in {"RUNNING", "STARTING"}
            else "Start Measurement",
        )
        self.commands.set_text(
            "recording.toggle",
            "Stop manual recording"
            if recording and recording.state == "ACTIVE" and not automatic_recording
            else "Manual record",
        )
        self.commands.set_text(
            "pixhawk.toggle_mavlink",
            "Disconnect Pixhawk MAVLink" if pixhawk_connected else "Connect Pixhawk MAVLink",
        )

    def _refresh_evidence_from_poll(self, snapshot: object) -> None:
        if not isinstance(snapshot, dict):
            snapshot = self.status_adapter.model.snapshot()
        self._refresh_visible_surfaces(snapshot)
        self.inspector.refresh(self._current_context, self.status_adapter.model)

    def _refresh_visible_surfaces(self, snapshot: dict[str, RuntimeStatus]) -> None:
        """Refresh only UI surfaces that can currently be observed.

        Camera frames have their own signals, while status evidence arrives at
        4 Hz.  Rebuilding every hidden table on every status tick caused
        avoidable UI-thread work and repeated file scans during long runs.
        """

        container = self.workspace_host.currentWidget()
        current = container.widget() if isinstance(container, QtWidgets.QScrollArea) else container
        refresh = getattr(current, "refresh", None)
        if callable(refresh):
            refresh(snapshot)
        comparison = self.alignment.optical_pose_pane.live_reference
        if current is not self.alignment and comparison.is_expanded and comparison.live_rt_group.isVisible():
            self.alignment.refresh_rt_comparison()
        if self.diagnostics_dock.isVisible():
            self.diagnostics.refresh(snapshot)

    def _show_command_error(self, command_id: str, message: str) -> None:
        label = self.commands.action(command_id).text() if command_id in self.commands._actions else command_id
        self.statusBar().showMessage(f"{label}: {message}", 5000)
        # A 5-second status-bar message is easy to miss; the Diagnostics log
        # is where the operator looks when "nothing happened".
        panel = getattr(self.backend, "panel", None)
        logger = getattr(panel, "_log", None)
        if callable(logger):
            try:
                logger(f"[명령] {label} 실패: {message}")
            except Exception:
                pass

    def _show_command_accepted(self, command_id: str, _result: object) -> None:
        label = self.commands.action(command_id).text() if command_id in self.commands._actions else command_id
        self.statusBar().showMessage(f"{label}: started", 3000)

    def showEvent(self, event: QtGui.QShowEvent) -> None:  # noqa: N802
        super().showEvent(event)
        # QSettings can restore Measurement as the current page before the
        # scroll area has a real viewport size. Refit after the top-level
        # window is shown so the preview does not retain an unconstrained
        # height from that zero-size pass.
        if self._current_context == "processing.measurement":
            QtCore.QTimer.singleShot(0, self.measurement.refresh_preview_layout)

    def resizeEvent(self, event: QtGui.QResizeEvent) -> None:  # noqa: N802
        super().resizeEvent(event)
        if self._current_context == "processing.measurement":
            QtCore.QTimer.singleShot(0, self.measurement.refresh_preview_layout)

    def closeEvent(self, event: QtGui.QCloseEvent) -> None:  # noqa: N802
        if self._closing:
            event.ignore()
            return
        self.alignment.optical_pose_pane.live_reference.close_expanded()
        if self._optical_solver_runtime.busy:
            if self._close_requested_monotonic_s is None:
                self._close_requested_monotonic_s = time.monotonic()
            self._optical_solver_runtime.request_stop()
            self.statusBar().showMessage("Solver 계산 종료를 기다립니다", 3000)
            event.ignore()
            QtCore.QTimer.singleShot(250, self.close)
            return
        if self._optical_auto_runtime.busy:
            now_s = time.monotonic()
            if self._close_requested_monotonic_s is None:
                self._close_requested_monotonic_s = now_s
            self._close_after_optical_pose_auto = True
            self._optical_auto_runtime.request_stop()
            stopped = False
            if now_s - self._close_requested_monotonic_s >= 5.0:
                stopped = self._optical_auto_runtime.force_stop(wait_ms=500)
            if not stopped:
                self.statusBar().showMessage("Waiting for optical-pose analysis to finish", 3000)
                event.ignore()
                QtCore.QTimer.singleShot(250, self.close)
                return
        self._closing = True
        for scroll in self.workspace_scrolls.values():
            workspace = scroll.widget()
            dispose = getattr(workspace, "dispose_view_resources", None)
            if callable(dispose):
                dispose()
        if not bool(self.backend.shutdown_for_close()):
            event.ignore()
            self._closing = False
            QtCore.QTimer.singleShot(250, self.close)
            return
        self._save_ui_state()
        self.status_adapter.stop()
        self._close_requested_monotonic_s = None
        super().closeEvent(event)
