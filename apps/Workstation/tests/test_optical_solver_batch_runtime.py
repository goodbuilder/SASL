"""The admitted batch computes off-thread and commits only on its Qt owner."""
from __future__ import annotations

import threading
import time

import pytest
from PyQt5 import QtCore, QtWidgets

from Workstation.optical_pose.solver_runtime import OpticalSolverBatchRuntime
from Workstation.workspace_views.optical_pose import OpticalPosePane


def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def drain(owner, timeout=3):
    deadline = time.monotonic() + timeout
    while owner.busy and time.monotonic() < deadline:
        app().processEvents()
        QtCore.QThread.msleep(1)
    assert not owner.busy


def test_batch_result_commits_on_owner_thread_and_retains_all_runs():
    qapp = app()
    events, retired, errors = [], [], []
    owner = OpticalSolverBatchRuntime(
        received=lambda value: events.append((value, QtCore.QThread.currentThread())),
        failed=errors.append, retired=lambda: retired.append(True),
    )

    class Job:
        batch_id = "batch-one"

        def run(self, cancel_event, on_result):
            assert QtCore.QThread.currentThread() is not owner.thread()
            for run in ("first", "second", "failed"):
                on_result(run)

    try:
        first = owner.start(Job())
        drain(owner)
        assert [value for value, _ in events] == ["first", "second", "failed"]
        assert all(thread is owner.thread() for _, thread in events)
        assert retired == [True]
        assert errors == []
        owner.deliver(first, result="late")
        assert len(events) == 3
        assert all(value is None for value in owner.resource_inventory().values())
    finally:
        owner.deleteLater()
        qapp.processEvents()


def test_cancel_preserves_completed_results_and_runtime_can_restart():
    qapp = app()
    started, release = threading.Event(), threading.Event()
    events, errors = [], []
    owner = OpticalSolverBatchRuntime(received=events.append, failed=errors.append, retired=lambda: None)

    class Job:
        batch_id = "cancel-one"

        def run(self, cancel_event, on_result):
            on_result("completed")
            started.set()
            assert release.wait(2)
            on_result("cancelled" if cancel_event.is_set() else "unexpected")

    try:
        task = owner.start(Job())
        assert started.wait(1)
        with pytest.raises(RuntimeError, match="already running"):
            owner.start(Job())
        owner.cancel()
        assert owner.busy
        assert task.thread in owner.resource_inventory().values()
        release.set()
        drain(owner)
        assert events == ["completed", "cancelled"]
        owner.start(Job())
        drain(owner)
        assert events[-1] == "unexpected"
        assert errors == []
    finally:
        release.set()
        if owner.busy:
            owner.cancel()
            drain(owner)
        owner.deleteLater()
        qapp.processEvents()


def test_shutdown_does_not_discard_running_native_call():
    qapp = app()
    started, release = threading.Event(), threading.Event()
    events = []
    owner = OpticalSolverBatchRuntime(received=events.append, failed=lambda error: pytest.fail(error), retired=lambda: None)

    class Job:
        batch_id = "closing"

        def run(self, cancel_event, on_result):
            started.set()
            assert release.wait(2)
            on_result("returned")

    try:
        task = owner.start(Job())
        assert started.wait(1)
        assert owner.force_stop(wait_ms=1) is False
        assert owner.busy and owner.worker_thread is task.thread
        release.set()
        drain(owner)
        assert events == ["returned"]
        with pytest.raises(RuntimeError, match="shutting down"):
            owner.start(Job())
    finally:
        release.set()
        if owner.busy:
            drain(owner)
        owner.deleteLater()
        qapp.processEvents()


