"""Cold Alignment opens with solver choices before any Capture/Solve input."""
from types import SimpleNamespace

from PyQt5 import QtCore

from Workstation.optical_pose.solver_batch import optical_solver_catalog
from Workstation.workspace_views.alignment import AlignmentWorkspace
from Workstation.application.status_model import StatusModel


def snapshot():
    return {'solver_catalog': [row.to_record() for row in optical_solver_catalog()],
            'readiness': {'state': 'NO DATA', 'intrinsics': 'BLOCKED: no K,D'},
            'candidates': [], 'solver_runs': []}


def test_visible_main_window_loads_catalog_without_capture_and_keeps_choices(workstation_qapplication, monkeypatch):
    from Workstation.tests.workstation_test_support import _FakeBackend, WorkstationMainWindow
    backend = _FakeBackend()
    calls = []
    def read(*, include_frames=True):
        calls.append(include_frames)
        return snapshot()
    backend.optical_pose_snapshot = read
    window = WorkstationMainWindow(backend=backend)
    window.status_adapter.stop()
    try:
        window.show()
        window.navigation.select_context('processing.alignment')
        workstation_qapplication.processEvents()
        window.status_adapter.refresh()
        pane = window.alignment.optical_pose_pane
        assert window.alignment._initial_optical_snapshot_loaded, pane.solverBatchStatus.text()
        choices = pane.methods.solver_lists['drone_rtk_multiview']
        assert choices.count() > 1
        assert any('SQPNP' in choices.item(i).text() for i in range(choices.count()))
        assert pane.candidate_table.rowCount() == 0
        assert pane.solverBatchResults.rowCount() == 0
        applied = []
        original = pane.apply_snapshot
        def apply(value):
            applied.append(value)
            return original(value)
        monkeypatch.setattr(pane, 'apply_snapshot', apply)
        choices.item(0).setCheckState(QtCore.Qt.Unchecked)
        for _ in range(3):
            window.status_adapter.refresh()
        assert applied == []
        assert calls and all(value is False for value in calls)
        assert choices.item(0).checkState() == QtCore.Qt.Unchecked
        window.navigation.select_context('processing.measurement')
        window.status_adapter.refresh()
        assert applied == []
    finally:
        window.close()
        workstation_qapplication.processEvents()


def test_initial_snapshot_failure_is_visible_and_can_recover_without_solving(workstation_qapplication):
    calls = []
    def failed(*, include_frames=True):
        calls.append(include_frames)
        raise RuntimeError('owner not ready')
    backend = SimpleNamespace(optical_pose_snapshot=failed, alignment_live_rt_snapshot=lambda: {'rows': []})
    view = AlignmentWorkspace(backend, StatusModel(), lambda: None)
    try:
        view.refresh({})
        assert '초기 Solver 목록 읽기 실패' in view.optical_pose_pane.solverBatchStatus.text()
        assert not view._initial_optical_snapshot_loaded
        backend.optical_pose_snapshot = lambda **kw: snapshot()
        view.refresh({})
        assert view._initial_optical_snapshot_loaded
        assert view.optical_pose_pane.methods.solver_lists['terrain_pnp'].count() > 1
        assert 'owner not ready' not in view.optical_pose_pane.solverBatchStatus.text()
        assert calls == [False]
    finally:
        view.close()
        workstation_qapplication.processEvents()
