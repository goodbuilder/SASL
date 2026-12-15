"""Independent NED-center and SO(3) checks for explicit-source composition."""
from dataclasses import replace
import pytest

from Workstation.optical_pose.combined_solvers import solve_combined_candidate
from Workstation.workstation_core.optical_pose import CameraPoseNed, OpticalPoseCandidate, PoseDofMask, POSE_DOF_NAMES, pose_parameters_from_camera_pose


R = ("roll_deg", "pitch_deg", "yaw_deg")
T = ("north_m", "east_m", "down_m")


def pose(yaw=0., center=(1., 2., 3.)):
    return CameraPoseNed.from_virtual_frd_rpy_deg(center_ned_m=center, roll_deg=0., pitch_deg=0., yaw_deg=yaw)


def source(identity, names, yaw=0., center=(1., 2., 3.)):
    return OpticalPoseCandidate(
        candidate_id=identity, method="fixture", left_pose_ned=pose(yaw, center),
        right_pose_ned=pose(yaw, (center[0] + 7., center[1] + 11., center[2] - 2.)),
        optimized_dofs=PoseDofMask.from_names(names),
        observability=tuple((name, name in names) for name in POSE_DOF_NAMES),
    )


def test_explicit_dof_composition_keeps_prior_and_source_ownership():
    priors = (pose(-12., (40., 50., 60.)), pose(-12., (47., 61., 58.)))
    rotation = source("r", R, 25.)
    translation = source("t", T, 99., (8., -4., 2.))
    result = solve_combined_candidate(candidates=(rotation, translation), priors=priors,
                                      candidate_dofs={"r": ["yaw_deg"], "t": ["east_m"]})
    assert result.left_pose_ned.center_ned_m == (40., -4., 60.)
    assert result.right_pose_ned.center_ned_m == (47., 7., 58.)
    assert pose_parameters_from_camera_pose(result.left_pose_ned).yaw_deg == pytest.approx(25.)
    assert set(result.optimized_dofs.selected_names) == {"yaw_deg", "east_m"}
    assert result.source_observation_ids == ("r", "t")
    assert result.solver_id == "explicit_dof_selection"


def test_equal_so3_mean_crosses_wrap_boundary_and_centers_average_in_ned():
    a = source("a", R + T, 170., (2., 4., 6.))
    b = source("b", R + T, -170., (8., -2., 10.))
    result = solve_combined_candidate(candidates=(a, b), priors=(pose(), pose()), solver_id="so3_equal_weight")
    expected = pose(180.).rotation_ned_from_camera_rdf
    for actual_row, expected_row in zip(result.left_pose_ned.rotation_ned_from_camera_rdf, expected):
        assert actual_row == pytest.approx(expected_row, abs=1.e-12)
    assert result.left_pose_ned.center_ned_m == (5., 1., 8.)
    assert result.right_pose_ned.center_ned_m == (12., 12., 6.)
    assert "covariance" in result.warnings[0]


def test_equal_fusion_averages_only_selected_position_axes_and_keeps_prior_rotation():
    a = source("a", T, center=(2., 4., 6.))
    b = source("b", T, center=(8., -2., 10.))
    prior = pose(33., (77., 88., 99.))
    result = solve_combined_candidate(candidates=(a, b), priors=(prior, prior),
        candidate_dofs={"a": ["north_m"], "b": ["north_m", "down_m"]}, solver_id="so3_equal_weight")
    assert result.left_pose_ned.center_ned_m == (5., 88., 10.)
    assert result.left_pose_ned.rotation_ned_from_camera_rdf == prior.rotation_ned_from_camera_rdf
    assert set(result.optimized_dofs.selected_names) == {"north_m", "down_m"}


def test_invalid_overlap_unobservable_partial_rotation_and_ambiguous_mean_rejected():
    a = source("a", R, 0.)
    b = source("b", R, 180.)
    priors = (pose(), pose())
    with pytest.raises(ValueError, match="overlapping"):
        solve_combined_candidate(candidates=(a, b), priors=priors)
    with pytest.raises(ValueError, match="full observable rotation"):
        solve_combined_candidate(candidates=(a, b), priors=priors,
            candidate_dofs={"a": ["yaw_deg"]}, solver_id="so3_equal_weight")
    with pytest.raises(ValueError, match="ambiguous"):
        solve_combined_candidate(candidates=(a, b), priors=priors, solver_id="so3_equal_weight")
    unobservable = replace(a, observability=tuple((name, False) for name in POSE_DOF_NAMES), observability_by_side=())
    with pytest.raises(ValueError, match="not observable"):
        solve_combined_candidate(candidates=(unobservable, b), priors=priors, solver_id="so3_equal_weight")
    with pytest.raises(ValueError, match="at least two"):
        solve_combined_candidate(candidates=(a, a), priors=priors)
