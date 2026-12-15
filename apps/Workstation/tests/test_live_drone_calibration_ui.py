"""Live display subscriptions, explicit commands and truthful same-pair evidence."""
from __future__ import annotations

import copy
import math
import pytest
from PyQt5 import QtCore, QtGui, QtWidgets, QtTest
from Workstation.workspace_views.calibration_parts.live_drone import LiveDroneCalibrationPane
from Workstation.workspace_views.calibration_parts.contracts import PreviewChannel
from Workstation.workstation_core.stereo import DetectionObservation


@pytest.fixture(scope="module", autouse=True)
def application():
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(["live-drone-ui", "-platform", "offscreen"])
    yield app


class Source(QtCore.QObject):
    frame_changed = QtCore.pyqtSignal(str, QtGui.QImage, object)
    detection_changed = QtCore.pyqtSignal(str, object)
    stats_changed = QtCore.pyqtSignal(str, object)
    cleared = QtCore.pyqtSignal()
    changed = QtCore.pyqtSignal()


def _snapshot():
    return {
        "state": "COLLECTING", "status": "실시간 관측 수집 중",
        "can_start": False, "can_stop": True, "can_save": False, "can_use": False,
        "source": {"endpoint": "udp:drone", "system_id": 3, "component_id": 1,
                   "receiver": "GPS1", "fix": "RTK_FIXED", "age_s": .125,
                   "frozen": False, "time_basis": "app_receive_monotonic"},
        "counts": {"collected": 25, "accepted": 20, "rejected": 3, "pending": 2},
        "training": {"model_id": "training-model-1", "sample_count": 12, "heldout_count": 8,
                     "reprojection_px": 3.2, "range_mae_m": 1.1, "position_rmse_m": 1.5},
        "reference": {"valid": True, "pair_id": "evaluation-pair-26", "left_frame_id": "left:7:31",
                      "right_frame_id": "right:8:32", "model_id": "evaluation-model-2",
                      "time_s": 123.5, "age_s": .25, "gnss_ned_m": [10, 2, -3],
                      "vision_ned_m": [10.5, 1.5, -2.9], "gnss_range_m": 380.,
                      "vision_range_m": 381.25, "range_error_m": 1.25,
                      "position_error_m": math.sqrt(.51), "reason": ""},
    }


def _pane(state=None):
    state = _snapshot() if state is None else state
    source = Source()
    sent = []
    reads = []
    def read():
        reads.append(1)
        return copy.deepcopy(state)
    producers = {side: Source() for side in ("left", "right")}
    source.frame_changed.connect(lambda side, image, metadata: producers[side].frame_changed.emit(side, image, metadata))
    source.detection_changed.connect(lambda side, value: producers[side].detection_changed.emit(side, value))
    source.stats_changed.connect(lambda side, value: producers[side].stats_changed.emit(side, value))
    channels = tuple(PreviewChannel(side, producers[side].frame_changed, producers[side].detection_changed, producers[side].stats_changed)
                     for side in ("left", "right"))
    view = LiveDroneCalibrationPane(submit=lambda action, payload: sent.append((action, copy.deepcopy(payload))),
                                     read_snapshot=read, changed=source.changed,
                                     preview_channels=channels, preview_cleared=source.cleared)
    return view, state, source, sent, reads


def _image(color):
    image = QtGui.QImage(160, 90, QtGui.QImage.Format_RGB888)
    image.fill(QtGui.QColor(color))
    return image


def test_empty_state_has_no_fabricated_zero_errors_or_offline_inputs():
    view, state, source, sent, reads = _pane({})
    try:
        assert not view.start_button.isEnabled()
        assert not view.stop_button.isEnabled()
        assert not view.save_button.isEnabled()
        assert not view.use_button.isEnabled()
        assert not hasattr(view, "measurement_edit")
        assert not hasattr(view, "gnss_edit")
        assert "수집 --" in view.counts_label.toolTip()
        assert "age --" in view.source_label.toolTip()
        assert "None" not in view.source_label.toolTip()
        assert not view.reuse_group.isChecked()
        for row in range(2):
            assert all(view.reference_table.item(row, col).text() == "--" for col in (1, 2, 3))
        assert sent == []
    finally:
        view.close()


