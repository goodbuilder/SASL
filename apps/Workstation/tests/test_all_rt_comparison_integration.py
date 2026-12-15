"""Actual owner->facade->visible workspace R,t comparison without Apply."""
from dataclasses import replace
import threading
import time

import pytest
from PyQt5 import QtCore

from Workstation.tests.workstation_test_support import _FakeBackend, WorkstationMainWindow
from Workstation.tests.test_optical_pose_controller_integration import _panel
from Workstation.tests.test_rt_comparison_projection import candidate
from Workstation.controllers.optical_pose_controller import OpticalPoseController
from Workstation.application.standalone_backend import StandalonePanelBackend
from Workstation.optical_pose.solver_batch import optical_solver_catalog, PreparedSolverBatch, PreparedSolverCall
from Workstation.workstation_core.optical_pose import CameraPoseNed


def test_all_rt_values_reach_visible_table_and_pending_does_not_reuse_previous(workstation_qapplication,tmp_path):
    p=_panel(tmp_path);owner=OpticalPoseController(p)
    p.workstation_optical_pose_rt_comparison=owner.workstation_optical_pose_rt_comparison
    real=StandalonePanelBackend(p)
    specs=[next(s for s in optical_solver_catalog() if s.method_id=='terrain_pnp' and s.solver_id==solver
                and s.settings.get('refinement')=='NONE') for solver in ('SQPNP','EPNP')]
    first=replace(candidate(),solver_config_id=specs[0].config_id,
                  input_hashes=(('operating_intrinsics_profile_sha256',p.operating_intrinsics_profile.profile_sha256),),
                  created_utc_ns=time.time_ns())
    other_right=CameraPoseNed.from_virtual_frd_rpy_deg(center_ned_m=(0,4,.5),roll_deg=0,pitch_deg=0,yaw_deg=90)
    second=replace(first,candidate_id='epnp-pose',solver_id='EPNP',solver_config_id=specs[1].config_id,
                   solver_run_id='epnp-run',right_pose_ned=other_right)
    for c in (first,second):owner.register_workstation_optical_pose_candidate(c,prior_poses=(c.left_pose_ned,c.right_pose_ned))
    fake=_FakeBackend()
    fake.optical_pose_snapshot=lambda **kw:owner.workstation_optical_pose_snapshot(include_frames=False)
    calls=[]
    def read():
        calls.append(True)
        return real.alignment_rt_comparison_snapshot()
    fake.alignment_rt_comparison_snapshot=read
    window=WorkstationMainWindow(backend=fake);window.status_adapter.stop()
    try:
        window.show();window.navigation.select_context('processing.alignment');workstation_qapplication.processEvents()
        window.status_adapter.refresh()
        pane=window.alignment.optical_pose_pane
        comparison=pane.live_reference;table=pane.live_rt_table
        assert table.rowCount()>=len(optical_solver_catalog())+2
        assert pane.layout().indexOf(pane.live_rt_group)==pane.layout().count()-1
        assert pane.candidate_table.rowCount()==2
        pane.candidate_table.setCurrentCell(1,0)
        selected=pane.selected_candidate_id()
        comparison.live_rt_method_filter.setCurrentIndex(comparison.live_rt_method_filter.findData('terrain_pnp'))
        comparison.live_rt_computed_only.setChecked(True)
        indexes={str(table.item(i,0).data(QtCore.Qt.UserRole)):i for i in range(table.rowCount())}
        first_id=f'solver:terrain_pnp:{specs[0].config_id}'
        second_id=f'solver:terrain_pnp:{specs[1].config_id}'
        a,b=indexes[first_id],indexes[second_id]
        assert table.item(a,9).text()=='+90.000'
        assert float(table.item(a,11).text())==pytest.approx(-.25)
        assert float(table.item(a,12).text())==pytest.approx(-2)
        assert float(table.item(b,11).text())==pytest.approx(-.5)
        assert float(table.item(b,12).text())==pytest.approx(-4)
        assert sum(not table.isRowHidden(i) for i in range(table.rowCount()))==2
        table.setCurrentCell(a,5)
        item=table.item(a,5)
        comparison.live_rt_matrix_toggle.setChecked(True)
        for _ in range(3):window.status_adapter.refresh()
        assert table.item(a,5) is item
        assert table.item(a,5).data(QtCore.Qt.UserRole)==first_id
        assert not table.isColumnHidden(1) and table.isColumnHidden(7)
        assert pane.selected_candidate_id()==selected
        assert owner._active_selection is None
        assert len(owner._candidates)==2

        # A new request supersedes the EPNP success before it returns.
        batch=PreparedSolverBatch('pending-new',(PreparedSolverCall(specs[1],'obs-new','new-run',None,None,'no input'),),
                                  ({'observation_set_id':'obs-new'},))
        owner._solver_evidence.admit(batch)
        comparison.live_rt_computed_only.setChecked(False)
        window.status_adapter.refresh()
        assert table.item(b,3).text()=='PENDING'
        assert table.item(b,1).text()=='--' and table.item(b,2).text()=='--'
        batch.run(threading.Event(),owner._solver_evidence.commit)
        window.status_adapter.refresh()
        assert table.item(b,3).text()=='INPUT_MISSING'
        assert table.item(b,1).text()=='--'
        assert pane.selected_candidate_id()==selected and owner._active_selection is None
        previous=len(calls)
        window.navigation.select_context('processing.measurement');workstation_qapplication.processEvents()
        window.status_adapter.refresh()
        assert len(calls)==previous
    finally:
        window.close();real.deleteLater();workstation_qapplication.processEvents()


