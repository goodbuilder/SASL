"""Independent batch identity, isolation, cancellation and admission checks."""
from dataclasses import replace
from types import SimpleNamespace
import threading
import pytest
from Workstation.optical_pose.solver_batch import (
    SolverSpec, PreparedSolverCall, PreparedSolverBatch, SolverEvidenceLedger, SolverRunResult)
from Workstation.optical_pose.batch_admission import prepare_solver_batch
from Workstation.workstation_core.optical_pose import CameraPoseNed, OpticalPoseCandidate, PoseDofMask, POSE_DOF_NAMES
from Workstation.tests.test_pnp_method_variants import inputs


def candidate():
    pose = CameraPoseNed.from_virtual_frd_rpy_deg(center_ned_m=(2,3,5), roll_deg=1,pitch_deg=2,yaw_deg=3)
    mask = PoseDofMask.from_names(('roll_deg','pitch_deg','yaw_deg'))
    result = OpticalPoseCandidate('test-candidate','cloud-far-field-rotation',pose,pose,mask,
                                  tuple((name,name in mask.selected_names) for name in POSE_DOF_NAMES))
    return result, (pose,pose)


def test_batch_isolates_failure_and_preserves_terminal_ids():
    result, priors = candidate()
    spec = SolverSpec('cloud_gnss','wahba_svd')
    def failed():
        raise ValueError('independent fixture failure')
    calls = (PreparedSolverCall(spec,'obs','r1',priors,failed),
             PreparedSolverCall(spec,'obs','r2',priors,lambda: result))
    batch = PreparedSolverBatch('batch',calls,({'observation_set_id':'obs'},))
    ledger = SolverEvidenceLedger(); ledger.admit(batch)
    results = batch.run(threading.Event(),ledger.commit)
    assert [row.to_record()['status'] for row in results] == ['FAILED','SUCCEEDED']
    assert results[1].candidate.solver_run_id == 'r2'
    assert len(ledger.snapshot()['pose_solutions']) == 1
    detached = ledger.snapshot(); detached['solver_runs'].clear()
    assert len(ledger.snapshot()['solver_runs']) == 2
    with pytest.raises(ValueError, match='already committed'):
        ledger.commit(results[0])
    forged = SolverRunResult(dict(results[0].to_record(),solver_run_id='forged'))
    with pytest.raises(ValueError,match='admitted'):
        ledger.commit(forged)


def test_cancel_preserves_finished_run_and_marks_unstarted():
    result, priors = candidate(); event = threading.Event(); rows=[]
    spec = SolverSpec('cloud_gnss','wahba_svd')
    batch = PreparedSolverBatch('b',tuple(PreparedSolverCall(spec,'obs',f'r{i}',priors,lambda: result) for i in range(3)),())
    def deliver(row):
        rows.append(row.to_record()); event.set()
    batch.run(event,deliver)
    assert [row['status'] for row in rows] == ['SUCCEEDED','CANCELLED','CANCELLED']


def test_missing_inputs_produce_all_method_rows_without_live_worker_reads():
    def missing():
        raise ValueError('no intrinsics')
    owner = SimpleNamespace(_require_frozen_intrinsics=missing)
    batch = prepare_solver_batch(owner,{})
    rows=[]; batch.run(threading.Event(),lambda row:rows.append(row.to_record()))
    assert len({row['method_id'] for row in rows}) == 10
    assert all(row['status']=='INPUT_MISSING' for row in rows)


def test_drone_admission_detaches_input_and_runs_real_pnp():
    profile,priors,root = inputs()
    owner=SimpleNamespace(_require_frozen_intrinsics=lambda:(profile,None),
        _resolve_prior_poses=lambda *a,**k:priors,_annotation_root=lambda p:{},_frozen_frames={})
    from Workstation.optical_pose.solver_batch import optical_solver_catalog
    spec=next(s for s in optical_solver_catalog() if s.method_id=='drone_rtk_multiview'
              and s.solver_id=='SQPNP' and s.settings['refinement']=='NONE')
    payload={'method_id':'drone_rtk_multiview','solver_config_ids':[spec.config_id], 'multiview':root}
    batch=prepare_solver_batch(owner,payload)
    root['observations']['left'].clear()
    rows=[]; batch.run(threading.Event(),rows.append)
    assert rows[0].to_record()['status']=='SUCCEEDED',rows[0].to_record()
    assert rows[0].candidate.left_pose_ned.center_ned_m == pytest.approx((1,2,3),abs=1e-4)


