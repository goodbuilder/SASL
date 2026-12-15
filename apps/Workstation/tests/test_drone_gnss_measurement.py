"""New profile-backed Method uses own K,D and freezes it without target GT."""
from copy import deepcopy
from types import SimpleNamespace
import hashlib
import json
import pytest
from Workstation.controllers.measurement_view_controller import MeasurementViewController
from Workstation.workstation_core.drone_gnss_calibration import COORDINATE_CONTRACT, validate_profile
from Workstation.workstation_core.measurement_methods import DRONE_GNSS_CALIBRATED, MEASUREMENT_METHOD_IDS
from Workstation.workstation_core.run_evidence import canonical_json_bytes
from Workstation.measurement.drone_gnss import (
    applicability, detached_profile, profile_intrinsics, profile_status, selected_profile,
)


def _profile():
    identity=[[1.,0,0],[0,1.,0],[0,0,1.]]
    def camera(side,fx,center):
        return dict(camera_matrix=[[fx,0,639.5],[0,fx,359.5],[0,0,1.]],
            distortion_coefficients=[0.]*5,width_px=1280,height_px=720,
            rotation_ned_from_camera_rdf=identity,center_ned_m=center,
            camera_serial=side+'-test',zoom_index=8)
    p=dict(schema='drone-gnss-calibration-v1',method_id=DRONE_GNSS_CALIBRATED,
        profile_id='fixture',solver_id='fixed_center_joint',solver_config_id='config:fixture',
        solver_run_id='run:fixture',observation_set_id='observations:fixture',
        coordinate_contract=COORDINATE_CONTRACT,
        origin_gps=dict(latitude_deg=36.,longitude_deg=128.,altitude_m=70.),
        cameras=dict(left=camera('left',1000.,[0.,0,0]),right=camera('right',1200.,[25.,0,0])),
        stereo=dict(rotation_left_to_right=identity,translation_left_to_right_m=[-25.,0,0]),
        timing=dict(basis='app_receive_monotonic',state='SESSION_ESTIMATED',left_offset_s=-.2,right_offset_s=-.3),
        validation=dict(state='ESTIMATED',train_count=12,test_count=8,range_mae_m=0.,position_rmse_m=0.,left_reprojection_px=0.,right_reprojection_px=0.))
    p['profile_sha256']=hashlib.sha256(canonical_json_bytes(p)).hexdigest()
    return validate_profile(p)


def _evidence():
    return {s:dict(frame_width_px=1280,frame_height_px=720,camera_serial=s+'-test',zoom_index=8)
            for s in ('left','right')}


def _controller(p):
    loaded={'profile':p}
    owner=SimpleNamespace(_candidates={},_active_selection=None,
        _intrinsics_snapshot=lambda **kw:dict(profile=None,applicability=dict(geometry_allowed=False,reasons=['no global K'],profile_sha256=''),camera_evidence=_evidence()),
        operating_intrinsics_profile_for_geometry=lambda:None,
        _operating_intrinsics_profile=lambda:None)
    panel=SimpleNamespace(active_intrinsics=None,checkerboard_extrinsics_profile=None,
        optical_pose_extrinsics_profile=None,settings=SimpleNamespace(),
        _workstation_setting=lambda name,default=None:default,
        _optical_pose_controller=lambda:owner,
        workstation_drone_gnss_calibration_profile=lambda:deepcopy(loaded['profile']))
    c=MeasurementViewController(panel)
    c._measurement_live_readiness=lambda:(False,False,('Pixhawk unavailable','GNSS unavailable'),())
    c._baseline_yaw_selection_preview=lambda:(None,None,None)
    return c,panel,loaded


def test_new_method_is_registered_but_not_an_optical_capture_solver():
    from Workstation.optical_pose.solver_batch import optical_solver_catalog
    assert DRONE_GNSS_CALIBRATED in MEASUREMENT_METHOD_IDS
    methods={x.method_id for x in optical_solver_catalog()}
    assert len(methods)==10
    assert DRONE_GNSS_CALIBRATED not in methods


def test_own_k_readiness_without_global_k_or_live_sensors():
    c,panel,_=_controller(_profile())
    rows=c._measurement_method_statuses()
    status=next(x for x in rows if x.method_id==DRONE_GNSS_CALIBRATED)
    assert status.ready, status.reasons
    assert not status.requires_live_gnss and not status.requires_live_pixhawk
    assert status.solver_id=='fixed_center_joint'
    assert status.solver_config_id and status.solver_run_id and status.observation_set_id
    assert any('ESTIMATED' in w for w in status.warnings)
    assert panel.active_intrinsics is None


