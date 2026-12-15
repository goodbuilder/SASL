"""Independent optical RDF transform vs virtual-FRD attitude summary fixtures."""
from math import cos, sin, radians

import numpy as np
import pytest

from Workstation.workstation_core.attitude_geometry import relative_attitude
from Workstation.workstation_core.optical_pose import (
    CameraPoseNed, pose_parameters_from_camera_pose,
    stereo_relative_virtual_frd_rpy_deg,
)

# Explicit axis permutation, independent of production constant.
C = np.array(((0., 0., 1.), (1., 0., 0.), (0., 1., 0.)))


def _zyx(roll, pitch, yaw):
    r, p, y = map(radians, (roll, pitch, yaw))
    rx = np.array(((1., 0., 0.), (0., cos(r), -sin(r)), (0., sin(r), cos(r))))
    ry = np.array(((cos(p), 0., sin(p)), (0., 1., 0.), (-sin(p), 0., cos(p))))
    rz = np.array(((cos(y), -sin(y), 0.), (sin(y), cos(y), 0.), (0., 0., 1.)))
    return rz @ ry @ rx


def _quaternion(roll, pitch, yaw):
    r, p, y = (radians(v) / 2. for v in (roll, pitch, yaw))
    return (cos(r)*cos(p)*cos(y)+sin(r)*sin(p)*sin(y),
            sin(r)*cos(p)*cos(y)-cos(r)*sin(p)*sin(y),
            cos(r)*sin(p)*cos(y)+sin(r)*cos(p)*sin(y),
            cos(r)*cos(p)*sin(y)-sin(r)*sin(p)*cos(y))


def test_right_yaw_plus90_summary_inverts_left_to_right_optical_transform():
    # Left points North, right points East. A North-going left optical ray
    # appears at negative optical Right in the right camera.
    optical = ((0., 0., -1.), (0., 1., 0.), (1., 0., 0.))
    assert np.asarray(optical) @ np.array((0., 0., 1.)) == pytest.approx((-1., 0., 0.))
    assert stereo_relative_virtual_frd_rpy_deg(optical) == pytest.approx((0., 0., 90.))
    assert stereo_relative_virtual_frd_rpy_deg(np.asarray(optical).T) == pytest.approx((0., 0., -90.))


def test_asymmetric_noncommuting_attitudes_match_live_relative_quaternion_summary():
    left_rpy, right_rpy = (21., -17., 63.), (-9., 24., -38.)
    left, right = _zyx(*left_rpy), _zyx(*right_rpy)
    # World orientation matrices disappear from the relative result. The
    # two optical frames still need the explicit permutation and inverse.
    optical_right_from_left = C.T @ right.T @ left @ C
    summary = stereo_relative_virtual_frd_rpy_deg(optical_right_from_left)
    live = relative_attitude(_quaternion(*left_rpy), _quaternion(*right_rpy))
    assert summary == pytest.approx((live.roll_deg, live.pitch_deg, live.yaw_deg), abs=1e-10)
    assert _zyx(*summary) == pytest.approx(left.T @ right, abs=1e-12)
    assert summary != pytest.approx(tuple(b-a for a,b in zip(left_rpy,right_rpy)), abs=.01)


@pytest.mark.parametrize('pitch', [-90., 90.])
def test_gimbal_summary_rejected_without_invalidating_full_rotation(pitch):
    optical = C.T @ _zyx(12., pitch, 47.).T @ C
    assert np.linalg.det(optical) == pytest.approx(1.)
    assert optical.T @ optical == pytest.approx(np.eye(3), abs=1e-12)
    with pytest.raises(ValueError, match='relative virtual FRD roll/yaw are singular'):
        stereo_relative_virtual_frd_rpy_deg(optical)


@pytest.mark.parametrize('rotation', [np.diag((1., 1., -1.)), np.eye(3)*2,
                                     ((float('nan'),0,0),(0,1,0),(0,0,1)),
                                     ((1,0,0),(0,float('inf'),0),(0,0,1))])
def test_invalid_rotation_cannot_be_presented_as_rpy(rotation):
    with pytest.raises(ValueError):
        stereo_relative_virtual_frd_rpy_deg(rotation)


def test_near_gimbal_and_original_ned_extractor_keep_existing_semantics():
    values = (7., 89.99, -179.)
    optical = C.T @ _zyx(*values).T @ C
    assert stereo_relative_virtual_frd_rpy_deg(optical) == pytest.approx(values, abs=1e-7)
    pose = CameraPoseNed.from_virtual_frd_rpy_deg(center_ned_m=(13., -8., 4.), roll_deg=7., pitch_deg=-11., yaw_deg=23.)
    parameters = pose_parameters_from_camera_pose(pose)
    assert (parameters.roll_deg, parameters.pitch_deg, parameters.yaw_deg) == pytest.approx((7., -11., 23.))
    assert (parameters.north_m, parameters.east_m, parameters.down_m) == (13., -8., 4.)
    singular = CameraPoseNed.from_virtual_frd_rpy_deg(center_ned_m=(0.,0.,0.), roll_deg=0., pitch_deg=90., yaw_deg=0.)
    with pytest.raises(ValueError, match='^virtual FRD roll/yaw are singular'):
        pose_parameters_from_camera_pose(singular)
