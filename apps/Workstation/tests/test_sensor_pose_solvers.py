"""Asymmetric optical RDF/NED fixtures for stationary sensor-window estimators."""
from copy import deepcopy
import math

import numpy as np
import pytest

from Workstation.optical_pose.sensor_solvers import (
    SENSOR_WINDOW_SCHEMA, SENSOR_ORIENTATION_FRAME, SENSOR_YAW90_CONTRACT,
    solve_sensor_pose_candidate,
)
from Workstation.workstation_core.optical_pose import CameraPoseNed, pose_parameters_from_camera_pose
from Workstation.workstation_core.measurement_methods import (
    PIXHAWK_RTK_LIVE, PIXHAWK_RP_GPS_BASELINE_YAW, measurement_method_id_for_candidate,
)


def _pose(yaw, center, side):
    # Mount is already applied: optical RDF columns are asymmetric NED vectors,
    # not Pixhawk body FRD or an identity rotation.
    return CameraPoseNed.from_virtual_frd_rpy_deg(
        center_ned_m=center, roll_deg=7. if side == "left" else -11.,
        pitch_deg=-4. if side == "left" else 13., yaw_deg=yaw,
    )


def _root(yaws=(24., 24., 24.), *, outlier=False):
    baseline = np.array((2., -1., .3))
    origin = np.array((12., -3., 7.))
    rows = []
    for index, yaw in enumerate(yaws):
        left = _pose(yaw, origin, "left")
        right = _pose(yaw + 17., origin + baseline, "right")
        if outlier and index == len(yaws) - 1:
            right = _pose(yaw + 17., origin + baseline + np.array((30., 5., -9.)), "right")
        rows.append(dict(sample_id=f"sample:{index}", timestamp_ns=1_000_000_000 + index * 100_000_000,
            baseline_ned_m=list(np.asarray(right.center_ned_m) - left.center_ned_m),
            left=dict(rotation_ned_from_camera_rdf=left.rotation_ned_from_camera_rdf, center_ned_m=left.center_ned_m),
            right=dict(rotation_ned_from_camera_rdf=right.rotation_ned_from_camera_rdf, center_ned_m=right.center_ned_m)))
    return dict(schema=SENSOR_WINDOW_SCHEMA, position_frame="local_ned", position_unit="m",
        position_axis_order=["north", "east", "down"], camera_axis_order=["right", "down", "forward"],
        orientation_frame=SENSOR_ORIENTATION_FRAME, origin_id="origin:p1:capture", stationary=True,
        timestamp_basis="host_monotonic_ns", samples=rows)


def _solve(root, solver="so3_mean", method=PIXHAWK_RTK_LIVE):
    # Priors deliberately disagree; a solver must consume the provided history.
    prior = CameraPoseNed.from_virtual_frd_rpy_deg(center_ned_m=(-99., 2., -4.),
        roll_deg=0., pitch_deg=0., yaw_deg=130.)
    return solve_sensor_pose_candidate(priors=(prior, prior), root=root, method_id=method, solver_id=solver)


def test_raw_latest_preserves_mounted_rotation_and_absolute_ned_optical_centers():
    root = _root((5., 17., 32.))
    result = _solve(root, "raw_latest")
    assert result.left_pose_ned.rotation_ned_from_camera_rdf == root["samples"][-1]["left"]["rotation_ned_from_camera_rdf"]
    assert result.right_pose_ned.center_ned_m == pytest.approx((14., -4., 7.3))
    assert result.left_pose_ned.center_ned_m == (12., -3., 7.)
    assert result.source_observation_ids == ("sample:2",)
    assert measurement_method_id_for_candidate(result.method) == PIXHAWK_RTK_LIVE
    assert dict(result.quality_metrics)["inlier_count"] == 1
    assert "mount already applied" in result.warnings[1]


def test_so3_mean_handles_heading_wrap_without_euler_average():
    result = _solve(_root((179., -179., 180.)))
    parameters = pose_parameters_from_camera_pose(result.left_pose_ned)
    assert abs(abs(parameters.yaw_deg) - 180.) < 1e-7
    assert parameters.roll_deg == pytest.approx(7.)
    assert parameters.pitch_deg == pytest.approx(-4.)
    assert result.right_pose_ned.center_ned_m == pytest.approx((14., -4., 7.3))
    assert dict(result.quality_metrics)["inlier_count"] == 3