def test_controller_admission_compute_commit_snapshot(tmp_path):
    from Workstation.controllers.optical_pose_controller import OpticalPoseController
    from Workstation.tests.test_optical_pose_controller_integration import _panel, _annotations
    owner=OpticalPoseController(_panel(tmp_path))
    frozen=owner.capture_workstation_optical_pose_burst({})
    from Workstation.optical_pose.solver_batch import optical_solver_catalog
    spec=next(s for s in optical_solver_catalog() if s.method_id=='horizon_hybrid' and s.solver_id=='tls')
    job=owner.prepare_workstation_optical_pose_solver_batch({
        'method_id':'horizon_hybrid', 'solver_config_ids':[spec.config_id],
        'annotations':_annotations(frozen)})
    before=len(owner._candidates)
    results=job.run(threading.Event(),lambda result:None)
    assert len(owner._candidates)==before
    assert results[0].to_record()['status']=='SUCCEEDED',results[0].to_record()
    snapshot=owner.commit_workstation_optical_pose_solver_run(results[0])
    assert snapshot['solver_runs'][0]['solver_run_id']==results[0].candidate.solver_run_id
    assert snapshot['solver_evidence']['solver_batches'][0]['status']=='COMPLETED'
    assert snapshot['candidates'][-1]['solver_config_id']==spec.config_id
    assert not snapshot['active_candidate_id']


def test_admitted_arguments_are_immutable_and_start_failure_is_terminal():
    profile,priors,root = inputs()
    owner=SimpleNamespace(_require_frozen_intrinsics=lambda:(profile,None),
        _resolve_prior_poses=lambda *a,**k:priors,_annotation_root=lambda p:{},_frozen_frames={})
    from Workstation.optical_pose.solver_batch import optical_solver_catalog
    spec=next(s for s in optical_solver_catalog() if s.method_id=='drone_rtk_multiview' and s.solver_id=='RAY_LSQ')
    batch=prepare_solver_batch(owner,{'method_id':spec.method_id,'solver_config_ids':[spec.config_id],'multiview':root})
    with pytest.raises(TypeError):
        batch.calls[0].compute.kwargs['root']['observations']['left'] = ()
    ledger=SolverEvidenceLedger(); ledger.admit(batch)
    ledger.abort_uncommitted(batch.batch_id,'thread creation failed')
    snapshot=ledger.snapshot()
    assert snapshot['solver_batches'][0]['status']=='COMPLETED'
    assert snapshot['solver_runs'][0]['status']=='START_FAILED'
    assert snapshot['solver_runs'][0]['execution_ms'] is None


def test_pre_cancel_has_no_compute_duration_and_selection_does_not_change_observations():
    profile,priors,root=inputs()
    owner=SimpleNamespace(_require_frozen_intrinsics=lambda:(profile,None),
        _resolve_prior_poses=lambda *a,**k:priors,_annotation_root=lambda p:{},_frozen_frames={})
    from Workstation.optical_pose.solver_batch import optical_solver_catalog
    specs=[s for s in optical_solver_catalog() if s.method_id=='drone_rtk_multiview' and s.solver_id in ('SQPNP','EPNP') and s.settings['refinement']=='NONE']
    jobs=[prepare_solver_batch(owner,{'method_id':s.method_id,'solver_config_ids':[s.config_id],'multiview':root}) for s in specs]
    assert jobs[0].calls[0].observation_set_id==jobs[1].calls[0].observation_set_id
    event=threading.Event();event.set();rows=[];jobs[0].run(event,rows.append)
    assert rows[0].to_record()['started_monotonic_ns'] is None
    assert rows[0].to_record()['execution_ms'] is None