def test_source_toolbar_emits_batch_actions_and_updates_rows_without_applying():
    qapp = app()
    pane = OpticalPosePane()
    actions = []
    pane.command_requested.connect(lambda command, payload: actions.append((command, payload)))
    try:
        pane.solveAllSolversButton.click()
        assert actions[-1][0] == "alignment.pose.solve_all"
        assert "annotations" in actions[-1][1]
        pane.set_solver_batch_busy(True, "batch")
        assert not pane.solveAllSolversButton.isEnabled()
        pane.cancelSolverBatchButton.click()
        assert actions[-1][0] == "alignment.pose.cancel_solve_batch"
        pane.set_solver_run_records([
            {"batch_id": "batch", "solver_run_id": "run-a", "method_id": "terrain_pnp", "solver_id": "SQPNP", "status": "SUCCEEDED"},
            {"batch_id": "batch", "solver_run_id": "run-b", "method_id": "terrain_pnp", "solver_id": "IPPE", "status": "INAPPLICABLE", "reason": "nonplanar"},
        ])
        assert pane.solverBatchResults.rowCount() == 2
        pane.solverBatchResults.setCurrentCell(1, 1)
        pane.set_solver_run_records([{"batch_id": "batch", "solver_run_id": "run-a", "method_id": "terrain_pnp", "solver_id": "SQPNP", "status": "SUCCEEDED"}])
        assert pane.solverBatchResults.currentItem().data(QtCore.Qt.UserRole) == "run-b"
        assert pane.solverBatchResults.item(1, 4).text() == "nonplanar"
        pane.set_solver_run_records([{"batch_id": "old", "solver_run_id": "late", "status": "SUCCEEDED"}])
        assert pane.solverBatchResults.rowCount() == 2
        assert pane.apply_payload() is None
        pane.set_solver_batch_busy(False)
        assert pane.solveAllSolversButton.isEnabled()
    finally:
        pane.deleteLater()
        qapp.processEvents()


def test_real_button_routes_prepare_compute_commit_and_cancel_on_owner_thread():
    from types import SimpleNamespace
    from Workstation.tests.workstation_test_support import _FakeBackend, WorkstationMainWindow

    qapp = app()
    backend = _FakeBackend()
    started, release = threading.Event(), threading.Event()
    preparations, commits, compute_threads = [], [], []
    result = SimpleNamespace(to_record=lambda: {
        "batch_id": "ui-batch", "solver_run_id": "ui-run", "method_id": "cloud_gnss",
        "solver_id": "wahba_svd", "status": "SUCCEEDED", "duration_ms": 1.0,
    })

    class Job:
        batch_id = "ui-batch"

        def run(self, cancel_event, on_result):
            compute_threads.append(QtCore.QThread.currentThread())
            started.set()
            assert release.wait(2)
            assert cancel_event.is_set()
            on_result(result)

    def prepare(payload):
        preparations.append((payload, QtCore.QThread.currentThread()))
        return Job()

    def commit(value):
        commits.append((value, QtCore.QThread.currentThread()))
        return {"solver_runs": [value.to_record()]}

    backend.optical_pose_prepare_solver_batch = prepare
    backend.optical_pose_commit_solver_run = commit
    window = WorkstationMainWindow(backend=backend)
    window.status_adapter.stop()
    pane = window.alignment.optical_pose_pane
    try:
        pane.solveAllSolversButton.click()
        assert started.wait(1)
        assert len(preparations) == 1
        assert preparations[0][1] is window.thread()
        assert compute_threads[0] is not window.thread()
        window._handle_optical_pose_command("alignment.pose.solve_all", {})
        assert len(preparations) == 1
        pane.cancelSolverBatchButton.click()
        release.set()
        drain(window._optical_solver_runtime)
        assert commits == [(result, window.thread())]
        assert pane.solverBatchResults.rowCount() == 1
        assert pane.solverBatchResults.item(0, 1).text() == "wahba_svd"
        assert pane.solveAllSolversButton.isEnabled()
    finally:
        release.set()
        if window._optical_solver_runtime.busy:
            drain(window._optical_solver_runtime)
        window.close()
        window.deleteLater()
        qapp.processEvents()


