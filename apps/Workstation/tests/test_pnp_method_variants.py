"""NED/RDF numerical oracles for explicit Terrain and Drone solver variants."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from Workstation.optical_pose.drone import solve_drone_multiview_candidate
from Workstation.optical_pose.terrain_solver import solve_terrain_candidate
from Workstation.workstation_core.operating_intrinsics import OperatingCameraIntrinsics, OperatingIntrinsicsProfile
from Workstation.workstation_core.optical_pose import CameraPoseNed
from Workstation.workstation_core.pose_solvers import PnpEnsembleConfig
from Workstation.workstation_core.terrain import TerrainMetadata


POINTS = ((21., -1., 2.), (25., 5., 4.), (31., 4., 0.), (19., 0., 5.),
          (27., 6., 6.), (23., -2., -1.), (34., 1., 7.), (29., 3., 1.))
CENTERS = ((1., 2., 3.), (1., 4., 3.))


def inputs():
    # Independent geometry: camera right=East, down=Down, forward=North.
    # Each ray is a scaled RDF vector; division by z must preserve its image.
    profile = OperatingIntrinsicsProfile(*(OperatingCameraIntrinsics(
        side=side, width_px=640, height_px=480,
        camera_matrix=((810., 0., 319.), (0., 790., 237.), (0., 0., 1.)),
        distortion_coefficients=(0.,) * 5, source_zoom_index=1,
    ) for side in ('left', 'right')))
    priors = tuple(CameraPoseNed.from_virtual_frd_rpy_deg(
        center_ned_m=(center[0] + .1, center[1] - .1, center[2] + .05),
        roll_deg=.2, pitch_deg=-.3, yaw_deg=.4,
    ) for center in CENTERS)
    rows = {}
    for side, (cn, ce, cd) in zip(('left', 'right'), CENTERS):
        rows[side] = [dict(
            observed_ray_camera_rdf=(2. * (e-ce), 2. * (d-cd), 2. * (n-cn)),
            target_point_ned_m=(n, e, d), timestamp_alignment_verified=True,
        ) for n, e, d in POINTS]
    return profile, priors, {'observations': rows}


@pytest.mark.parametrize('solver', ['RAY_LSQ', 'SQPNP', 'EPNP', 'ITERATIVE', 'ROBUST_LSQ'])
def test_drone_variants_recover_same_asymmetric_ned_pose(solver):
    profile, priors, root = inputs()
    kwargs = {} if solver == 'RAY_LSQ' else dict(
        pnp_config=PnpEnsembleConfig(use_ransac=False, refinements=()), refinement='NONE')
    candidate = solve_drone_multiview_candidate(
        profile=profile, priors=priors, root=root, source_file_sha256='', live_geometry=None,
        solver=solver, **kwargs)
    for pose, expected in zip((candidate.left_pose_ned, candidate.right_pose_ned), CENTERS):
        assert pose.center_ned_m == pytest.approx(expected, abs=2e-4)
        for row, expected_row in zip(
            pose.rotation_ned_from_camera_rdf, ((0.,0.,1.), (1.,0.,0.), (0.,1.,0.))
        ):
            assert row == pytest.approx(expected_row, abs=2e-5)
    quality = dict(candidate.quality_metrics)
    assert quality['left_angular_rms_chord'] < 1e-6
    assert quality['right_angular_rms_chord'] < 1e-6
    if solver != 'RAY_LSQ':
        assert quality['left_positive_depth_ratio'] == 1.
        assert quality['right_reprojection_rmse_normalized'] < 1e-6
        assert not any(key.endswith('reprojection_rmse_px') for key in quality)


def test_drone_pnp_pixel_inputs_are_undistorted_once():
    profile, priors, root = inputs()
    # Independent Brown radial+tangential forward projection. Non-zero D
    # catches both omitted undistortion and accidental repeated correction.
    distortion = (.12, -.03, .002, -.001, .005)
    profile = replace(profile, left=replace(profile.left, distortion_coefficients=distortion),
                      right=replace(profile.right, distortion_coefficients=distortion))
    def distorted_pixel(n, e, d, cn, ce, cd):
        x, y = (e-ce)/(n-cn), (d-cd)/(n-cn)
        k1, k2, p1, p2, k3 = distortion
        r2 = x*x + y*y
        radial = 1. + k1*r2 + k2*r2*r2 + k3*r2*r2*r2
        xd = x*radial + 2.*p1*x*y + p2*(r2 + 2.*x*x)
        yd = y*radial + p1*(r2 + 2.*y*y) + 2.*p2*x*y
        return 319. + 810.*xd, 237. + 790.*yd
    for side, (cn, ce, cd) in zip(('left', 'right'), CENTERS):
        root['observations'][side] = [dict(
            pixel_uv=distorted_pixel(n, e, d, cn, ce, cd),
            target_point_ned_m=(n,e,d), timestamp_alignment_verified=True,
        ) for n,e,d in POINTS]
    candidate = solve_drone_multiview_candidate(
        profile=profile, priors=priors, root=root, source_file_sha256='', live_geometry=None,
        solver='SQPNP', pnp_config=PnpEnsembleConfig(use_ransac=False, refinements=()))
    assert candidate.left_pose_ned.center_ned_m == pytest.approx(CENTERS[0], abs=1e-5)
    assert candidate.right_pose_ned.center_ned_m == pytest.approx(CENTERS[1], abs=1e-5)


def test_drone_ippe_rejects_nonplanar_input_and_backward_rays():
    profile, priors, root = inputs()
    kwargs = dict(profile=profile, priors=priors, root=root, source_file_sha256='', live_geometry=None)
    with pytest.raises(ValueError, match='IPPE requires coplanar'):
        solve_drone_multiview_candidate(**kwargs, solver='IPPE')
    root['observations']['left'][0]['observed_ray_camera_rdf'] = (1., 2., -3.)
    with pytest.raises(ValueError, match='forward optical RDF rays'):
        solve_drone_multiview_candidate(**kwargs, solver='SQPNP')


def terrain_inputs():
    profile, priors, _root = inputs()
    artifact = SimpleNamespace(frame_id='left-frame', sha256='a'*64, width=640, height=480)
    annotation = dict(frame_id=artifact.frame_id, image_sha256=artifact.sha256,
                      source_width_px=640, source_height_px=480,
                      ridge_polyline=tuple((319.+810.*(e-2.)/(n-1.), 237.+790.*(d-3.)/(n-1.)) for n,e,d in POINTS))
    terrain = TerrainMetadata(path='terrain/fixture.tif', sha256='b'*64, width=100, height=100,
        band_count=1, dtype='float32', crs_wkt='LOCAL_CS[fixture]',
        affine_gdal=(0.,1.,0.,0.,0.,-1.), bounds=(0.,0.,100.,100.), nodata=None,
        horizontal_datum='WGS84', vertical_datum='ellipsoid',
        transformer_definition='offline fixture', transformer_accuracy_m=.1)
    return dict(profile=profile, priors=priors, annotations={'left': annotation}, artifacts={'left': artifact},
        correspondence_root={'left': {'object_points_ned_m': POINTS}}, correspondence_file_sha256='', terrain_metadata=terrain)


@pytest.mark.parametrize('refinement', ['NONE', 'LM', 'VVS'])
def test_terrain_explicit_refinement_and_camera_contract(refinement):
    result = solve_terrain_candidate(**terrain_inputs(),
        pnp_config=PnpEnsembleConfig(methods=('SQPNP',), use_ransac=False), refinement=refinement)
    assert result.left_pose_ned.center_ned_m == pytest.approx(CENTERS[0], abs=1e-5)
    assert dict(result.quality_metrics)['left_positive_depth_ratio'] == 1.
    assert dict(result.observability_by_side)['right'] == tuple((name, False) for name, _ in result.observability)


def test_terrain_explicit_variant_cannot_silently_fall_back_to_other_refinement():
    with pytest.raises(ValueError, match='no admissible PnP solution'):
        solve_terrain_candidate(**terrain_inputs(),
            pnp_config=PnpEnsembleConfig(methods=('SQPNP',), refinements=(), use_ransac=False), refinement='LM')


def test_minimal_ransac_pipeline_stages_survive_as_candidate_evidence():
    profile, priors, root = inputs()
    drone = solve_drone_multiview_candidate(
        profile=profile, priors=priors, root=root, source_file_sha256='', live_geometry=None,
        solver='AP3P', pnp_config=PnpEnsembleConfig(methods=('AP3P',), refinements=()), refinement='NONE')
    terrain = solve_terrain_candidate(**terrain_inputs(),
        pnp_config=PnpEnsembleConfig(methods=('AP3P',), refinements=()), refinement='NONE')
    for candidate in (drone, terrain):
        assert any('hypothesis=AP3P; consensus_refit=EPNP; refinement=NONE' in warning for warning in candidate.warnings)
    assert any('residual_unit=normalized' in warning for warning in drone.warnings)
    assert any('residual_unit=px' in warning for warning in terrain.warnings)
