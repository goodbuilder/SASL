"""Live Drone GNSS calibration view; camera and fit resources stay source-owned.

Preview overlays are the latest display stream. Reference errors are independently
identified by paired native frame IDs, model version and GNSS reference time.
The view never computes calibration, pairs detections, or mutates active K/D.
"""
from __future__ import annotations

import copy
import math
import re
from collections.abc import Callable, Mapping
from PyQt5 import QtCore, QtGui, QtWidgets
from Workstation.ui.designer import load_form
from Workstation.workspace_views.camera_preview import CameraPreview, CameraPreviewPair


class _PreviewReceiver(QtCore.QObject):
    def __init__(self, owner, side):
        super().__init__(owner)
        self._owner = owner
        self._side = side

    @QtCore.pyqtSlot(str, QtGui.QImage, object)
    def frame(self, _label, image, metadata):
        if not self._owner._disposed:
            if image.isNull():
                self._owner.previews[self._side].clear()
            else:
                self._owner.previews[self._side].set_frame(QtGui.QImage(image), metadata)

    @QtCore.pyqtSlot(str, object)
    def detection(self, _label, value):
        if not self._owner._disposed:
            self._owner.previews[self._side].set_detection(value)

    @QtCore.pyqtSlot(str, object)
    def stats(self, _label, value):
        if not self._owner._disposed:
            self._owner.previews[self._side].set_metadata(value)