@pytest.mark.parametrize('size',[(1366,768),(1920,1080)])
def test_all_rt_controls_fit_visible_workspace_and_keep_outer_width(workstation_qapplication,tmp_path,size):
    from Workstation.optical_pose.rt_comparison import build_optical_rt_rows
    rows=build_optical_rt_rows(catalog=[s.to_record() for s in optical_solver_catalog()],candidates=(),evidence={})
    fake=_FakeBackend();fake.alignment_rt_comparison_snapshot=lambda:{'rows':rows}
    window=WorkstationMainWindow(backend=fake);window.status_adapter.stop()
    try:
        window.navigation.select_context('processing.alignment')
        window.status_adapter.refresh()
        window.resize(*size);window.show()
        for _ in range(4):workstation_qapplication.processEvents()
        scroll=window.workspace_scrolls['alignment'];scroll.verticalScrollBar().setValue(scroll.verticalScrollBar().maximum())
        workstation_qapplication.processEvents()
        viewport=scroll.viewport();pane=window.alignment.optical_pose_pane
        assert scroll.widget().width()<=viewport.width()
        group=pane.live_rt_group
        assert group.mapTo(viewport,group.rect().topLeft()).x()>=0
        assert group.mapTo(viewport,group.rect().topRight()).x()<=viewport.width()
        assert pane.layout().indexOf(group)==pane.layout().count()-1
        assert group.mapTo(viewport,group.rect().bottomLeft()).y()<=viewport.height()
        assert pane.live_rt_table.horizontalHeader().visualIndex(3)==3
        path=tmp_path/f'all-rt-window-{size[0]}.png'
        assert window.grab().save(str(path))
    finally:
        window.close();workstation_qapplication.processEvents()


def test_expanded_comparison_refreshes_over_other_workspace_without_polling_hidden_setup(workstation_qapplication):
    from Workstation.tests.test_rt_comparison_projection import project
    from Workstation.tests.test_baseline_yaw90_workspace import snapshot as setup_snapshot
    fake=_FakeBackend();reads=[];setup_reads=[]
    def read():
        reads.append(True)
        return {'rows':project((candidate(),))}
    fake.alignment_rt_comparison_snapshot=read
    fake.baseline_yaw90_snapshot=lambda:setup_reads.append(True) or setup_snapshot()
    window=WorkstationMainWindow(backend=fake);window.status_adapter.stop()
    try:
        window.show();window.navigation.select_context('processing.alignment')
        window.alignment.open_baseline_yaw90();window.status_adapter.refresh()
        comparison=window.alignment.optical_pose_pane.live_reference
        comparison.live_rt_expand_button.click();workstation_qapplication.processEvents()
        assert comparison.is_expanded
        assert not comparison._expanded_dialog.isModal()
        assert window.isEnabled()
        window.navigation.select_context('processing.measurement');workstation_qapplication.processEvents()
        assert comparison.live_rt_group.isVisible()
        before=len(reads);before_setup=len(setup_reads)
        for _ in range(3):window.status_adapter.refresh()
        assert len(reads)>before
        assert len(setup_reads)==before_setup
        comparison.close_expanded();workstation_qapplication.processEvents()
        before=len(reads)
        window.status_adapter.refresh()
        assert len(reads)==before
    finally:
        window.close();workstation_qapplication.processEvents()


def test_expanded_group_stays_independent_and_restores_current_method_placement(workstation_qapplication):
    from Workstation.tests.test_rt_comparison_projection import project
    fake=_FakeBackend();fake.alignment_rt_comparison_snapshot=lambda:{'rows':project((candidate(),))}
    window=WorkstationMainWindow(backend=fake);window.status_adapter.stop()
    try:
        window.show();window.navigation.select_context('processing.alignment');window.status_adapter.refresh()
        pane=window.alignment.optical_pose_pane;comparison=pane.live_reference;table=comparison.live_rt_table
        comparison.live_rt_expand_button.click();workstation_qapplication.processEvents()
        window.alignment.open_baseline_yaw90()
        assert comparison.is_expanded and table is comparison.live_rt_table
        assert pane.layout().indexOf(pane.live_rt_group)==-1
        comparison.close_expanded();workstation_qapplication.processEvents()
        assert not comparison.is_expanded
        assert pane.layout().indexOf(pane.live_rt_group)>pane.layout().indexOf(pane.method_review_splitter)
        assert table.maximumHeight()==196
        comparison.live_rt_expand_button.click();workstation_qapplication.processEvents()
        assert comparison.is_expanded
        window.close();workstation_qapplication.processEvents()
        assert not comparison.is_expanded
        assert 'shutdown' in fake.calls
    finally:
        window.close();workstation_qapplication.processEvents()