def test_method_solver_selection_and_settings_are_sent_to_batch(monkeypatch):
    qapp = app()
    pane = OpticalPosePane()
    actions = []
    pane.command_requested.connect(lambda command, payload: actions.append((command, payload)))
    catalog = [
        {"method_id": "terrain_pnp", "solver_id": "SQPNP", "solver_config_id": "base-a", "settings": {"seed": 5, "ransac": True, "refinement": "NONE"}},
        {"method_id": "terrain_pnp", "solver_id": "EPNP", "solver_config_id": "base-b", "settings": {"seed": 5, "ransac": True, "refinement": "LM"}},
    ]
    try:
        pane.apply_snapshot({"solver_catalog": catalog})
        widget = pane.methods.solver_lists["terrain_pnp"]
        assert widget.count() == 2
        assert widget.item(0).checkState() == QtCore.Qt.Checked
        assert widget.item(1).checkState() == QtCore.Qt.Unchecked
        widget.item(1).setCheckState(QtCore.Qt.Checked)
        widget.item(0).setCheckState(QtCore.Qt.Unchecked)
        payload = pane.command_payload("alignment.pose.solve_terrain")
        assert payload["method_id"] == "terrain_pnp"
        assert payload["solver_config_ids"] == ["base-b"]
        widget.setCurrentRow(1)

        def edit(dialog):
            dialog.findChild(QtWidgets.QSpinBox).setValue(42)
            dialog.findChild(QtWidgets.QCheckBox).setChecked(False)
            return QtWidgets.QDialog.Accepted

        monkeypatch.setattr(QtWidgets.QDialog, "exec_", edit)
        pane.methods.solver_settings_buttons["terrain_pnp"].click()
        payload = pane.command_payload("alignment.pose.solve_terrain")
        assert payload["solver_overrides"] == {"base-b": {"seed": 42, "ransac": False}}
        pane.methods.solver_all_buttons["terrain_pnp"].click()
        assert actions[-1][0] == "alignment.pose.solve_all"
        assert actions[-1][1]["solver_config_ids"] == ["base-a", "base-b"]
        assert "annotations" in actions[-1][1]
        pane.apply_snapshot({"solver_catalog": catalog})
        assert widget.item(0).checkState() == QtCore.Qt.Unchecked
        assert widget.item(1).checkState() == QtCore.Qt.Checked
    finally:
        pane.deleteLater()
        qapp.processEvents()


def test_imported_solver_inputs_are_detached_allowlisted_values_without_external_paths():
    qapp = app()
    pane = OpticalPosePane()
    actions = []
    pane.command_requested.connect(lambda command, values: actions.append((command, values)))
    values = {"command_id": "malicious-command", "correspondences_path": "/external/input.json",
              "correspondences": {"left": {"object_points_ned_m": [[1, 2, 3]]}},
              "sensor_pose_windows": {"left": []}, "horizon_model": "flat_local"}
    try:
        pane.importSolverInputsButton.click()
        assert actions[-1] == ("alignment.pose.import_solver_inputs", {})
        pane.set_solver_input_payload(values, "a" * 64, "evidence.json")
        values["correspondences"]["left"]["object_points_ned_m"][0][0] = 999
        payload = pane.command_payload("alignment.pose.solve_all")
        assert payload["command_id"] == "alignment.pose.solve_all"
        assert "correspondences_path" not in payload
        assert payload["correspondences"]["left"]["object_points_ned_m"][0] == [1, 2, 3]
        assert "evidence.json" in pane.solverInputStatus.text()
        payload["correspondences"]["left"]["object_points_ned_m"].clear()
        assert pane.command_payload("alignment.pose.solve_all")["correspondences"]["left"]["object_points_ned_m"]
        with pytest.raises(ValueError, match="지원하는"):
            pane.set_solver_input_payload({"path": "/external"}, "b" * 64)
        assert pane.command_payload("alignment.pose.solve_all")["correspondences"]
    finally:
        pane.deleteLater()
        qapp.processEvents()