class LiveDroneCalibrationPane(QtWidgets.QWidget):
    """Start/stop/save intent and bounded live evidence, without source ownership."""

    def __init__(self, *, submit: Callable[[str, Mapping], object],
                 read_snapshot: Callable[[], Mapping], changed=None,
                 preview_channels=(), preview_cleared=None, parent=None):
        super().__init__(parent)
        if not callable(submit) or not callable(read_snapshot):
            raise TypeError("Live drone calibration requires command and snapshot callbacks")
        self._submit = submit
        self._read_snapshot = read_snapshot
        self._snapshot = {}
        self._disposed = False
        self._connections = []
        self._receivers = []
        load_form("live_drone_calibration.ui", self)
        self.commandsLayout.setStretchFactor(self.status_label, 1)
        self.liveDroneLayout.setAlignment(QtCore.Qt.AlignTop)
        self.liveDroneLayout.setSpacing(2)
        self.liveDroneLayout.setContentsMargins(0, 0, 0, 0)
        self.preview_host.setSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Fixed)
        self._refresh_timer = QtCore.QTimer(self)
        self._refresh_timer.setSingleShot(True)
        self._refresh_timer.setInterval(250)
        self._refresh_timer.timeout.connect(self.refresh)
        for label, lines in ((self.status_label, 1), (self.source_label, 1),
                             (self.counts_label, 1), (self.latest_error_label, 1), (self.training_label, 2),
                             (self.reference_identity_label, 2), (self.reference_reason_label, 1),
                             (self.profile_label, 2)):
            label.setTextFormat(QtCore.Qt.PlainText)
            label.setSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Fixed)
            label.setFixedHeight(label.fontMetrics().height() * lines + 6)
            label.installEventFilter(self)
        self.preview_pair = CameraPreviewPair(self.preview_host)
        self.preview_pair.setObjectName("liveDronePreviewPair")
        self.previews = {}
        for side in ("left", "right"):
            preview = CameraPreview(side, crop_to_fill=False, lock_chrome_height=True,
                                    lock_image_aspect=True, maximum_image_height=200)
            # Preserve the shared preview style selector and full image cap.
            preview.setProperty("liveCalibrationSide", side)
            preview.meta.hide()
            self.preview_pair.addWidget(preview)
            self.previews[side] = preview
        self.preview_layout.addWidget(self.preview_pair)
        for channel in tuple(preview_channels):
            side = str(getattr(channel, "side", ""))
            if side not in self.previews:
                raise ValueError(f"Unsupported live preview side: {side}")
            receiver = _PreviewReceiver(self, side)
            self._receivers.append(receiver)
            for name, slot in (("frame_changed", receiver.frame),
                               ("detection_changed", receiver.detection),
                               ("stats_changed", receiver.stats)):
                self._connect(getattr(channel, name, None), slot)
        self._connect(preview_cleared, self._clear_previews)
        self._connect(changed, self.schedule_refresh)
        table = self.reference_table
        table.setRowCount(2)
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(("항목 · 공통 NED 원점", "GNSS 기준", "보정 후보 영상", "오차"))
        table.verticalHeader().hide()
        table.verticalHeader().setDefaultSectionSize(max(20, table.fontMetrics().height() + 4))
        table.setWordWrap(False)
        table.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        header = table.horizontalHeader()
        header.setSectionResizeMode(QtWidgets.QHeaderView.Interactive)
        header.setStretchLastSection(True)
        for column, width in enumerate((170, 225, 225, 130)):
            table.setColumnWidth(column, width)
        for row in range(2):
            for column in range(4):
                item = QtWidgets.QTableWidgetItem("--")
                item.setFlags(QtCore.Qt.ItemIsEnabled)
                table.setItem(row, column, item)
        table.item(0, 0).setText("N/E/D 위치 m")
        table.item(0, 0).setToolTip("동일 원점의 NED 위치 [북쪽, 동쪽, 아래쪽], 단위 m")
        table_height = header.sizeHint().height() + 2 * table.verticalHeader().defaultSectionSize() + 2 * table.frameWidth()
        table.setMinimumHeight(table_height)
        table.setMaximumHeight(table_height)
        table.item(1, 0).setText("기준선 중점 거리 m")
        self.details_content.hide()
        self.details_toggle.toggled.connect(self.details_content.setVisible)
        self.details_toggle.toggled.connect(lambda checked: self.details_toggle.setArrowType(QtCore.Qt.DownArrow if checked else QtCore.Qt.RightArrow))
        self.reuse_content.hide()
        self.reuse_group.toggled.connect(self.reuse_content.setVisible)
        self.reuse_group.toggled.connect(lambda checked: self.reuse_group.setArrowType(QtCore.Qt.DownArrow if checked else QtCore.Qt.RightArrow))
        self.start_button.clicked.connect(lambda: self._command("start"))
        self.stop_button.clicked.connect(lambda: self._command("stop"))
        self.save_button.clicked.connect(self._save)
        self.load_button.clicked.connect(self._load)
        self.use_button.clicked.connect(lambda: self._command("use"))
        self.refresh()

    def _connect(self, signal, receiver):
        connect = getattr(signal, "connect", None)
        if callable(connect):
            connect(receiver)
            self._connections.append((signal, receiver))

    @QtCore.pyqtSlot()
    def schedule_refresh(self, *unused):
        if not self._disposed and not self._refresh_timer.isActive():
            self._refresh_timer.start()

    @QtCore.pyqtSlot()
    def refresh(self, *unused):
        if self._disposed:
            return
        try:
            self.apply_snapshot(self._read_snapshot())
        except Exception as exc:
            can_stop = bool(self._snapshot.get("can_stop"))
            self.apply_snapshot({"state": "ERROR", "status": f"상태 읽기 실패: {exc}",
                                 "can_stop": can_stop,
                                 "reference": {"valid": False, "reason": "기준 비교 상태를 읽지 못했습니다."}})

    def _command(self, action, payload=None):
        if self._disposed:
            return
        try:
            self._submit(action, dict(payload or {}))
        except Exception as exc:
            self._text(self.status_label, f"명령 실패: {exc}")
            return
        self.refresh()

    def _save(self):
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "실시간 드론 보정 파일 저장", "live_drone_calibration.json", "JSON (*.json)")
        if path:
            self._command("save", {"path": path})

    def _load(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "저장된 보정 파일 불러오기", "", "JSON (*.json)")
        if path:
            self._command("load", {"path": path})

    @staticmethod
    def _number(value, suffix="", signed=False):
        try:
            if value is None or isinstance(value, bool):
                return "--"
            value = float(value)
            if not math.isfinite(value):
                return "--"
            return (f"{value:+.3f}" if signed else f"{value:.3f}") + suffix
        except (ValueError, TypeError):
            return "--"

    @staticmethod
    def _count(value):
        try:
            if isinstance(value, bool) or value is None or float(value) < 0 or not float(value).is_integer():
                return "--"
            return str(int(value))
        except (ValueError, TypeError, OverflowError):
            return "--"

    @classmethod
    def _vector(cls, value):
        if not isinstance(value, (list, tuple)) or len(value) != 3:
            return "--"
        parts = [cls._number(v) for v in value]
        return "--" if "--" in parts else "[" + ", ".join(parts) + "]"

    @staticmethod
    def _elide(label, text):
        width = max(80, label.width())
        label.setText("\n".join(label.fontMetrics().elidedText(line, QtCore.Qt.ElideRight, width) for line in text.split("\n")))

    @classmethod
    def _text(cls, label, value, *, detail=None):
        text = str(value)
        label.setProperty("liveDroneFullText", text)
        label.setToolTip(text if detail is None else str(detail))
        cls._elide(label, text)

    def eventFilter(self, watched, event):
        if event.type() == QtCore.QEvent.Resize and isinstance(watched, QtWidgets.QLabel):
            text = watched.property("liveDroneFullText")
            if text is not None:
                self._elide(watched, str(text))
        return super().eventFilter(watched, event)

    @staticmethod
    def _scalar_text(value):
        return str(value) if isinstance(value, (str, int, float)) and not isinstance(value, bool) else "--"

    @staticmethod
    def _operator_text(value, fallback="상태 확인 필요"):
        if not isinstance(value, str) or not value.strip():
            return fallback
        value = value.strip()
        labels = {"IDLE": "대기", "COLLECTING": "수집 중", "FITTING": "보정 계산 중",
                  "WAITING": "입력 대기", "STOPPING": "수집 종료 정리 중", "STOPPED": "수집 종료",
                  "READY": "저장 가능", "REVIEW": "결과 검토", "PAUSED": "일시 정지",
                  "ERROR": "확인 필요", "ACTIVE": "파일 연결됨", "RESTORED": "기존 파일 연결됨",
                  "ESTIMATED": "추정 결과", "SESSION_ESTIMATED": "수집 구간 추정 · 다시 확인 필요",
                  "SYNC_UNVERIFIED": "시각 정렬 확인 필요", "NO_DATA": "입력 없음"}
        if value in labels:
            return labels[value]
        if re.fullmatch(r"[A-Za-z][A-Za-z0-9]*_[A-Za-z0-9_]+", value) or re.fullmatch(r"[A-Z][A-Z0-9_]+", value):
            return fallback
        return value

    @staticmethod
    def _fix_text(value):
        labels = {"0": "Fix 없음", "1": "Fix 없음", "2": "2D Fix", "3": "3D Fix", "4": "DGPS",
                  "5": "RTK FLOAT", "6": "RTK FIX", "RTK_FIXED": "RTK FIX", "RTK_FLOAT": "RTK FLOAT",
                  "NO_FIX": "Fix 없음", "3D_FIX": "3D Fix", "UNKNOWN": "Fix 미확인"}
        if value is None or isinstance(value, (Mapping, list, tuple)):
            return "--"
        return labels.get(str(value), LiveDroneCalibrationPane._operator_text(str(value), "Fix 확인 필요"))

    @staticmethod
    def _time_basis(value):
        labels = {"app_receive_monotonic": "PC 수신 시각 · 추정", "app-receive": "PC 수신 시각 · 추정",
                  "rtcp-ntp": "카메라 NTP 시각", "gps_utc": "GNSS UTC 시각"}
        return labels.get(value, "시각 기준 확인 필요") if isinstance(value, str) else "시각 기준 확인 필요"

    def apply_snapshot(self, snapshot):
        if not isinstance(snapshot, Mapping):
            raise TypeError("Live drone calibration snapshot must be a mapping")
        self._snapshot = copy.deepcopy(dict(snapshot))
        source = snapshot.get("source") or {}
        counts = snapshot.get("counts") or {}
        training = snapshot.get("training") or {}
        reference = snapshot.get("reference") or {}
        state = self._operator_text(snapshot.get("state"), "대기")
        status = self._operator_text(snapshot.get("status"), "카메라·객체 인식·드론 GNSS를 준비하세요.")
        self._text(self.status_label, f"{state} · {status}")
        frozen = source.get("frozen")
        frozen_text = "위치 반복 감지" if frozen else ("반복 감지 없음" if frozen is False else "반복 상태 미확인")
        fix = self._fix_text(source.get("fix"))
        receiver = self._scalar_text(source.get("receiver"))
        source_short = f"드론 {receiver} · {fix} · age {self._number(source.get('age_s'), 's')}"
        if frozen:
            source_short += " · 위치 반복"
        source_detail = (f"드론 GNSS: {self._scalar_text(source.get('endpoint'))} · SYS/COMP {self._scalar_text(source.get('system_id'))}/{self._scalar_text(source.get('component_id'))} · {receiver}\n"
                         f"Fix {fix} · age {self._number(source.get('age_s'), 's')} · {frozen_text} · 시각 기준 {self._time_basis(source.get('time_basis'))}\n"
                         "미리보기는 최신 영상입니다. 수치 오차는 아래에 식별된 대응 영상 쌍·모델의 결과입니다. "
                         "PC 수신 시각에 기반한 추정이며, 시각을 둘러싼 GNSS 양측 표본을 기다리는 지연(최대 1.5s)이 있을 수 있습니다.")
        self._text(self.source_label, source_short, detail=source_detail)
        self._text(self.counts_label, " · ".join(f"{label} {self._count(counts.get(key))}" for key, label in (("collected", "수집"), ("accepted", "채택"), ("rejected", "제외"), ("pending", "대기"))))
        self._text(self.training_label,
                   f"보정 모델 {training.get('model_id') or '--'} · 보정 표본 {self._count(training.get('sample_count'))} · 별도 검증 표본 {self._count(training.get('heldout_count'))}\n"
                   f"보정 모델 지표: 재투영 {self._number(training.get('reprojection_px'), 'px')} · 거리 MAE {self._number(training.get('range_mae_m'), 'm')} · 위치 RMSE {self._number(training.get('position_rmse_m'), 'm')}")
        valid = reference.get("valid") is True
        position_error = self._number(reference.get("position_error_m"), "m") if valid else "--"
        range_error = self._number(reference.get("range_error_m"), "m", signed=True) if valid else "--"
        pair = self._scalar_text(reference.get("pair_id"))
        short_pair = pair if len(pair) <= 20 else "…" + pair[-16:]
        summary = f"위치 오차 {position_error} · 거리 오차 {range_error} · 평가 쌍 {short_pair} · age {self._number(reference.get('age_s'), 's')}"
        detail = (f"평가 쌍 {pair} · 모델 {self._scalar_text(reference.get('model_id'))}\n"
                  f"native L {self._scalar_text(reference.get('left_frame_id'))} / R {self._scalar_text(reference.get('right_frame_id'))}\n"
                  f"기준시각 {self._number(reference.get('time_s'), 's')} · age {self._number(reference.get('age_s'), 's')}\n"
                  + self._operator_text(reference.get("reason"), "PC 수신 시각에 정렬한 GNSS와의 추정 비교"))
        self._text(self.latest_error_label, summary, detail=detail)
        self._text(self.reference_identity_label,
                   f"평가 쌍 {reference.get('pair_id') or '--'} · 모델 {reference.get('model_id') or '--'} · 기준시각 {self._number(reference.get('time_s'), 's')} · age {self._number(reference.get('age_s'), 's')}\n"
                   f"native frame: L {reference.get('left_frame_id') or '--'} / R {reference.get('right_frame_id') or '--'}")
        self._text(self.reference_reason_label, self._operator_text(reference.get("reason"), "같은 쌍·GNSS 기준의 추정 비교 결과" if valid else "비교 가능한 새 영상 쌍과 GNSS를 기다립니다."))
        values = ((self._vector(reference.get("gnss_ned_m")), self._vector(reference.get("vision_ned_m")), self._number(reference.get("position_error_m"), "m")),
                  (self._number(reference.get("gnss_range_m"), "m"), self._number(reference.get("vision_range_m"), "m"), self._number(reference.get("range_error_m"), "m", signed=True)))
        for row, cells in enumerate(values):
            for column, value in enumerate(cells, 1):
                text = value if valid else "--"
                item = self.reference_table.item(row, column)
                if item.text() != text:
                    item.setText(text)
                item.setToolTip(text)
        selected = snapshot.get("selected_profile") or {}
        active = snapshot.get("active_profile") or {}
        self._text(self.profile_label,
                   f"저장·사용 후보: {selected.get('id') or '--'} · {self._operator_text(selected.get('status'), '--')}\n"
                   f"연결된 파일: {active.get('id') or '--'} · {self._operator_text(active.get('status'), '--')}")
        for key, button in (("can_start", self.start_button), ("can_stop", self.stop_button),
                            ("can_save", self.save_button), ("can_use", self.use_button)):
            button.setEnabled(bool(snapshot.get(key)))
        self.load_button.setEnabled(bool(snapshot.get("can_load", not snapshot.get("can_stop", False))))

    @QtCore.pyqtSlot()
    def _clear_previews(self, *unused):
        if not self._disposed:
            for preview in self.previews.values():
                preview.clear()

    def dispose_view_resources(self):
        """Retire only view-owned receivers/timer; never stop camera producers."""
        if self._disposed:
            return
        self._disposed = True
        self._refresh_timer.stop()
        for signal, receiver in self._connections:
            try:
                signal.disconnect(receiver)
            except (TypeError, RuntimeError):
                pass
        self._connections.clear()

    def closeEvent(self, event):
        self.dispose_view_resources()
        super().closeEvent(event)