def test_session_change_rejects_late_pose_and_running_reset_fails_closed(tmp_path):
    from Workstation.controllers.optical_pose_controller import OpticalPoseController
    from Workstation.tests.test_optical_pose_controller_integration import _panel, _annotations
    owner=OpticalPoseController(_panel(tmp_path));frozen=owner.capture_workstation_optical_pose_burst({})
    from Workstation.optical_pose.solver_batch import optical_solver_catalog
    spec=next(s for s in optical_solver_catalog() if s.method_id=='horizon_hybrid' and s.solver_id=='tls')
    job=owner.prepare_workstation_optical_pose_solver_batch({'method_id':spec.method_id,
        'solver_config_ids':[spec.config_id], 'annotations':_annotations(frozen)})
    with pytest.raises(RuntimeError,match='cancel'):
        owner.reset_workstation_optical_pose_session()
    results=job.run(threading.Event(),lambda _:None)
    owner.panel._measurement_session_id='other-session'
    snapshot=owner.commit_workstation_optical_pose_solver_run(results[0])
    assert snapshot['solver_runs'][0]['status']=='STALE'
    assert not snapshot['candidates']
    owner.reset_workstation_optical_pose_session()
    assert not owner.workstation_solver_evidence_snapshot()['solver_runs']


@pytest.mark.parametrize('method_id,solver_id', [
    ('checkerboard_stereo','pnp_sqpnp'), ('pixhawk_rtk_live','so3_mean'),
    ('combined_hybrid','explicit_dof_selection')])
def test_additional_method_adapters_execute_actual_solver(method_id,solver_id):
    from Workstation.optical_pose.solver_batch import optical_solver_catalog
    from Workstation.optical_pose.geometry_values import _payload_sha256,_pose_mapping
    profile,priors,_ = inputs()
    owner=SimpleNamespace(_require_frozen_intrinsics=lambda:(profile,None),
        _resolve_prior_poses=lambda *a,**k:priors,_annotation_root=lambda p:{},_frozen_frames={})
    payload={'method_id':method_id}
    if method_id=='checkerboard_stereo':
        from Workstation.tests.test_checkerboard_solver_variants import _fixture
        _,_,root,_,_=_fixture()
        for key in ('image_points_left_px','image_points_right_px'):
            root[key]=[[[(u-640)/900*810+319,(v-480)/910*790+237] for u,v in view] for view in root[key]]
        payload['checkerboard_observations']=root
    elif method_id=='pixhawk_rtk_live':
        from Workstation.tests.test_sensor_pose_solvers import _root
        root=_root()
        root['prior_pose_sha256']=_payload_sha256({'left':_pose_mapping(priors[0]),'right':_pose_mapping(priors[1])})
        payload['sensor_pose_windows']={method_id:root}
    else:
        base,anchors=candidate()
        base=replace(base,input_hashes=(('operating_intrinsics_profile_sha256',profile.profile_sha256),))
        other=replace(base,candidate_id='candidate-two')
        owner._candidates={base.candidate_id:base,other.candidate_id:other}
        owner._candidate_priors={key:anchors for key in owner._candidates}
        payload.update(candidate_ids=list(owner._candidates),candidate_dofs={
            base.candidate_id:['roll_deg'], other.candidate_id:['pitch_deg','yaw_deg']})
    spec=next(s for s in optical_solver_catalog() if s.method_id==method_id and s.solver_id==solver_id)
    payload['solver_config_ids']=[spec.config_id]
    job=prepare_solver_batch(owner,payload)
    ledger=SolverEvidenceLedger();ledger.admit(job)
    rows=job.run(threading.Event(),ledger.commit)
    assert rows[0].to_record()['status']=='SUCCEEDED', rows[0].to_record()
    assert rows[0].candidate.solver_id==solver_id
    assert rows[0].candidate.batch_id==job.batch_id
    assert len(ledger.snapshot()['pose_solutions'])==1