def test_robust_mean_rejects_paired_rotation_and_baseline_outlier():
    root = _root((24., 24., 24., 24., 104.), outlier=True)
    robust = _solve(root, "robust_so3_mean")
    ordinary = _solve(root, "so3_mean")
    assert pose_parameters_from_camera_pose(robust.left_pose_ned).yaw_deg == pytest.approx(24.)
    assert robust.right_pose_ned.center_ned_m == pytest.approx((14., -4., 7.3))
    assert dict(robust.quality_metrics)["inlier_count"] == 4
    assert "sample:4" not in robust.source_observation_ids
    assert np.linalg.norm(np.asarray(ordinary.right_pose_ned.center_ned_m) - (14., -4., 7.3)) > 1
    assert dict(robust.quality_metrics)["left_rotation_all_sample_rms_deg"] > 30
    assert root["samples"][-1]["right"]["center_ned_m"] == pytest.approx((44., 1., -1.7))


@pytest.mark.parametrize("field,value,match", [
    ("orientation_frame", "ned_from_body_frd", "orientation_frame"),
    ("position_frame", "enu", "position_frame"),
    ("position_axis_order", ["east", "north", "down"], "position_axis_order"),
    ("camera_axis_order", ["forward", "right", "down"], "camera_axis_order"),
    ("origin_id", "", "origin_id"),
    ("stationary", False, "stationary=True"),
    ("timestamp_basis", "device_unspecified", "timestamp_basis"),
])
def test_schema_rejects_ambiguous_frame_and_window_contract(field, value, match):
    root = _root()
    root[field] = value
    with pytest.raises(ValueError, match=match):
        _solve(root)


def test_missing_history_duplicate_time_and_foreign_origin_fail_closed():
    with pytest.raises(ValueError, match="at least 3"):
        _solve(_root((24.,)))
    root = _root()
    root["samples"][1]["timestamp_ns"] = root["samples"][0]["timestamp_ns"]
    with pytest.raises(ValueError, match="strictly increasing"):
        _solve(root)
    root = _root()
    root["samples"][1]["origin_id"] = "different-origin"
    with pytest.raises(ValueError, match="declared local NED origin"):
        _solve(root)
    root = _root((0., 90., 180.))
    with pytest.raises(ValueError, match="insufficient joint inliers"):
        _solve(root, "robust_so3_mean")


@pytest.mark.parametrize("offset", [-90., 90.])
def test_baseline_vector_yaw_preserves_optical_roll_pitch_and_explicit_branch(offset):
    root = _root()
    root.update(yaw90_contract=SENSOR_YAW90_CONTRACT, yaw90_offset_deg=offset)
    result = _solve(root, "baseline_vector_mean", PIXHAWK_RP_GPS_BASELINE_YAW)
    expected_yaw = math.degrees(math.atan2(-1., 2.)) + offset
    for side, roll, pitch in (("left", 7., -4.), ("right", -11., 13.)):
        parameters = pose_parameters_from_camera_pose(getattr(result, f"{side}_pose_ned"))
        assert (parameters.yaw_deg - expected_yaw + 180.) % 360. - 180. == pytest.approx(0.)
        assert parameters.roll_deg == pytest.approx(roll)
        assert parameters.pitch_deg == pytest.approx(pitch)
    assert measurement_method_id_for_candidate(result.method) == PIXHAWK_RP_GPS_BASELINE_YAW


def test_baseline_yaw_rejects_unmodelled_antenna_baseline_and_missing_branch():
    root = _root()
    with pytest.raises(ValueError, match="yaw90_contract"):
        _solve(root, "baseline_vector_mean", PIXHAWK_RP_GPS_BASELINE_YAW)
    root.update(yaw90_contract=SENSOR_YAW90_CONTRACT, yaw90_offset_deg=-90.)
    root["samples"][1]["baseline_ned_m"] = [3., 4., 0.]
    with pytest.raises(ValueError, match="disagrees with right-minus-left"):
        _solve(root, "baseline_vector_mean", PIXHAWK_RP_GPS_BASELINE_YAW)


def test_schema_and_sample_provenance_are_hashed_without_input_mutation():
    root = _root()
    before = deepcopy(root)
    first, second = _solve(root), _solve(root)
    assert root == before
    assert first.observation_set_id == second.observation_set_id
    assert first.solver_config_id == second.solver_config_id
    assert first.solver_run_id != second.solver_run_id
    root["origin_id"] = "different-but-consistent-origin"
    assert _solve(root).observation_set_id != first.observation_set_id


def test_admitted_profile_and_prior_hashes_are_explicit_and_validated():
    root = _root()
    root["operating_intrinsics_profile_sha256"] = "a" * 64
    result = _solve(root)
    assert dict(result.input_hashes)["operating_intrinsics_profile_sha256"] == "a" * 64
    assert len(dict(result.input_hashes)["sensor_origin_id_sha256"]) == 64
    root["prior_pose_sha256"] = "b" * 64
    with pytest.raises(ValueError, match="does not match the admitted"):
        _solve(root)
    root["prior_pose_sha256"] = "not-a-hash"
    with pytest.raises(ValueError, match="SHA-256"):
        _solve(root)