def test_live_frames_and_detections_continue_after_collection_stop():
    view, state, source, sent, reads = _pane()
    try:
        source.frame_changed.emit("left", _image("red"), {"frame_id": "preview-left-100"})
        assert view.previews["left"]._image.pixelColor(0, 0) == QtGui.QColor("red")
        assert view.previews["right"]._image is None
        detection = DetectionObservation(camera="left", timestamp_s=1., width=160, height=90,
                                         x1=10., y1=20., x2=30., y2=40., confidence=.8,
                                         class_id=3, class_name="drone")
        source.detection_changed.emit("left", detection)
        assert view.previews["left"]._detection is detection
        view.stop_button.click()
        assert sent == [("stop", {})]
        state.update(state="REVIEW", can_stop=False, can_start=True, can_save=True)
        view.refresh()
        source.frame_changed.emit("right", _image("green"), {"frame_id": "preview-right-101"})
        assert view.previews["right"]._image.pixelColor(0, 0) == QtGui.QColor("green")
        assert view.start_button.isEnabled()
        assert view.save_button.isEnabled()
        assert "evaluation-pair-26" in view.reference_identity_label.toolTip()
        assert "preview-right-101" not in view.reference_identity_label.toolTip()
    finally:
        view.close()


def test_reference_is_separate_from_training_with_frame_model_time_and_signed_error():
    view, state, source, sent, reads = _pane()
    try:
        assert "training-model-1" in view.training_label.toolTip()
        assert "별도 검증 표본 8" in view.training_label.toolTip()
        identity = view.reference_identity_label.toolTip()
        for value in ("evaluation-pair-26", "evaluation-model-2", "left:7:31", "right:8:32", "123.500s", "0.250s"):
            assert value in identity
        assert view.reference_table.item(0, 1).text() == "[10.000, 2.000, -3.000]"
        assert view.reference_table.item(0, 3).text() == "0.714m"
        assert view.reference_table.item(1, 3).text() == "+1.250m"
        state["reference"]["range_error_m"] = -1.25
        view.refresh()
        assert view.reference_table.item(1, 3).text() == "-1.250m"
        assert "SYS/COMP 3/1" in view.source_label.toolTip()
        assert "GPS1" in view.source_label.toolTip()
    finally:
        view.close()


def test_invalid_reference_clears_old_numbers_without_zeroing_training():
    view, state, source, sent, reads = _pane()
    try:
        state["reference"].update(valid=False, reason="GNSS 기준 시각이 맞지 않습니다.")
        view.refresh()
        for row in range(2):
            assert all(view.reference_table.item(row, col).text() == "--" for col in (1, 2, 3))
        assert "시각이 맞지" in view.reference_reason_label.toolTip()
        assert "1.100m" in view.training_label.toolTip()
    finally:
        view.close()


def test_primary_actions_are_explicit_and_saved_file_loading_does_not_apply(monkeypatch):
    state = _snapshot()
    state.update(can_start=True, can_stop=False, can_save=True, can_use=True)
    view, state, source, sent, reads = _pane(state)
    try:
        view.start_button.click()
        assert sent[-1] == ("start", {})
        monkeypatch.setattr(QtWidgets.QFileDialog, "getSaveFileName", lambda *a: ("/out/live.json", ""))
        view.save_button.click()
        assert sent[-1] == ("save", {"path": "/out/live.json"})
        view.reuse_group.setChecked(True)
        monkeypatch.setattr(QtWidgets.QFileDialog, "getOpenFileName", lambda *a: ("/in/saved.json", ""))
        view.load_button.click()
        assert sent[-1] == ("load", {"path": "/in/saved.json"})
        assert not any(action == "use" for action, _ in sent)
        view.use_button.click()
        assert sent[-1] == ("use", {})
    finally:
        view.close()


def test_changed_signal_coalesces_status_refresh_but_not_camera_frames():
    view, state, source, sent, reads = _pane()
    try:
        assert len(reads) == 1
        for i in range(50):
            state["counts"]["collected"] = i
            source.changed.emit()
        assert len(reads) == 1
        source.frame_changed.emit("left", _image("blue"), {})
        assert view.previews["left"]._image.pixelColor(0, 0) == QtGui.QColor("blue")
        QtTest.QTest.qWait(350)
        assert len(reads) == 2
        assert "수집 49" in view.counts_label.toolTip()
    finally:
        view.close()


def test_dispose_disconnects_only_view_signals_and_preserves_source():
    view, state, source, sent, reads = _pane()
    source.frame_changed.emit("left", _image("red"), {})
    before = view.previews["left"]._image.pixelColor(0, 0)
    received = []
    source.frame_changed.connect(lambda *args: received.append(args))
    source.changed.emit()
    assert view._refresh_timer.isActive()
    view.dispose_view_resources()
    view.dispose_view_resources()
    try:
        assert not view._refresh_timer.isActive()
        assert view._connections == []
        source.frame_changed.emit("left", _image("green"), {})
        source.cleared.emit()
        source.changed.emit()
        QtWidgets.QApplication.processEvents()
        assert view.previews["left"]._image.pixelColor(0, 0) == before
        assert len(received) == 1
        assert len(reads) == 1
        assert sent == []
    finally:
        view.close()


