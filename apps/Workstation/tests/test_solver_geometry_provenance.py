"""Regression for solver identity, board readiness and saved pose provenance.

Independent NED fixture: zero virtual-FRD attitude gives optical RDF=(East,
Down,North). A right centre displaced by [0,2,.3] NED metres must therefore
produce OpenCV right<-left t=[-2,-.3,0] RDF metres, never NED aliases.
"""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from Workstation.tests.test_measurement_methods import _method_readiness_controller
from Workstation.tests.test_optical_pose_controller_integration import _intrinsics
from Workstation.workstation_core.calibration import StereoExtrinsics, StereoExtrinsicsProfile
from Workstation.workstation_core.measurement_methods import (
    CHECKERBOARD_STEREO, TERRAIN_PNP, DRONE_RTK_MULTIVIEW, PIXHAWK_RTK_LIVE,
    PIXHAWK_RP_GPS_BASELINE_YAW, COMBINED_HYBRID, MeasurementMethodStatus,
)
from Workstation.workstation_core.optical_pose import CameraPoseNed, OpticalPoseCandidate, PoseDofMask


DOFS = ('roll_deg', 'pitch_deg', 'yaw_deg', 'north_m', 'east_m', 'down_m')
FULL = PoseDofMask.from_names(DOFS)
EMPTY = PoseDofMask.from_names(())


def _candidate(method='checkerboard-stereo-solver'):
    poses = tuple(CameraPoseNed.from_virtual_frd_rpy_deg(
        center_ned_m=center, roll_deg=0., pitch_deg=0., yaw_deg=0.)
        for center in ((11., -8., 4.), (11., -6., 4.3)))
    checker = method == 'checkerboard-stereo-solver'
    return OpticalPoseCandidate(
        candidate_id='pose:fixture', method=method,
        left_pose_ned=poses[0], right_pose_ned=poses[1], optimized_dofs=FULL,
        observability=tuple((name, True) for name in DOFS),
        observability_by_side=(('left', tuple((name, not checker) for name in DOFS)),
                               ('right', tuple((name, True) for name in DOFS))),
        input_hashes=(('operating_intrinsics_profile_sha256', 'a' * 64),),
        created_utc_ns=10, solver_id='test-solver', solver_config_id='config:fixture',
        solver_run_id='run:fixture', observation_set_id='observations:fixture', batch_id='batch:fixture',
    )


def _controller(candidate=None):
    controller = _method_readiness_controller(geometry_allowed=True, profile_hash='a' * 64,
                                             candidate_profile_hash='a' * 64)
    panel = controller.panel
    panel.active_intrinsics = _intrinsics()
    owner = panel._optical_pose_controller()
    owner._operating_intrinsics_profile = lambda: SimpleNamespace(provenance={})
    owner._candidates = {} if candidate is None else {candidate.candidate_id: candidate}
    owner._candidate_priors = {} if candidate is None else {
        candidate.candidate_id: (candidate.left_pose_ned, candidate.right_pose_ned)}
    owner._active_selection = (None if candidate is None else
        SimpleNamespace(candidate_id=candidate.candidate_id, selected_dofs=FULL))
    panel.optical_pose_extrinsics_profile = None
    return controller, owner


def test_checkerboard_right_unobservability_blocks_but_left_reference_is_allowed():
    candidate = _candidate()
    controller, owner = _controller(candidate)
    status = next(row for row in controller._measurement_method_statuses()
                  if row.candidate_id == candidate.candidate_id)
    assert status.ready, status.reasons
    sources = dict(status.component_sources)
    assert all(sources[f'left.{name}'].startswith('reference_prior:') for name in DOFS)
    assert all(sources[f'right.{name}'].startswith('candidate:') for name in DOFS)
    blocked = replace(candidate, observability_by_side=(
        ('left', tuple((name, False) for name in DOFS)),
        ('right', tuple((name, name != 'yaw_deg') for name in DOFS))))
    owner._candidates[blocked.candidate_id] = blocked
    status = next(row for row in controller._measurement_method_statuses()
                  if row.candidate_id == candidate.candidate_id)
    assert not status.ready
    assert any('right Checkerboard relative pose incomplete: yaw_deg' in reason for reason in status.reasons)


