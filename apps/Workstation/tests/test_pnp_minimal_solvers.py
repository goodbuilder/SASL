"""Minimal PnP pipelines retain native roots and disclose consensus refits."""
import pytest

from Workstation.workstation_core.pose_solvers import (
    DEFAULT_PNP_METHODS, SUPPORTED_PNP_METHODS, PnpCorrespondences,
    PnpEnsembleConfig, solve_pnp_ensemble,
)


CENTER = (7., -3., 2.)
POINTS = ((27., -6., 1.), (31., 0., 3.), (37., -1., -1.), (25., -5., 4.),
          (33., 1., 5.), (29., -7., -2.), (40., -4., 6.), (35., -2., 0.),
          (43., 2., -3.), (45., -8., 7.), (47., 3., 1.), (49., -9., -4.))


def correspondence(count=12, outlier=False):
    # Independent NED -> RDF=(East+3, Down-2, North-7) pinhole oracle.
    image = [(float(e+3)/(n-7), float(d-2)/(n-7)) for n,e,d in POINTS[:count]]
    if outlier:
        image[-1] = (1.3, -1.1)
    return PnpCorrespondences.from_normalized_ideal(
        object_points_ned_m=POINTS[:count], image_points_normalized=image)


def assert_pose(candidate):
    assert candidate.pose_ned.center_ned_m == pytest.approx(CENTER, abs=1e-3)
    for row, expected in zip(candidate.pose_ned.rotation_ned_from_camera_rdf,
                             ((0.,0.,1.), (1.,0.,0.), (0.,1.,0.))):
        assert row == pytest.approx(expected, abs=1e-4)
    assert candidate.positive_depth_ratio == 1.


@pytest.mark.parametrize('method', ['AP3P', 'P3P'])
def test_direct_four_point_solver_retains_every_native_root_and_refinement(method, monkeypatch):
    import cv2
    native = cv2.solvePnPGeneric
    root_counts = []
    def generic(*args, **kwargs):
        result = native(*args, **kwargs)
        root_counts.append(len(result[1]))
        return result
    monkeypatch.setattr(cv2, 'solvePnPGeneric', generic)
    result = solve_pnp_ensemble(correspondence(4), config=PnpEnsembleConfig(
        methods=(method,), use_ransac=False, refinements=('LM', 'VVS')))
    assert result.failures == ()
    roots = [candidate for candidate in result.candidates if candidate.refinement == 'NONE']
    assert len(roots) == root_counts[0] >= 1
    assert len(result.candidates) == 3 * len(roots)
    assert len({candidate.candidate_id for candidate in result.candidates}) == len(result.candidates)
    assert all(candidate.hypothesis_solver == method for candidate in result.candidates)
    assert all(candidate.consensus_refit_solver == 'not_performed' for candidate in result.candidates)
    assert_pose(result.best_candidate)


@pytest.mark.parametrize('method', ['AP3P', 'P3P'])
def test_larger_direct_set_is_rejected_with_actionable_reason(method):
    result = solve_pnp_ensemble(correspondence(), config=PnpEnsembleConfig(
        methods=(method,), use_ransac=False, refinements=()))
    assert result.candidates == ()
    assert result.failures[0][0] == method + '/NONE'
    assert 'exactly four' in result.failures[0][1]
    assert 'RANSAC' in result.failures[0][1]


@pytest.mark.parametrize('method', ['AP3P', 'P3P'])
def test_ransac_uses_requested_minimal_hypothesis_and_discloses_epnp_refit(method, monkeypatch):
    import cv2
    native = cv2.solvePnPRansac
    flags = []
    def ransac(*args, **kwargs):
        flags.append(kwargs['flags'])
        return native(*args, **kwargs)
    monkeypatch.setattr(cv2, 'solvePnPRansac', ransac)
    config = PnpEnsembleConfig(methods=(method,), refinements=(), ransac_seed=31,
        ransac_reprojection_threshold_normalized=.001)
    first = solve_pnp_ensemble(correspondence(outlier=True), config=config)
    second = solve_pnp_ensemble(correspondence(outlier=True), config=config)
    assert first.failures == second.failures == ()
    best = first.best_candidate
    assert_pose(best)
    assert best.inlier_indices == tuple(range(11))
    assert flags == [getattr(cv2, 'SOLVEPNP_' + method)] * 2
    assert best.hypothesis_solver == method
    assert best.consensus_refit_solver == 'EPNP'
    assert best.pose_ned == second.best_candidate.pose_ned


def test_standalone_robust_lsq_requires_explicit_seed_and_legacy_defaults_stay_fixed():
    assert 'AP3P' in SUPPORTED_PNP_METHODS and 'P3P' in SUPPORTED_PNP_METHODS
    assert PnpEnsembleConfig().methods == DEFAULT_PNP_METHODS
    assert 'AP3P' not in DEFAULT_PNP_METHODS
    with pytest.raises(ValueError, match='explicitly configured base PnP seed'):
        PnpEnsembleConfig(methods=('ROBUST_LSQ',))
    result = solve_pnp_ensemble(correspondence(), config=PnpEnsembleConfig(
        methods=('SQPNP', 'ROBUST_LSQ'), use_ransac=False, refinements=()))
    robust = next(candidate for candidate in result.candidates if candidate.solver == 'ROBUST_LSQ')
    assert_pose(robust)
    assert robust.hypothesis_solver == 'ensemble_seed'
    assert robust.consensus_refit_solver == 'HUBER_LSQ'


def test_invalid_minimal_root_does_not_discard_later_roots(monkeypatch):
    import Workstation.workstation_core.pose_solvers as solvers
    native = solvers._pnp_candidate_from_rt
    seen = []
    def candidate(**kwargs):
        seen.append(kwargs['solution_suffix'])
        if len(seen) == 1:
            raise ValueError('injected invalid native root')
        return native(**kwargs)
    monkeypatch.setattr(solvers, '_pnp_candidate_from_rt', candidate)
    result = solve_pnp_ensemble(correspondence(4), config=PnpEnsembleConfig(
        methods=('AP3P',), use_ransac=False, refinements=()))
    assert len(seen) >= 2
    assert len(result.candidates) == len(seen) - 1
    assert result.failures == (('AP3P/NONE#solution-0', 'injected invalid native root'),)