def test_pending_rows_show_total_and_start_failure_aborts_admitted_ledger(monkeypatch):
    from types import SimpleNamespace
    from Workstation.tests.workstation_test_support import _FakeBackend, WorkstationMainWindow

    qapp = app()
    backend = _FakeBackend()
    pending = {"batch_id": "not-started", "solver_run_id": "run", "method_id": "cloud_gnss", "solver_id": "wahba_svd", "status": "WAITING"}
    job = SimpleNamespace(batch_id="not-started", pending_records=lambda: [pending])
    backend.optical_pose_prepare_solver_batch = lambda payload: job
    aborts = []

    def abort(payload):
        aborts.append(payload)
        return {"solver_runs": [dict(pending, status="CANCELLED", reason=payload["reason"])]}

    backend.optical_pose_abort_solver_batch = abort
    window = WorkstationMainWindow(backend=backend)
    window.status_adapter.stop()
    pane = window.alignment.optical_pose_pane
    try:
        pane.set_solver_batch_busy(True, "not-started")
        pane.set_solver_run_records([pending])
        assert "완료 0/1" in pane.solverBatchStatus.text()
        pane.set_solver_batch_busy(False)

        def fail(job):
            raise RuntimeError("worker start failed")

        monkeypatch.setattr(window._optical_solver_runtime, "start", fail)
        pane.solveAllSolversButton.click()
        assert aborts == [{"batch_id": "not-started", "reason": "worker start failed"}]
        assert pane.solverBatchResults.item(0, 2).text() == "CANCELLED"
        assert "완료 1/1" in pane.solverBatchStatus.text()
        assert not window._optical_solver_runtime.busy
    finally:
        window.close()
        window.deleteLater()
        qapp.processEvents()


def test_compare_all_button_starts_only_idle_and_never_toggles_active_run():
    from Workstation.tests.workstation_test_support import _FakeBackend, WorkstationMainWindow

    qapp = app()
    backend = _FakeBackend()
    state = {"state": "IDLE"}
    backend.measurement_run_snapshot = lambda: dict(state)
    window = WorkstationMainWindow(backend=backend)
    window.status_adapter.stop()
    calls, refreshes = [], []
    pane = window.measurement
    pane.invoke_command = lambda command: calls.append(command)
    pane.method_results_pane.refresh_results = lambda: refreshes.append(True)
    try:
        pane.compareAllSolversButton.click()
        assert calls == ["detection.toggle"]
        for active in ("QUEUED", "STARTING", "RUNNING", "STOPPING"):
            state["state"] = active
            pane.compareAllSolversButton.click()
        assert calls == ["detection.toggle"]
        assert len(refreshes) == 4
        state["state"] = "UNKNOWN"
        pane.compareAllSolversButton.click()
        assert calls == ["detection.toggle"]
        assert "현재 상태 UNKNOWN" in pane.measurement_status_label.text()
    finally:
        window.close()
        window.deleteLater()
        qapp.processEvents()


@pytest.mark.parametrize("constant", ["NaN", "Infinity", "-Infinity"])
def test_input_json_rejects_nonfinite_and_preserves_previous_values(tmp_path, monkeypatch, constant):
    from Workstation.tests.workstation_test_support import _FakeBackend, WorkstationMainWindow

    qapp = app()
    window = WorkstationMainWindow(backend=_FakeBackend())
    window.status_adapter.stop()
    pane = window.alignment.optical_pose_pane
    pane.set_solver_input_payload({"camera_height_above_reference_surface_m": 12.0}, "a" * 64, "previous.json")
    source = tmp_path / "nonfinite.json"
    source.write_text('{"camera_height_above_reference_surface_m": ' + constant + '}')
    monkeypatch.setattr(QtWidgets.QFileDialog, "getOpenFileName", lambda *args: (str(source), "JSON"))
    try:
        pane.importSolverInputsButton.click()
        assert pane.command_payload("alignment.pose.solve_all")["camera_height_above_reference_surface_m"] == 12.0
        assert "previous.json" in pane.solverInputStatus.text()
        assert "유한한 수" in pane.solverBatchStatus.text()
    finally:
        window.close()
        window.deleteLater()
        qapp.processEvents()