def test_loaded_optical_checkerboard_uses_matching_profile_and_retains_solver_identity():
    controller, _owner = _controller()
    panel = controller.panel
    optical_ext = StereoExtrinsics(
        rotation_left_to_right=[[1., 0., 0.], [0., 1., 0.], [0., 0., 1.]],
        translation_left_to_right_m=[-2., -.3, 0.], reprojection_error_px=.1, pair_count=3)
    # The legacy checkerboard rig deliberately disagrees, so choosing it cannot
    # accidentally pass by numerical equality with the loaded optical profile.
    panel.checkerboard_extrinsics_profile = StereoExtrinsicsProfile(
        extrinsics=replace(optical_ext, translation_left_to_right_m=[-90., 0., 0.]),
        profile_id='legacy-checkerboard')
    panel.optical_pose_extrinsics_profile = StereoExtrinsicsProfile(
        extrinsics=optical_ext, profile_id='loaded-solver-checkerboard',
        method='optical_pose/checkerboard-stereo-solver', metadata={
            'operating_intrinsics_profile_sha256': 'a' * 64,
            'solver_id': 'pnp_sqpnp', 'solver_config_id': 'config:loaded',
            'solver_run_id': 'run:loaded', 'observation_set_id': 'input:loaded',
            'candidate_id': 'pose:loaded', 'batch_id': 'batch:loaded'})
    status = next(row for row in controller._measurement_method_statuses()
                  if row.profile_id == 'loaded-solver-checkerboard')
    assert status.ready, status.reasons
    assert (status.method_id, status.solver_id, status.solver_config_id,
            status.solver_run_id, status.pose_solution_id, status.observation_set_id, status.batch_id) == (
        CHECKERBOARD_STEREO, 'pnp_sqpnp', 'config:loaded', 'run:loaded', 'pose:loaded', 'input:loaded', 'batch:loaded')
    result = controller._measurement_intrinsics_result_for_method(status)
    assert result.extrinsics == optical_ext
    assert result.extrinsics != panel.checkerboard_extrinsics_profile.extrinsics


@pytest.mark.parametrize('method_id,candidate_method,translation_source,left_role', [
    (CHECKERBOARD_STEREO, 'checkerboard-stereo-solver', 'checkerboard_relative_pose', 'reference_prior_anchor'),
    (DRONE_RTK_MULTIVIEW, 'drone-rtk-multiview-r-t', 'drone_target_ray_pose_estimate', 'estimated_camera_pose'),
    (TERRAIN_PNP, 'terrain-pnp-ensemble', 'terrain_pnp_pose_estimate', 'estimated_camera_pose'),
    (PIXHAWK_RTK_LIVE, 'sensor/pixhawk-rtk', 'camera_pose_window_baseline', 'camera_pose_window_estimate'),
    (PIXHAWK_RP_GPS_BASELINE_YAW, 'sensor/baseline-yaw90', 'camera_pose_window_baseline', 'camera_pose_window_yaw90_estimate'),
    (COMBINED_HYBRID, 'combined-independent-axis-evidence', 'selected_or_fused_candidate_components', 'selected_or_fused_candidate_components'),
])
def test_candidate_pose_evidence_uses_method_specific_sources_and_optical_rdf(
        method_id, candidate_method, translation_source, left_role):
    candidate = _candidate(candidate_method)
    controller, _owner = _controller(candidate)
    status = next(row for row in controller._measurement_method_statuses()
                  if row.candidate_id == candidate.candidate_id)
    assert status.method_id == method_id
    assert status.ready, status.reasons
    evidence = {}
    result = controller._measurement_intrinsics_result_for_method(status, pose_evidence_out=evidence)
    assert result is not None
    assert evidence['translation_source'] == translation_source
    assert evidence['left_role'] == left_role
    assert evidence['translation_source'] != 'capture_gnss'
    assert evidence['solver_id'] == candidate.solver_id
    assert evidence['solver_config_id'] == candidate.solver_config_id
    assert evidence['pose_solution_id'] == candidate.candidate_id
    assert evidence['left_pose']['center_ned_m'] == [11., -8., 4.]
    assert evidence['right_pose']['center_ned_m'] == [11., -6., 4.3]
    assert evidence['t_right_from_left_rdf_m'] == pytest.approx([-2., -.3, 0.], abs=1e-12)
    assert result.extrinsics.translation_left_to_right_m == pytest.approx([-2., -.3, 0.], abs=1e-12)
