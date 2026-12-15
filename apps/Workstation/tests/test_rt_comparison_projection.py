"""Whole R,t read model with independent NED/RDF and freshness/identity checks."""
from dataclasses import replace
from types import SimpleNamespace
import threading

import numpy as np
import pytest

from Workstation.optical_pose.rt_comparison import build_optical_rt_rows, tag_live_rows
from Workstation.optical_pose.solver_batch import optical_solver_catalog, SolverEvidenceLedger
from Workstation.workstation_core.optical_pose import CameraPoseNed, OpticalPoseCandidate, PoseDofMask, POSE_DOF_NAMES
from Workstation.workstation_core.calibration import StereoExtrinsicsProfile
from wiris_stereo_distance.calibration import StereoExtrinsics


CATALOG=[dict(method_id='terrain_pnp',solver_id='SQPNP',solver_config_id='config',settings={'refinement':'NONE'})]


def candidate(*,identity='pose',run='run-old',created=100,config='config',partial=False):
    left=CameraPoseNed.from_virtual_frd_rpy_deg(center_ned_m=(0,0,0),roll_deg=0,pitch_deg=0,yaw_deg=0)
    right=CameraPoseNed.from_virtual_frd_rpy_deg(center_ned_m=(0,2,.25),roll_deg=0,pitch_deg=0,yaw_deg=90)
    mask=PoseDofMask.from_names(('yaw_deg',) if partial else POSE_DOF_NAMES)
    return OpticalPoseCandidate(identity,'terrain-pnp-ensemble',left,right,mask,
        tuple((name,name in mask.selected_names) for name in POSE_DOF_NAMES),
        input_hashes=(('operating_intrinsics_profile_sha256','a'*64),), created_utc_ns=created,
        solver_id='SQPNP',solver_config_id=config,solver_run_id=run,
        observation_set_id='observations',batch_id='batch-old')


def project(candidates=(),evidence=None,**kw):
    return build_optical_rt_rows(catalog=CATALOG,candidates=candidates,evidence=evidence or {},
                                current_profile_hash='a'*64,**kw)


def test_catalog_has_every_method_config_and_no_fabricated_initial_pose():
    catalog=[spec.to_record() for spec in optical_solver_catalog()]
    rows=build_optical_rt_rows(catalog=catalog,candidates=(),evidence={})
    assert len(rows)==len(catalog)
    assert len({row['row_id'] for row in rows})==len(rows)
    assert len({row['method_id'] for row in rows})==10
    assert all(row['state']=='NOT_COMPUTED' and row['value_source']=='NONE' for row in rows)
    assert all(row['rotation_right_from_left_rdf'] is None and row['translation_right_from_left_rdf_m'] is None for row in rows)


def test_candidate_relative_transform_and_inverse_frd_summary_are_hand_checked():
    c=candidate(partial=True)
    row=project((c,))[0]
    # Right virtual FRD yaw=+90, but displayed RDF R is right<-left.
    np.testing.assert_allclose(row['rotation_right_from_left_rdf'],((0,0,-1),(0,1,0),(1,0,0)),atol=1e-12)
    assert row['relative_rpy_deg']==pytest.approx((0,0,90))
    assert row['translation_right_from_left_rdf_m']==pytest.approx((0,-.25,-2))
    assert row['right_origin_in_left_rdf_m']==pytest.approx((2,.25,0))
    # NED point [4,5,6] -> left RDF [5,6,4], right RDF [-4,5.75,3].
    right=np.asarray(row['rotation_right_from_left_rdf']) @ np.array((5,6,4)) + row['translation_right_from_left_rdf_m']
    assert right==pytest.approx((-4,5.75,3))
    assert row['value_source']=='FROZEN' and row['state']=='FROZEN'
    assert row['age_basis']=='pose_created_utc'
    assert row['prior_dofs_by_side']['left']==['roll_deg','pitch_deg','north_m','east_m','down_m']
    assert '기준값 포함' in row['reason']