@pytest.mark.parametrize('field,value',[('frame_width_px',640),('frame_height_px',1080),('camera_serial','swapped'),('zoom_index',7)])
def test_known_camera_mismatch_blocks_only_this_profile(field,value):
    evidence=_evidence();evidence['left'][field]=value
    status=profile_status(_profile(),evidence)
    assert not status.ready and status.reasons


def test_unknown_identity_is_visible_and_not_invented():
    evidence=_evidence();evidence['left']['camera_serial']=None;evidence['right']['zoom_index']=None
    status=profile_status(_profile(),evidence)
    assert status.ready
    assert any('identity not fully verified' in w for w in status.warnings)
    assert any('zoom not fully verified' in w for w in status.warnings)


def test_geometry_adapter_uses_own_k_and_records_timing_as_unapplied():
    p=_profile();c,panel,_=_controller(p);status=profile_status(p,_evidence());evidence={}
    result=c.services.geometry._measurement_intrinsics_result_for_method(status,pose_evidence_out=evidence)
    assert result.left.camera_matrix[0][0]==1000.
    assert result.right.camera_matrix[0][0]==1200.
    assert result.extrinsics.translation_left_to_right_m==[-25.,0.,0.]
    assert evidence['profile_sha256']==p['profile_sha256']
    assert evidence['timing']['runtime_offsets_applied'] is False
    assert evidence['timing']['runtime_state']=='RECHECK_REQUIRED'
    assert panel.active_intrinsics is None
    from Workstation.workstation_core.triangulation import triangulate_pixels_with_relative_pose
    point=triangulate_pixels_with_relative_pose(left_pixel=(649.5,366.1666666666667),
        right_pixel=(551.5,367.5),left_intrinsics=result.left,right_intrinsics=result.right,
        rotation_right_to_left=[[1.,0,0],[0,1.,0],[0,0,1.]],translation_right_in_left_m=(25.,0,0))
    assert point is not None
    assert point.point_left_rdf_m==pytest.approx([3.,2.,300.],abs=1e-7)


def test_new_measurement_freezes_bundle_against_later_file_reload():
    p=_profile();c,_,loaded=_controller(p)
    config=c.measurement_method_config_for_new_measurement()
    frozen=config['measurement_frozen_comparison_inputs']
    assert frozen[DRONE_GNSS_CALIBRATED]['profile']['profile_sha256']==p['profile_sha256']
    q=deepcopy(p);q['profile_id']='later';q.pop('profile_sha256');q['profile_sha256']=hashlib.sha256(canonical_json_bytes(q)).hexdigest();loaded['profile']=q
    old=selected_profile(frozen_declared=True,frozen_inputs=frozen,live_reader=lambda:loaded['profile'])
    assert old['profile_id']=='fixture'
    old['cameras']['left']['camera_matrix'][0][0]=42
    assert frozen[DRONE_GNSS_CALIBRATED]['profile']['cameras']['left']['camera_matrix'][0][0]==1000
    c.services.geometry.methods_state._measurement_frozen_comparison_inputs_declared=True
    c.services.geometry.methods_state._measurement_frozen_comparison_inputs=frozen
    r=c.services.geometry._measurement_intrinsics_result_for_method(profile_status(p,_evidence()))
    assert r.left.camera_matrix[0][0]==1000


def test_profile_integrity_and_missing_frozen_input_fail_closed():
    p=_profile();p['cameras']['left']['camera_matrix'][0][0]=5
    with pytest.raises(ValueError,match='SHA-256'):
        detached_profile(p)
    assert selected_profile(frozen_declared=True,frozen_inputs={},live_reader=lambda:pytest.fail('must not read a later file')) is None


def test_new_method_has_independent_recording_sheets():
    from Workstation.workstation_core.measurement_record import METHOD_SHEET_NAMES as record
    from Workstation.workstation_core.session_review import METHOD_SHEET_NAMES as review
    assert record[DRONE_GNSS_CALIBRATED]=='20_Drone_GNSS_Cal'
    assert review[DRONE_GNSS_CALIBRATED]=='M_Drone_GNSS_Cal'


def test_behind_camera_is_blocked_for_new_method_and_raw_evidence_retained():
    from dataclasses import replace
    from Workstation.tests.test_method_evaluation import _attempt,_request
    from Workstation.workstation_core.method_evaluation import evaluate_method_request
    initial=_attempt()
    bad_extrinsics=replace(initial.intrinsics.checkerboard_extrinsics,translation_left_to_right_m=(.4,0,0))
    signed=replace(initial,intrinsics=replace(initial.intrinsics,checkerboard_extrinsics=bad_extrinsics))
    new=replace(signed,measurement_method_id=DRONE_GNSS_CALIBRATED)
    blocked=evaluate_method_request(_request(DRONE_GNSS_CALIBRATED,attempt_payload=new.canonical_payload()))
    assert blocked.status=='BLOCKED'
    assert blocked.reasons==('drone_gnss_target_behind_camera',)
    assert blocked.result['triangulated']['left_depth_m']<0
    old=evaluate_method_request(_request(attempt_payload=signed.canonical_payload()))
    assert old.status in {'VALID','ESTIMATED'}
    assert old.result['triangulated']['left_depth_m']<0


