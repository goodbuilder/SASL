"""A board-derived relative pose applies without pretending its anchor was measured."""
from dataclasses import replace

import pytest

from Workstation.controllers.optical_pose_controller import OpticalPoseController
from Workstation.optical_pose.checkerboard_solvers import solve_checkerboard_candidate
from Workstation.tests.test_checkerboard_solver_variants import _fixture
from Workstation.tests.test_optical_pose_controller_integration import _panel
from Workstation.workstation_core.calibration import save_stereo_extrinsics_json, load_stereo_extrinsics_json
from Workstation.workstation_core.optical_pose import CameraPoseNed, POSE_DOF_NAMES


def _ready_candidate(tmp_path):
    panel = _panel(tmp_path)
    controller = OpticalPoseController(panel)
    controller.capture_workstation_optical_pose_burst({})
    priors = controller._resolve_prior_poses({}, prefer_frozen=True)
    _profile, _poses, root, _rotation, _translation = _fixture()
    # Reproject the independent board fixture onto the real controller test
    # camera's exact 640x480, fx=fy=800 operating K,D.
    for key in ('image_points_left_px', 'image_points_right_px'):
        root[key] = [[[(u - 640.) / 900. * 800. + 320.,
                       (v - 480.) / 910. * 800. + 240.] for u, v in view]
                     for view in root[key]]
    candidate = solve_checkerboard_candidate(profile=panel.operating_intrinsics_profile,
        priors=priors, root=root, solver_id='pnp_sqpnp')
    candidate = replace(candidate, solver_id='pnp_sqpnp', solver_config_id='config:apply',
                        solver_run_id='run:apply', observation_set_id='input:apply', batch_id='batch:apply')
    return panel, controller, priors, candidate


def test_real_checkerboard_apply_preserves_exact_prior_and_reload_roles(tmp_path):
    panel, controller, priors, candidate = _ready_candidate(tmp_path)
    assert not any(value for _name, value in dict(candidate.observability_by_side)['left'])
    controller.register_workstation_optical_pose_candidate(candidate, prior_poses=priors)
    result = controller.apply_workstation_optical_pose_candidate({'candidate_id': candidate.candidate_id})
    assert result['state'] == 'ACTIVE'
    assert controller._active_poses[0] is priors[0]
    profile = panel.optical_pose_extrinsics_profile
    assert profile.metadata['pose_roles'] == {'left': 'reference_prior_anchor', 'right': 'estimated_relative_pose'}
    assert profile.metadata['left_pose']['center_ned_m'] == list(priors[0].center_ned_m)
    assert profile.metadata['left_pose']['rotation_ned_from_camera_rdf'] == [list(row) for row in priors[0].rotation_ned_from_camera_rdf]
    assert profile.extrinsics.reprojection_error_px == dict(candidate.quality_metrics)['reprojection_rmse_px']
    assert not any(value for _name, value in dict(controller._candidates[candidate.candidate_id].observability_by_side)['left'])
    path = tmp_path / 'selected-checkerboard.json'
    save_stereo_extrinsics_json(path, profile)
    loaded = load_stereo_extrinsics_json(path)
    assert loaded.metadata['pose_roles'] == profile.metadata['pose_roles']
    assert loaded.metadata['left_pose'] == profile.metadata['left_pose']
    assert loaded.metadata['solver_id'] == 'pnp_sqpnp'
    assert loaded.extrinsics == profile.extrinsics


@pytest.mark.parametrize('forgery', ['left_center', 'left_rotation', 'right_yaw', 'other_method'])
def test_checkerboard_anchor_exception_is_narrow_and_fails_before_commit(tmp_path, forgery):
    panel, controller, priors, candidate = _ready_candidate(tmp_path)
    if forgery == 'left_center':
        left = CameraPoseNed(candidate.left_pose_ned.rotation_ned_from_camera_rdf,
                             tuple(value + (1. if index == 0 else 0.) for index, value in enumerate(candidate.left_pose_ned.center_ned_m)))
        candidate = replace(candidate, left_pose_ned=left)
        message = 'reference anchor differs'
    elif forgery == 'left_rotation':
        candidate = replace(candidate, left_pose_ned=CameraPoseNed.from_virtual_frd_rpy_deg(
            center_ned_m=priors[0].center_ned_m, roll_deg=7., pitch_deg=4., yaw_deg=13.))
        message = 'reference anchor differs'
    elif forgery == 'right_yaw':
        candidate = replace(candidate, observability_by_side=(
            ('left', tuple((name, False) for name in POSE_DOF_NAMES)),
            ('right', tuple((name, name != 'yaw_deg') for name in POSE_DOF_NAMES))))
        message = 'not observable on right camera: yaw_deg'
    else:
        candidate = replace(candidate, method='drone-rtk-multiview-r-t')
        message = 'not observable on both camera sides'
    before = panel.active_intrinsics
    controller.register_workstation_optical_pose_candidate(candidate, prior_poses=priors)
    with pytest.raises(ValueError, match=message):
        controller.apply_workstation_optical_pose_candidate({'candidate_id': candidate.candidate_id})
    assert controller._active_selection is None
    assert controller._active_poses is None
    assert panel.active_intrinsics is before