@pytest.mark.parametrize('latest_status',['PENDING','FAILED','CANCELLED','START_FAILED'])
def test_latest_admission_beats_old_success_even_after_utc_clock_moves_back(latest_status):
    old=candidate()
    old_run=dict(method_id='terrain_pnp',solver_id='SQPNP',solver_config_id='config',
                 solver_run_id='run-old',batch_id='batch-old',status='SUCCEEDED',pose_solution_id='pose')
    new_run=dict(old_run,solver_run_id='run-new',batch_id='batch-new',status=latest_status,
                 pose_solution_id='',reason='new execution')
    evidence={'solver_batches':[
        dict(batch_id='batch-old',created_utc_ns=200,solver_run_ids=['run-old']),
        dict(batch_id='batch-new',created_utc_ns=100,solver_run_ids=['run-new'])],
        'solver_runs':[new_run,old_run] if latest_status!='PENDING' else [old_run],
        'pending_runs':[new_run] if latest_status=='PENDING' else []}
    row=project((old,),evidence)[0]
    assert row['state']==latest_status
    assert row['solver_run_id']=='run-new'
    assert row['rotation_right_from_left_rdf'] is None
    assert row['translation_right_from_left_rdf_m'] is None


def test_success_resolves_exact_pose_id_and_missing_pose_is_explicit_error():
    newer=candidate(identity='other',run='another',created=999)
    run=dict(method_id='terrain_pnp',solver_id='SQPNP',solver_config_id='config',solver_run_id='run-old',
             batch_id='batch-old',status='SUCCEEDED',pose_solution_id='pose')
    row=project((candidate(),newer),{'solver_runs':[run]})[0]
    assert row['candidate_id']=='pose'
    row=project((newer,),{'solver_runs':[run]})[0]
    assert row['state']=='ERROR' and row['rotation_right_from_left_rdf'] is None


def test_unlisted_configs_and_untagged_history_are_visible_and_cache_is_detached():
    cache={}
    unknown=replace(candidate(identity='untagged'),solver_id='',solver_config_id='',solver_run_id='')
    rows=project((candidate(),candidate(identity='custom',config='custom'),unknown),geometry_cache=cache)
    assert len(rows)==3
    assert len({row['row_id'] for row in rows})==3
    assert any(row['solver_id']=='legacy_unspecified' for row in rows)
    rows[0]['input_hashes']['forged']='value'
    rows[0]['rotation_right_from_left_rdf']=((9,9,9),)*3
    fresh=project((candidate(),),geometry_cache=cache)[0]
    assert 'forged' not in fresh['input_hashes']
    assert fresh['rotation_right_from_left_rdf'][0][2]==pytest.approx(-1)
    assert set(cache)=={'pose'}


def test_frozen_geometry_remains_visible_but_blocked_when_kd_is_unavailable():
    row=project((candidate(),),geometry_allowed=False,intrinsics_reasons=('resolution mismatch',))[0]
    assert row['state']=='BLOCKED' and row['value_source']=='FROZEN'
    assert row['translation_right_from_left_rdf_m']==pytest.approx((0,-.25,-2))
    assert 'resolution mismatch' in row['reason']


def test_gimbal_singularity_keeps_full_matrix_translation_available():
    c=candidate()
    right=CameraPoseNed.from_virtual_frd_rpy_deg(center_ned_m=(0,2,.25),roll_deg=0,pitch_deg=90,yaw_deg=0)
    row=project((replace(c,right_pose_ned=right),))[0]
    assert row['state']=='FROZEN'
    assert row['relative_rpy_deg'] is None and 'singular' in row['rpy_reason']
    assert row['rotation_right_from_left_rdf'] is not None
    assert row['translation_right_from_left_rdf_m'] is not None


def profile(c=None):
    c=c or candidate()
    stereo=c.stereo_pose_rdf
    return StereoExtrinsicsProfile(StereoExtrinsics(
        rotation_left_to_right=[list(row) for row in stereo.rotation_right_from_left_rdf],
        translation_left_to_right_m=list(stereo.translation_right_from_left_rdf_m),
        reprojection_error_px=.2,pair_count=5),
        source_zoom_level=1,method='optical_pose/terrain-pnp-ensemble',profile_id='applied',
        metadata={'solver_id':'SQPNP','solver_config_id':'config','candidate_id':c.candidate_id,
                  'operating_intrinsics_profile_sha256':'a'*64})


def test_loaded_profile_is_distinct_from_raw_candidate_and_does_not_need_resolve():
    p=profile()
    rows=project((candidate(),),profiles=[{'profile':p,'active':True,'source_label':'applied'}, {'profile':p}])
    assert len(rows)==2
    loaded=next(row for row in rows if row['value_source']=='PROFILE')
    assert loaded['state']=='PROFILE' and loaded['active']
    assert loaded['relative_rpy_deg']==pytest.approx((0,0,90))
    assert loaded['translation_right_from_left_rdf_m']==pytest.approx((0,-.25,-2))
    assert loaded['age_basis']=='unknown'  # No age is fabricated for an undated profile.