def test_runtime_failure_aborts_only_after_worker_retirement():
    from types import SimpleNamespace
    from Workstation.tests.workstation_test_support import _FakeBackend, WorkstationMainWindow

    qapp = app()
    backend = _FakeBackend()
    succeeded = {"batch_id": "failure-batch", "solver_run_id": "done", "method_id": "cloud_gnss", "solver_id": "wahba_svd", "status": "SUCCEEDED"}
    failed = dict(succeeded, solver_run_id="not-run", solver_id="wahba_ransac", status="FAILED")
    result = SimpleNamespace(to_record=lambda: succeeded)
    commits, aborts = [], []

    class Job:
        batch_id = "failure-batch"

        def run(self, cancel_event, on_result):
            on_result(result)
            raise RuntimeError("infrastructure failed")

    backend.optical_pose_prepare_solver_batch = lambda payload: Job()
    backend.optical_pose_commit_solver_run = lambda value: commits.append(value) or {"solver_runs": [succeeded]}
    window = WorkstationMainWindow(backend=backend)
    window.status_adapter.stop()

    def abort(payload):
        assert not window._optical_solver_runtime.busy
        aborts.append(payload)
        return {"solver_runs": [succeeded, failed]}

    backend.optical_pose_abort_solver_batch = abort
    try:
        window.alignment.optical_pose_pane.solveAllSolversButton.click()
        drain(window._optical_solver_runtime)
        assert commits == [result]
        assert aborts == [{"batch_id": "failure-batch", "reason": "infrastructure failed", "status": "ABORTED"}]
        assert window.alignment.optical_pose_pane.solverBatchResults.rowCount() == 2
        assert "완료 2/2" in window.alignment.optical_pose_pane.solverBatchStatus.text()
    finally:
        if window._optical_solver_runtime.busy:
            drain(window._optical_solver_runtime)
        window.close()
        window.deleteLater()
        qapp.processEvents()


def test_success_candidate_list_identifies_solver_and_refinement_for_apply():
    qapp = app()
    pane = OpticalPosePane()
    pane.set_candidates([
        {'candidate_id': 'candidate-a', 'method': 'drone-rtk-multiview-r-t',
         'solver_id': 'SQPNP', 'solver_config_id': 'config-lm',
         'solver_run_id': 'pose-run', 'solver_settings': {'refinement': 'LM'},
         'state': 'CANDIDATE'},
        {'candidate_id': 'candidate-b', 'method': 'drone-rtk-multiview-r-t',
         'solver_id': 'EPNP', 'solver_config_id': 'config-vvs',
         'solver_settings': {'refinement': 'VVS'}, 'state': 'CANDIDATE'},
    ])
    table=pane.candidate_table
    assert 'SQPNP / LM' in table.item(0,1).text()
    assert 'EPNP / VVS' in table.item(1,1).text()
    detail=pane.candidates._candidate_detail_text(pane.candidates._candidate_rows['candidate-a'])
    assert 'solver_run_id: pose-run' in detail
    assert 'config-lm' in detail
    assert pane.candidates._candidate_rt_sources(pane.candidates._candidate_rows['candidate-a'])[:2] == (
        'Drone 3D / image pose', 'estimated camera centers')
    pane.deleteLater();qapp.processEvents()


def test_silent_qthread_start_failure_releases_admitted_runtime(monkeypatch):
    qapp=app()
    runtime=OpticalSolverBatchRuntime(received=lambda value:None,failed=lambda error:None,retired=lambda:None)
    class Job:
        batch_id='never-started'
        def run(self,cancel_event,on_result):
            raise AssertionError('must not compute')
    monkeypatch.setattr(QtCore.QThread,'start',lambda self:None)
    with pytest.raises(RuntimeError,match='did not start'):
        runtime.start(Job())
    assert not runtime.busy
    assert runtime.worker_thread is None
    runtime.deleteLater();qapp.processEvents()
