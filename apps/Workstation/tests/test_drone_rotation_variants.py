"""Fixed-center Drone Rotation solvers recover independent NED/RDF geometry."""
import math

import pytest

from Workstation.optical_pose.drone import solve_drone_yaw_candidate
from Workstation.workstation_core.operating_intrinsics import OperatingCameraIntrinsics, OperatingIntrinsicsProfile
from Workstation.workstation_core.optical_pose import CameraPoseNed


def rotation():
    # Independent yaw(Z), pitch(Y), roll(X) FRD->NED, then RDF columns
    # [body-right, body-down, body-forward]. No production transform helper.
    yaw, pitch, roll = map(math.radians, (23., -7., 11.))
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    frd = ((cy*cp, cy*sp*sr-sy*cr, cy*sp*cr+sy*sr),
           (sy*cp, sy*sp*sr+cy*cr, sy*sp*cr-cy*sr),
           (-sp, cp*sr, cp*cr))
    return tuple((row[1], row[2], row[0]) for row in frd)


def fixture():
    profile = OperatingIntrinsicsProfile(*(OperatingCameraIntrinsics(
        side=side, width_px=640, height_px=480,
        camera_matrix=((810.,0.,319.), (0.,790.,237.), (0.,0.,1.)),
        distortion_coefficients=(0.,)*5, source_zoom_index=1,
    ) for side in ('left','right')))
    centers = ((7.,-3.,2.), (8.,4.,1.))
    priors = tuple(CameraPoseNed.from_virtual_frd_rpy_deg(
        center_ned_m=center, roll_deg=4., pitch_deg=8., yaw_deg=-12.,
    ) for center in centers)
    rays = ((-3.,-1.,20.), (3.,1.,24.), (2.,-4.,30.), (-2.,2.,18.),
            (4.,3.,26.), (-4.,-4.,22.), (-1.,4.,33.), (1.,-2.,28.))
    r = rotation()
    root = {}
    for side, center in zip(('left','right'), centers):
        root[side] = [dict(
            observed_ray_camera_rdf=tuple(value*(index+1) for value in ray),
            target_point_ned_m=tuple(center[axis] + sum(r[axis][column]*ray[column] for column in range(3)) for axis in range(3)),
            timestamp_alignment_verified=True,
        ) for index, ray in enumerate(rays)]
    return dict(profile=profile, priors=priors, root=root, drone_file_sha256='', annotations={}, artifacts={})


@pytest.mark.parametrize('solver_id', ['wahba_svd', 'wahba_ransac', 'robust_ray_lsq'])
def test_rotation_variants_recover_absolute_rdf_to_ned_and_hold_centers(solver_id):
    inputs = fixture()
    candidate, context = solve_drone_yaw_candidate(**inputs, solver_id=solver_id)
    for side, pose, prior in zip(('left','right'), (candidate.left_pose_ned,candidate.right_pose_ned), inputs['priors']):
        assert pose.center_ned_m == prior.center_ned_m
        for row, expected in zip(pose.rotation_ned_from_camera_rdf, rotation()):
            assert row == pytest.approx(expected, abs=1e-8)
        assert context[side]['mode'] == 'full_rotation'
        assert context[side]['solver_id'] == solver_id
        assert context[side]['inlier_indices'] == list(range(8))
    assert set(candidate.optimized_dofs.selected_names) == {'roll_deg','pitch_deg','yaw_deg'}
    assert dict(candidate.quality_metrics)['left_rotation_rms_chord_residual'] < 1e-8


@pytest.mark.parametrize('solver_id', ['wahba_ransac', 'robust_ray_lsq'])
def test_rotation_robust_variants_preserve_outlier_evidence(solver_id):
    inputs = fixture()
    for side in ('left','right'):
        inputs['root'][side][-1]['observed_ray_camera_rdf'] = (1.,1.,.1)
    candidate, context = solve_drone_yaw_candidate(**inputs, solver_id=solver_id)
    tolerance = 1e-8 if solver_id == 'wahba_ransac' else .006
    for row, expected in zip(candidate.left_pose_ned.rotation_ned_from_camera_rdf, rotation()):
        assert row == pytest.approx(expected, abs=tolerance)
    assert context['left']['outlier_indices'] == [7]
    assert dict(candidate.quality_metrics)['left_seed_inlier_count'] == 7.
    assert dict(candidate.quality_metrics)['left_rotation_rms_chord_residual'] > .1


@pytest.mark.parametrize('solver_id', ['wahba_svd', 'wahba_ransac', 'robust_ray_lsq'])
def test_explicit_full_rotation_refuses_single_target_and_parallel_directions(solver_id):
    inputs = fixture()
    inputs['root']['left'] = inputs['root']['left'][:1]
    with pytest.raises(ValueError, match='at least four'):
        solve_drone_yaw_candidate(**inputs, solver_id=solver_id)
    inputs = fixture()
    inputs['root']['left'] = [dict(inputs['root']['left'][0]) for _ in range(4)]
    with pytest.raises(ValueError, match='degenerate|parallel|fewer than four'):
        solve_drone_yaw_candidate(**inputs, solver_id=solver_id)


def test_legacy_single_target_still_changes_only_yaw():
    inputs = fixture()
    inputs['root'] = {'left': inputs['root']['left'][:1]}
    inputs['root']['left'][0]['camera_center_ned_m'] = inputs['priors'][0].center_ned_m
    candidate, context = solve_drone_yaw_candidate(**inputs)
    assert candidate.optimized_dofs.selected_names == ('yaw_deg',)
    assert context['left']['mode'] == 'yaw_only'
    assert candidate.right_pose_ned is inputs['priors'][1]
    assert candidate.left_pose_ned.center_ned_m == inputs['priors'][0].center_ned_m


def test_explicit_rotation_rejects_backward_rays_and_conflicting_center_contract():
    inputs = fixture()
    inputs['root']['left'][0]['observed_ray_camera_rdf'] = (1.,2.,-3.)
    with pytest.raises(ValueError, match='point forward'):
        solve_drone_yaw_candidate(**inputs, solver_id='wahba_svd')
    inputs = fixture()
    inputs['root']['left'][0]['camera_center_ned_m'] = (99.,88.,77.)
    with pytest.raises(ValueError, match='fixed prior center'):
        solve_drone_yaw_candidate(**inputs, solver_id='wahba_svd')