def test_ledger_comparison_snapshot_never_copies_large_observation_evidence():
    class NoCopy:
        def __deepcopy__(self,memo):raise AssertionError('heavy evidence copied')
    ledger=SolverEvidenceLedger()
    ledger._rows['observation_sets']['heavy']=NoCopy()
    ledger._rows['pose_solutions']['heavy']=NoCopy()
    assert ledger.rt_snapshot()['solver_runs']==[]


def test_readonly_facade_updates_live_rows_without_replacing_frozen_or_applying(workstation_qapplication,tmp_path):
    from Workstation.tests.test_optical_pose_controller_integration import _panel
    from Workstation.controllers.optical_pose_controller import OpticalPoseController
    from Workstation.application.standalone_backend import StandalonePanelBackend
    from Workstation.tests.test_alignment_live_rt import panel as live_panel
    p=_panel(tmp_path)
    owner=OpticalPoseController(p)
    p.workstation_optical_pose_rt_comparison=owner.workstation_optical_pose_rt_comparison
    c=candidate()
    owner.register_workstation_optical_pose_candidate(c,prior_poses=(c.left_pose_ned,c.right_pose_ned))
    backend=StandalonePanelBackend(p)
    live=live_panel()
    from Workstation.controllers.alignment_rt_controller import alignment_live_rt_snapshot
    backend.alignment_live_rt_snapshot=lambda:alignment_live_rt_snapshot(live,now_s=100)
    before=(dict(owner._candidates),owner._active_selection,owner._solver_evidence.rt_revision,len(p.events))
    first=backend.alignment_rt_comparison_snapshot()
    frozen=next(row for row in first['rows'] if row.get('candidate_id')==c.candidate_id)
    assert len(first['rows'])>=2+len(optical_solver_catalog())
    assert first['rows'][0]['value_source']=='LIVE'
    assert frozen['value_source']=='FROZEN'
    from dataclasses import replace as dc_replace
    import math
    live.latest_gps['right']=dc_replace(live.latest_gps['right'],longitude_deg=math.degrees(8/6378137))
    second=backend.alignment_rt_comparison_snapshot()
    assert second['rows'][0]['translation_right_from_left_rdf_m'][0]==pytest.approx(-8)
    assert next(row for row in second['rows'] if row.get('candidate_id')==c.candidate_id)['translation_right_from_left_rdf_m']==frozen['translation_right_from_left_rdf_m']
    assert (dict(owner._candidates),owner._active_selection,owner._solver_evidence.rt_revision,len(p.events))==before
    backend.deleteLater()


def test_facade_source_failures_are_independent(workstation_qapplication):
    from Workstation.application.standalone_backend import StandalonePanelBackend
    from Workstation.tests.test_alignment_live_rt import panel
    p=panel();backend=StandalonePanelBackend(p)
    try:
        snap=backend.alignment_rt_comparison_snapshot()
        assert len(snap['rows'])==2 and 'FROZEN' in snap['source_errors']
        p.workstation_optical_pose_rt_comparison=lambda:{'rows':'invalid container'}
        snap=backend.alignment_rt_comparison_snapshot()
        assert len(snap['rows'])==2 and 'FROZEN' in snap['source_errors']
        p.workstation_optical_pose_rt_comparison=lambda:{'rows':project()}
        def fail():raise RuntimeError('live unavailable')
        backend.alignment_live_rt_snapshot=fail
        snap=backend.alignment_rt_comparison_snapshot()
        assert len(snap['rows'])==1 and 'LIVE' in snap['source_errors']
        assert 'FROZEN' not in snap['source_errors']
    finally:backend.deleteLater()


@pytest.mark.parametrize('changes',[
    {'method':'cloud-far-field-rotation'}, {'solver_config_id':'wrong-config'},
    {'solver_run_id':'another-run'}, {'solver_id':'EPNP'}])
def test_success_does_not_attach_pose_from_another_solver_identity(changes):
    c=replace(candidate(),**changes)
    run=dict(method_id='terrain_pnp',solver_id='SQPNP',solver_config_id='config',solver_run_id='run-old',
             batch_id='batch-old',status='SUCCEEDED',pose_solution_id='pose')
    rows=project((c,),{'solver_runs':[run]})
    row=next(row for row in rows if row['row_id']=='solver:terrain_pnp:config')
    assert row['state']=='ERROR'
    assert row['rotation_right_from_left_rdf'] is None
    assert row['translation_right_from_left_rdf_m'] is None
