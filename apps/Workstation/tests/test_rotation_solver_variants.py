"""Independent RDF rotation and normalized-image fixtures for solver variants."""
from __future__ import annotations

import math
import numpy as np
import pytest

from Workstation.optical_pose.mountain import (
    _solve_mountain_multistart,
    solve_cloud_far_field_rotation,
    solve_mountain_candidate,
)
from Workstation.optical_pose.horizon import HorizonPoseSolver, fit_horizon_ransac_tls
from Workstation.workstation_core.optical_pose import CameraPoseNed
from Workstation.workstation_core.pose_solvers import MountainRotationConfig, fit_normalized_horizon_line


def _cloud_fixture():
    # Independent right-from-left rotation around optical Forward (RDF z).
    angle = math.radians(8.0)
    rotation = np.array(((math.cos(angle), -math.sin(angle), 0.),
                         (math.sin(angle), math.cos(angle), 0.), (0., 0., 1.)))
    left = np.array(((-.4, -.3, 1), (-.2, .25, 1), (.35, -.1, 1),
                     (.15, .4, 1), (-.3, .1, 1), (.45, .2, 1),
                     (.1, -.35, 1), (-.1, -.15, 1)), dtype=float)
    return rotation, left, (rotation @ left.T).T


@pytest.mark.parametrize('solver_id', ['wahba_svd', 'wahba_ransac'])
def test_cloud_recovers_proper_rdf_rotation_without_ray_length_weight(solver_id):
    expected, left, right = _cloud_fixture()
    result = solve_cloud_far_field_rotation(left, right * np.arange(1, len(right) + 1)[:, None], solver_id=solver_id)
    assert result.apply_eligible
    assert result.jacobian_rank == 3
    assert result.angular_rms_rad < 1e-12
    assert np.asarray(result.rotation_right_from_left_rdf) == pytest.approx(expected, abs=1e-12)
    assert np.linalg.det(result.rotation_right_from_left_rdf) == pytest.approx(1.)


def test_cloud_ransac_rejects_outlier_and_is_deterministic():
    expected, left, right = _cloud_fixture()
    right[-1] = (0.6, 0.7, 1.)
    first = solve_cloud_far_field_rotation(left, right, solver_id='wahba_ransac')
    second = solve_cloud_far_field_rotation(left, right, solver_id='wahba_ransac')
    assert first == second
    assert first.apply_eligible
    assert first.outlier_indices == (7,)
    assert np.asarray(first.rotation_right_from_left_rdf) == pytest.approx(expected, abs=1e-12)
    assert first.angular_residuals_rad[-1] > .1


def test_cloud_degenerate_rays_and_unknown_solver_are_rejected():
    rays = [(0., 0., 1.)] * 4
    with pytest.raises(ValueError, match='degenerate'):
        solve_cloud_far_field_rotation(rays, rays)
    with pytest.raises(ValueError, match='unsupported'):
        solve_cloud_far_field_rotation(rays, rays, solver_id='unknown')


def test_mountain_multistart_retains_gnss_direction_epipolar_contract():
    angle = math.radians(5.)
    rotation = np.array(((math.cos(angle), 0, math.sin(angle)), (0, 1, 0),
                         (-math.sin(angle), 0, math.cos(angle))))
    points = np.array(((-5, -3, 30), (4, -2, 38), (-3, 4, 45),
                       (7, 5, 34), (-8, 1, 52), (2, -6, 41), (6, 2, 60)), dtype=float)
    baseline = np.array((2., .5, .2))
    right_points = (rotation @ (points - baseline).T).T
    left = points / points[:, 2, None]
    right = right_points / right_points[:, 2, None]
    result = _solve_mountain_multistart(left_bearings=left, right_bearings=right,
                                      baseline=baseline, prior=np.eye(3),
                                      config=MountainRotationConfig())
    assert result.apply_eligible
    assert result.sampson_rms_normalized < 1e-8
    assert np.asarray(result.rotation_right_from_left_rdf) == pytest.approx(rotation, abs=1e-5)


def test_horizon_ransac_tls_recovers_horizontal_with_outlier():
    points = [(-.5, .1), (-.35, .1), (-.2, .1), (0., .1), (.2, .1), (.4, .1), (.5, .6)]
    robust = fit_horizon_ransac_tls(points, expected_gravity_camera_rdf=(0., 1., 0.))
    ordinary = fit_normalized_horizon_line(points, expected_gravity_camera_rdf=(0., 1., 0.))
    assert robust.roll_deg == pytest.approx(0., abs=1e-10)
    assert abs(ordinary.roll_deg) > 1.
    assert robust.rms_normalized < 1e-12


def test_horizon_ransac_rejects_spherical_model_and_unknown_solver():
    prior = CameraPoseNed.from_virtual_frd_rpy_deg(center_ned_m=(0., 0., 0.), roll_deg=0., pitch_deg=0., yaw_deg=0.)
    solver = HorizonPoseSolver()
    with pytest.raises(ValueError, match='spherical horizon'):
        solver._solve_horizon_roll_pitch([(-1., 0.), (0., 0.), (1., 0.)],
                                         horizon_model='spherical_geometric', dip_rad=.001,
                                         prior=prior, solver_id='ransac_tls')
    with pytest.raises(ValueError, match='unsupported'):
        solve_mountain_candidate({}, profile=None, priors=None, reference=None,
                                 annotations=None, artifacts=None, rotation_only=False,
                                 simultaneity=None, solver_id='wahba_svd')
