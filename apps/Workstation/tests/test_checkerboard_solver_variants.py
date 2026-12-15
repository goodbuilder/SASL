"""Known board-frame->RDF rigs with independently projected pinhole pixels."""
from __future__ import annotations
import math
from types import SimpleNamespace

import numpy as np
import pytest

from Workstation.optical_pose.checkerboard_solvers import solve_checkerboard_candidate
from Workstation.workstation_core.optical_pose import CameraPoseNed, stereo_pose_from_absolute


def _rotation_x(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array(((1., 0., 0.), (0., c, -s), (0., s, c)))


def _rotation_y(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array(((c, 0., s), (0., 1., 0.), (-s, 0., c)))


def _fixture():
    camera = SimpleNamespace(width_px=1280, height_px=960,
                             camera_matrix=((900., 0., 640.), (0., 910., 480.), (0., 0., 1.)),
                             distortion_coefficients=(0.,) * 5)
    profile = SimpleNamespace(left=camera, right=camera, profile_sha256='a' * 64)
    left = CameraPoseNed.from_virtual_frd_rpy_deg(center_ned_m=(13., -7., 2.), roll_deg=2., pitch_deg=-3., yaw_deg=23.)
    relative_rotation = _rotation_y(.025) @ _rotation_x(-.018)
    translation = np.array((-.38, .012, .006))
    right_rotation_ned = np.asarray(left.rotation_ned_from_camera_rdf) @ relative_rotation.T
    right_center_ned = np.asarray(left.center_ned_m) - right_rotation_ned @ translation
    right = CameraPoseNed(tuple(map(tuple, right_rotation_ned)), tuple(right_center_ned))
    board = np.array([(col * .055, row * .055, 0.) for row in range(5) for col in range(7)])
    root = dict(object_frame='board', object_points_board_m=[], image_points_left_px=[], image_points_right_px=[])
    for pitch, roll, offset in ((.12, -.08, (-.12, -.08, 2.2)), (-.22, .18, (-.14, -.1, 2.5)), (.3, .09, (-.1, -.07, 2.0))):
        board_rotation = _rotation_y(pitch) @ _rotation_x(roll)
        left_xyz = (board_rotation @ board.T).T + np.array(offset)
        right_xyz = (relative_rotation @ left_xyz.T).T + translation
        def pixels(xyz):
            return np.column_stack((900 * xyz[:, 0] / xyz[:, 2] + 640, 910 * xyz[:, 1] / xyz[:, 2] + 480)).tolist()
        root['object_points_board_m'].append(board.tolist())
        root['image_points_left_px'].append(pixels(left_xyz))
        root['image_points_right_px'].append(pixels(right_xyz))
    return profile, (left, right), root, relative_rotation, translation


@pytest.mark.parametrize('solver_id', ['stereo_fixed_intrinsics', 'pnp_iterative', 'pnp_sqpnp', 'pnp_ippe'])
def test_checkerboard_solver_recovers_relative_rdf_and_anchored_ned(solver_id):
    profile, priors, root, rotation, translation = _fixture()
    result = solve_checkerboard_candidate(profile=profile, priors=priors, root=root, solver_id=solver_id)
    stereo = stereo_pose_from_absolute(result.left_pose_ned, result.right_pose_ned)
    assert np.asarray(stereo.rotation_right_from_left_rdf) == pytest.approx(rotation, abs=2e-5)
    assert stereo.translation_right_from_left_rdf_m == pytest.approx(translation, abs=2e-5)
    assert result.left_pose_ned is priors[0]
    assert result.right_pose_ned.center_ned_m == pytest.approx(priors[1].center_ned_m, abs=2e-5)
    assert not any(value for _name, value in dict(result.observability_by_side)['left'])
    assert all(value for _name, value in dict(result.observability_by_side)['right'])
    assert dict(result.quality_metrics)['reprojection_rmse_px'] < .001
    assert dict(result.input_hashes)['checkerboard_solver_id'] == solver_id


def test_checkerboard_rejects_board_frame_alias_and_wrong_view_counts():
    profile, priors, root, _rotation, _translation = _fixture()
    root['object_frame'] = 'local_ned'
    with pytest.raises(ValueError, match='object_frame'):
        solve_checkerboard_candidate(profile=profile, priors=priors, root=root, solver_id='pnp_sqpnp')
    root['object_frame'] = 'board'
    root['image_points_left_px'].pop()
    with pytest.raises(ValueError, match='counts differ'):
        solve_checkerboard_candidate(profile=profile, priors=priors, root=root, solver_id='pnp_sqpnp')


def test_checkerboard_stereo_minimum_views_and_ippe_planarity():
    profile, priors, root, _rotation, _translation = _fixture()
    for key in ('object_points_board_m', 'image_points_left_px', 'image_points_right_px'):
        root[key] = root[key][:1]
    with pytest.raises(ValueError, match='three board views'):
        solve_checkerboard_candidate(profile=profile, priors=priors, root=root, solver_id='stereo_fixed_intrinsics')
    root['object_points_board_m'][0][-1][2] = .02
    with pytest.raises(ValueError, match='coplanar'):
        solve_checkerboard_candidate(profile=profile, priors=priors, root=root, solver_id='pnp_ippe')


def test_checkerboard_rejects_offscreen_pixels():
    profile, priors, root, _rotation, _translation = _fixture()
    root['image_points_right_px'][0][0][0] = 1280.
    with pytest.raises(ValueError, match='outside image bounds'):
        solve_checkerboard_candidate(profile=profile, priors=priors, root=root, solver_id='pnp_ippe')


def test_checkerboard_unresolved_ippe_roots_are_not_silently_selected(monkeypatch):
    import cv2
    profile, priors, root, _rotation, _translation = _fixture()
    # Simulate an ambiguous native PnP return: two distinct camera translations
    # have indistinguishable image evidence, and the prior does not prefer one.
    # This checks rejection/selection policy, not the numerical OpenCV solver.
    for key in ('object_points_board_m', 'image_points_left_px', 'image_points_right_px'):
        root[key] = root[key][:1]
    root['image_points_left_px'][0] = root['image_points_right_px'][0]
    rvec = np.zeros((3, 1))
    calls = []
    def fake_generic(*args, **kwargs):
        calls.append(None)
        translations = [np.array((0., 0., 2.)).reshape(3, 1)]
        if len(calls) == 2:
            translations = [np.array((-.38, -.02, 2.)).reshape(3, 1),
                            np.array((-.38, .02, 2.)).reshape(3, 1)]
        return True, [rvec.copy() for _ in translations], translations, None
    monkeypatch.setattr(cv2, 'solvePnPGeneric', fake_generic)
    monkeypatch.setattr(cv2, 'projectPoints', lambda *args, **kwargs: (np.asarray(root['image_points_left_px'][0]).reshape(-1, 1, 2), None))
    anchor = priors[0]
    nrot = np.asarray(anchor.rotation_ned_from_camera_rdf)
    right = CameraPoseNed(anchor.rotation_ned_from_camera_rdf,
                          tuple(np.asarray(anchor.center_ned_m) - nrot @ np.array((-.38, 0., 0.))))
    with pytest.raises(ValueError, match='ambiguity unresolved'):
        solve_checkerboard_candidate(profile=profile, priors=(anchor, right), root=root, solver_id='pnp_ippe')
