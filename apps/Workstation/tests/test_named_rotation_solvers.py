"""Named base algorithms retain NED/RDF math and have explicit input contracts."""
from dataclasses import replace
import threading

import numpy as np
import pytest

from Workstation.controllers.optical_pose_controller import OpticalPoseController
from Workstation.optical_pose.drone import solve_drone_yaw_candidate
from Workstation.optical_pose.solver_batch import optical_solver_catalog
from Workstation.workstation_core.optical_pose import CameraPoseNed
from Workstation.tests.test_drone_rotation_variants import fixture, rotation
from Workstation.tests.test_optical_pose_controller_integration import _yaw90_panel, _mountain_annotations


def test_catalog_and_ui_expose_named_algorithms_without_legacy_choice(workstation_qapplication):
    from Workstation.workspace_views.optical_pose import OpticalPosePane
    catalog = optical_solver_catalog()
    assert all(spec.solver_id != 'legacy' for spec in catalog)
    pane = OpticalPosePane()
    try:
        pane.apply_snapshot({'solver_catalog':[spec.to_record() for spec in catalog]})
        for method in ('mountain_gnss','cloud_gnss'):
            widget = pane.methods.solver_lists[method]
            names = [widget.item(i).text() for i in range(widget.count())]
            assert 'gnss_robust_lsq' in names
            assert 'legacy' not in names
        widget = pane.methods.solver_lists['drone_rtk_rotation_hybrid']
        names = [widget.item(i).text() for i in range(widget.count())]
        assert 'yaw_closed_form' in names and 'rotation_ray_lsq' in names
        assert 'legacy' not in names
    finally:
        pane.deleteLater();workstation_qapplication.processEvents()


@pytest.mark.parametrize('method,old_command', [
    ('mountain_gnss','solve_workstation_optical_pose_gnss_mountain'),
    ('cloud_gnss','solve_workstation_optical_pose_cloud_rotation')])
def test_named_gnss_pipeline_executes_and_keeps_compatibility_math(tmp_path,method,old_command):
    owner = OpticalPoseController(_yaw90_panel(tmp_path))
    frozen = owner.capture_workstation_optical_pose_burst({})
    annotations = _mountain_annotations(frozen)
    getattr(owner,old_command)({'annotations':annotations})
    previous = list(owner._candidates.values())[-1]
    spec = next(s for s in optical_solver_catalog() if s.method_id==method and s.solver_id=='gnss_robust_lsq')
    job = owner.prepare_workstation_optical_pose_solver_batch({
        'method_id':method,'solver_config_ids':[spec.config_id],'annotations':annotations})
    results = job.run(threading.Event(),owner.commit_workstation_optical_pose_solver_run)
    row = results[0].to_record()
    assert row['status']=='SUCCEEDED',row
    assert row['solver_id']=='gnss_robust_lsq'
    candidate = results[0].candidate
    for new,old in zip((candidate.left_pose_ned,candidate.right_pose_ned),
                       (previous.left_pose_ned,previous.right_pose_ned)):
        np.testing.assert_allclose(new.rotation_ned_from_camera_rdf,old.rotation_ned_from_camera_rdf,atol=1e-12)
        assert new.center_ned_m==pytest.approx(old.center_ned_m)
    assert candidate.right_pose_ned.center_ned_m==pytest.approx((0.,2.,.25))
    assert dict(candidate.input_hashes)['rotation_solver_id']=='gnss_robust_lsq'
    evidence = owner.workstation_solver_evidence_snapshot()
    assert evidence['solver_configs'][-1]['solver_id']=='gnss_robust_lsq'
    assert evidence['solver_runs'][-1]['solver_id']=='gnss_robust_lsq'
    if method=='cloud_gnss':
        assert any('GNSS baseline direction only conditions' in text for text in candidate.warnings)
        assert not any('GNSS baseline is not used' in text for text in candidate.warnings)


def test_yaw_closed_form_uses_one_observation_and_preserves_roll_pitch_centers():
    inputs=fixture()
    inputs['priors']=tuple(CameraPoseNed.from_virtual_frd_rpy_deg(
        center_ned_m=p.center_ned_m,roll_deg=11.,pitch_deg=-7.,yaw_deg=-12.) for p in inputs['priors'])
    for side,prior in zip(('left','right'),inputs['priors']):
        row=dict(inputs['root'][side][0],camera_center_ned_m=prior.center_ned_m)
        inputs['root'][side]=[row]
    candidate,context=solve_drone_yaw_candidate(**inputs,solver_id='yaw_closed_form')
    old,_=solve_drone_yaw_candidate(**inputs,solver_id='legacy')
    assert candidate.optimized_dofs.selected_names==('yaw_deg',)
    for side,pose,prior,previous in zip(('left','right'),
        (candidate.left_pose_ned,candidate.right_pose_ned), inputs['priors'],(old.left_pose_ned,old.right_pose_ned)):
        np.testing.assert_allclose(pose.rotation_ned_from_camera_rdf,rotation(),atol=1e-10)
        assert pose==previous
        assert pose.center_ned_m==prior.center_ned_m
        assert context[side]['mode']=='yaw_only'
        assert context[side]['solver_id']=='yaw_closed_form'


@pytest.mark.parametrize('count',[2,8])
def test_rotation_ray_lsq_recovers_known_rotation_with_fixed_ned_centers(count):
    inputs=fixture()
    for side in ('left','right'):inputs['root'][side]=inputs['root'][side][:count]
    candidate,context=solve_drone_yaw_candidate(**inputs,solver_id='rotation_ray_lsq')
    old,_=solve_drone_yaw_candidate(**inputs,solver_id='legacy')
    assert set(candidate.optimized_dofs.selected_names)=={'roll_deg','pitch_deg','yaw_deg'}
    for side,pose,prior,previous in zip(('left','right'),
        (candidate.left_pose_ned,candidate.right_pose_ned), inputs['priors'],(old.left_pose_ned,old.right_pose_ned)):
        np.testing.assert_allclose(pose.rotation_ned_from_camera_rdf,rotation(),atol=1e-7)
        assert pose==previous
        assert pose.center_ned_m==prior.center_ned_m
        assert context[side]['mode']=='full_rotation'
        assert context[side]['solver_id']=='rotation_ray_lsq'
        assert 'inlier_indices' not in context[side]  # Ordinary LSQ is not a consensus filter.


def test_named_drone_algorithms_do_not_silently_switch_with_observation_count():
    inputs=fixture()
    with pytest.raises(ValueError,match='requires exactly one'):
        solve_drone_yaw_candidate(**inputs,solver_id='yaw_closed_form')
    inputs['root']['left']=inputs['root']['left'][:1]
    with pytest.raises(ValueError,match='requires at least two'):
        solve_drone_yaw_candidate(**inputs,solver_id='rotation_ray_lsq')