def test_profile_pair_through_frozen_plan_evaluation_and_record_projection():
    from dataclasses import replace
    from Workstation.tests.test_method_evaluation import _attempt
    from Workstation.tests.measurement_fixtures import frozen_snapshot
    from Workstation.measurement.frozen_inputs import FrozenPairInputs,FrozenGeometryInputs,FrozenMethodGeometry
    from Workstation.workstation_core.measurement_attempt import StereoIntrinsicsSnapshot
    from Workstation.measurement.drone_gnss import pose_evidence
    from Workstation.measurement.planning import plan_frozen_pair
    from Workstation.measurement.projection import ResultProjectionService
    from Workstation.workstation_core.method_evaluation import evaluate_method_request,MethodEvaluationBundle,METHOD_EVALUATION_BUNDLE_SCHEMA_V2
    p=_profile();status=profile_status(p,_evidence());initial=_attempt()
    def detection(side,u,v):
        original=getattr(initial,side+'_detection')
        return replace(original,width_px=1280,height_px=720,bbox_xyxy_px=(u-1,v-1,u+1,v+1),center_px=(u,v))
    intrinsics=StereoIntrinsicsSnapshot.from_result(profile_intrinsics(p),active_zoom_level=8,
        selected_profile_path='profile:drone-gnss:'+p['profile_sha256'])
    attempt=replace(initial,left_detection=detection('left',649.5,366.1666666666667),
        right_detection=detection('right',551.5,367.5),intrinsics=intrinsics,
        measurement_method_id=DRONE_GNSS_CALIBRATED,measurement_method_instance_id=status.instance_id)
    snapshot=frozen_snapshot(attempt)
    context=FrozenGeometryInputs(config=attempt.geometry_config,statuses=(status,),
        methods={(status.method_id,status.instance_id):FrozenMethodGeometry(intrinsics=intrinsics,pose_evidence_json=json.dumps(pose_evidence(p)))},errors={},
        generation_id='fixture',selection_reason='explicit',selected_method_id=status.method_id,selected_instance_id=status.instance_id)
    frozen=FrozenPairInputs(physical_key=('fixture',),snapshot=snapshot,
        requested_timestamp_basis='app_receive_monotonic',timestamp_basis='app_receive_monotonic',timing_fallback_reason='',pair_timing_decision=None,
        left_pairing_timestamp_s=1.,right_pairing_timestamp_s=1.01,created_monotonic_s=1.02,created_wall_s=2.,detection_midpoint_s=1.005,
        left_detection=attempt.left_detection,right_detection=attempt.right_detection,left_attitude=None,right_attitude=None,
        left_attitude_age_s=None,right_attitude_age_s=None,left_gps=None,right_gps=None,measurement_start=None,reused_inputs=(),geometry_inputs=context)
    plan=plan_frozen_pair(frozen,enqueued_monotonic_ns=1)
    request=next(r for r in plan.requests if r.method_id==DRONE_GNSS_CALIBRATED)
    assert request.attempt_payload is not None,request.blocked_reasons
    outcome=evaluate_method_request(request)
    assert outcome.status=='ESTIMATED',outcome.reasons
    assert outcome.result['triangulated']['source_point_left_rdf_m']==pytest.approx([3.,2.,300.],abs=1e-6)
    assert outcome.attempt_payload['left_gps'] is None
    assert outcome.attempt_payload['right_gps'] is None
    bundle=MethodEvaluationBundle(measurement_id=plan.snapshot.measurement_id,pair_id=plan.snapshot.pair_id,
        pair_sequence=plan.snapshot.pair_sequence,snapshot_sha256=plan.snapshot.canonical_sha256(),request_generation=plan.snapshot.pair_sequence,
        outcomes=(outcome,),schema=METHOD_EVALUATION_BUNDLE_SCHEMA_V2)
    projection=ResultProjectionService(state=None,inputs=None,actions=None)
    row=projection._method_result_row(bundle,outcome)
    assert row['method_id']==DRONE_GNSS_CALIBRATED
    assert row['solver_id']=='fixed_center_joint'
    from Workstation.workstation_core.immutable_json import thaw_json
    assert p['profile_sha256'] in json.dumps(thaw_json(outcome.attempt_payload))