def test_camera_clear_preserves_numeric_pair_identity():
    view, state, source, sent, reads = _pane()
    try:
        source.frame_changed.emit("left", _image("red"), {})
        source.cleared.emit()
        assert view.previews["left"]._image is None
        assert "evaluation-pair-26" in view.reference_identity_label.toolTip()
    finally:
        view.close()


def test_live_status_and_rollover_updates_keep_controls_and_table_geometry():
    view, state, source, sent, reads = _pane()
    try:
        view.resize(1100, 900)
        view.show()
        QtWidgets.QApplication.processEvents()
        view.reference_table.setColumnWidth(1, 201)
        before = (view.start_button.geometry(), view.stop_button.geometry(), view.save_button.geometry(),
                  view.source_label.height(), view.reference_table.columnWidth(1), view.preview_pair.geometry())
        for number in (9.999, 10., -1000.125):
            state["status"] = "이것은 긴 소스 오류 메시지입니다. " * 40
            state["source"]["endpoint"] = "/very/long/device/" * 40
            state["source"]["frozen"] = True
            state["reference"]["range_error_m"] = number
            view.refresh()
            QtWidgets.QApplication.processEvents()
        after = (view.start_button.geometry(), view.stop_button.geometry(), view.save_button.geometry(),
                 view.source_label.height(), view.reference_table.columnWidth(1), view.preview_pair.geometry())
        assert after == before
        assert "위치 반복" in view.source_label.toolTip()
        assert "긴 소스 오류" in view.status_label.toolTip()
        assert sent == []
    finally:
        view.close()


def test_source_read_failure_keeps_stop_available_and_hides_stale_errors():
    state = _snapshot()
    failing = [False]
    def read():
        if failing[0]:
            raise RuntimeError("source unavailable")
        return state
    view = LiveDroneCalibrationPane(submit=lambda *a: None, read_snapshot=read)
    try:
        failing[0] = True
        view.refresh()
        assert view.stop_button.isEnabled()
        assert not view.save_button.isEnabled()
        assert "source unavailable" in view.status_label.toolTip()
        assert view.reference_table.item(1, 3).text() == "--"
    finally:
        view.close()


def test_compact_live_controls_previews_and_reference_fit_without_opening_details():
    view, state, source, sent, reads = _pane()
    try:
        view.resize(900, 540)
        view.show()
        QtWidgets.QApplication.processEvents()
        assert view.height() == 540
        assert not view.details_content.isVisible()
        assert view.start_button.isVisible()
        assert view.stop_button.isVisible()
        assert view.save_button.isVisible()
        assert view.preview_pair.isVisible()
        assert view.reference_table.isVisible()
        assert view.reference_table.geometry().bottom() < view.height()
        assert view.latest_error_label.geometry().bottom() < view.preview_host.geometry().top()
        assert all(preview.maximum_image_height == 200 for preview in view.previews.values())
        assert "0.714m" in view.latest_error_label.text()
        assert "+1.250m" in view.latest_error_label.text()
        view.details_toggle.click()
        assert view.details_content.isVisible()
        assert view.training_label.isVisible()
        assert "evaluation-model-2" in view.reference_identity_label.toolTip()
        source.frame_changed.emit("left", _image("blue"), {})
        assert view.previews["left"]._image.pixelColor(0, 0) == QtGui.QColor("blue")
        assert sent == []
    finally:
        view.close()


def test_operator_labels_translate_backend_states_and_do_not_dump_dicts():
    state = _snapshot()
    state["status"] = {"debug": "raw backend mapping"}
    state["reference"]["reason"] = {"backend": "not operator text"}
    state["selected_profile"] = {"id": "profile-one", "status": "SESSION_ESTIMATED"}
    view, state, source, sent, reads = _pane(state)
    try:
        view.resize(900, 540)
        view.show()
        QtWidgets.QApplication.processEvents()
        assert "COLLECTING" not in view.status_label.text()
        assert "수집 중" in view.status_label.text()
        assert "raw backend mapping" not in view.status_label.toolTip()
        assert "RTK_FIXED" not in view.source_label.text()
        assert "RTK FIX" in view.source_label.text()
        assert "app_receive_monotonic" not in view.source_label.toolTip()
        assert "PC 수신 시각" in view.source_label.toolTip()
        assert "최대 1.5s" in view.source_label.toolTip()
        assert "SESSION_ESTIMATED" not in view.profile_label.toolTip()
        assert "수집 구간 추정" in view.profile_label.toolTip()
        assert "backend mapping" not in view.latest_error_label.toolTip()
    finally:
        view.close()
