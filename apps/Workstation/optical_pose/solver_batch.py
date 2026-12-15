"""Frozen optical solver batches; no Qt, live sources or file access in computation.

Input/output poses use local NED metres and R_NED_from_optical_RDF. The
admission boundary supplies detached evidence and immutable prior poses.
"""
from __future__ import annotations

import copy
import threading
import time
import uuid
from dataclasses import dataclass, field, replace
from typing import Callable, Mapping, Any
from types import MappingProxyType

from Workstation.workstation_core.immutable_json import freeze_json, thaw_json
from Workstation.workstation_core.optical_pose import OpticalPoseCandidate, CameraPoseNed
from .geometry_values import _payload_sha256
from .candidates import candidate_mapping_with_prior


from functools import lru_cache

@lru_cache(maxsize=10)
def _implementation_sources(method_id):
    from pathlib import Path
    import hashlib
    source_files = (Path(__file__), Path(__file__).with_name('batch_admission.py'),
            Path(__file__).parents[1] / 'workstation_core' / 'pose_solvers.py')
    sources = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in source_files}
    leaves = {'horizon_hybrid': 'horizon.py', 'mountain_gnss': 'mountain.py',
          'cloud_gnss': 'mountain.py', 'terrain_pnp': 'terrain_solver.py',
          'drone_rtk_multiview': 'drone.py', 'drone_rtk_rotation_hybrid': 'drone.py',
          'checkerboard_stereo': 'checkerboard_solvers.py', 'combined_hybrid': 'combined_solvers.py',
          'pixhawk_rtk_live': 'sensor_solvers.py', 'pixhawk_rp_gps_baseline_yaw': 'sensor_solvers.py'}
    leaf = Path(__file__).with_name(leaves[method_id])
    sources[leaf.name] = hashlib.sha256(leaf.read_bytes()).hexdigest()
    return tuple(sorted(sources.items()))


@dataclass(frozen=True)
class SolverSpec:
    method_id: str
    solver_id: str
    settings: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        object.__setattr__(self, 'settings', freeze_json(self.settings))

    @property
    def config_id(self):
        return _payload_sha256({'method_id': self.method_id, 'solver_id': self.solver_id,
                                'settings': thaw_json(self.settings)})

    def to_record(self):
        import cv2
        import scipy
        sources = dict(_implementation_sources(self.method_id))
        return {'solver_config_id': self.config_id, 'method_id': self.method_id,
                'implementation_source_sha256': sources,
                'solver_id': self.solver_id, 'settings': thaw_json(self.settings),
                'implementation': 'workstation-optical-solvers-v1',
                'opencv_version': cv2.__version__, 'scipy_version': scipy.__version__}


def optical_solver_catalog():
    """Only implemented variants are admitted; settings are part of identity."""
    specs = [SolverSpec('horizon_hybrid', 'tls'), SolverSpec('horizon_hybrid', 'ransac_tls'),
             SolverSpec('horizon_hybrid', 'spherical_nls', {'horizon_model':'spherical_geometric'}),
             SolverSpec('mountain_gnss', 'gnss_robust_lsq'), SolverSpec('mountain_gnss', 'mountain_multistart'),
             SolverSpec('cloud_gnss', 'gnss_robust_lsq'), SolverSpec('cloud_gnss', 'wahba_svd'),
             SolverSpec('cloud_gnss', 'wahba_ransac'),
             SolverSpec('drone_rtk_rotation_hybrid', 'yaw_closed_form'),
             SolverSpec('drone_rtk_rotation_hybrid', 'rotation_ray_lsq'),
             SolverSpec('drone_rtk_rotation_hybrid', 'wahba_svd'),
             SolverSpec('drone_rtk_rotation_hybrid', 'wahba_ransac'),
             SolverSpec('drone_rtk_rotation_hybrid', 'robust_ray_lsq'),
             SolverSpec('drone_rtk_multiview', 'RAY_LSQ')]
    for method in ('terrain_pnp', 'drone_rtk_multiview'):
        for solver in ('ITERATIVE', 'EPNP', 'SQPNP', 'IPPE', 'AP3P', 'P3P'):
            for refinement in ('NONE', 'LM', 'VVS'):
                specs.append(SolverSpec(method, solver, {'refinement': refinement, 'ransac': True,
                                                        'seed': 20260813}))
    for method in ('terrain_pnp', 'drone_rtk_multiview'):
        specs.append(SolverSpec(method, 'ROBUST_LSQ', {'refinement': 'NONE', 'ransac': True, 'seed': 20260813}))
    specs.extend(SolverSpec('checkerboard_stereo', solver) for solver in
                 ('stereo_fixed_intrinsics','pnp_iterative','pnp_sqpnp','pnp_ippe'))
    specs.extend(SolverSpec('pixhawk_rtk_live', solver) for solver in
                 ('raw_latest','so3_mean','robust_so3_mean'))
    specs.extend(SolverSpec('pixhawk_rp_gps_baseline_yaw', solver) for solver in
                 ('raw_latest','baseline_vector_mean','robust_baseline_vector_mean'))
    specs.extend(SolverSpec('combined_hybrid', solver) for solver in
                 ('explicit_dof_selection','so3_equal_weight'))
    return tuple(specs)


def _failure_status(exc):
    """Classify only explicit domain diagnostics; unknown errors stay FAILED."""
    text = str(exc).lower()
    if isinstance(exc, (ValueError, RuntimeError)):
        if any(value in text for value in ('requires coplanar', 'requires planar', 'requires flat_local',
                                           'requires spherical_geometric', 'requires stationary=true', 'requires exactly')):
            return 'CONDITION_MISMATCH'
        if any(value in text for value in ('geometrically degenerate', 'rank deficient',
                                           'rank-deficient', 'ambiguous rotation', 'ambiguous mean', 'directions are degenerate')):
            return 'DEGENERATE'
        if any(value in text for value in ('requires at least', 'at least four observations',
                                           'observations required', 'requires an explicit camera_height',
                                           'requires a left observation array', 'requires a right observation array')):
            return 'INPUT_MISSING'
    return 'FAILED'


def _freeze_arguments(value):
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze_arguments(item) for key, item in value.items()})
    if isinstance(value, (tuple, list)):
        return tuple(_freeze_arguments(item) for item in value)
    return copy.deepcopy(value)


def _copy_arguments(value):
    if isinstance(value, Mapping):
        return {key: _copy_arguments(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return tuple(_copy_arguments(item) for item in value)
    return copy.deepcopy(value)


@dataclass(frozen=True)
class FrozenSolverComputation:
    """Private immutable arguments; every native call gets a fresh value tree."""
    operation: Callable = field(repr=False)
    args: tuple = field(default_factory=tuple, repr=False)
    kwargs: Mapping = field(default_factory=dict, repr=False)

    def __post_init__(self):
        object.__setattr__(self, 'args', _freeze_arguments(self.args))
        object.__setattr__(self, 'kwargs', _freeze_arguments(self.kwargs))

    def __call__(self):
        return self.operation(*_copy_arguments(self.args), **_copy_arguments(self.kwargs))



@dataclass(frozen=True)
class PreparedSolverCall:
    spec: SolverSpec
    observation_set_id: str
    run_id: str
    priors: tuple[CameraPoseNed, CameraPoseNed] | None
    compute: Callable[[], Any] | None = field(repr=False, compare=False)
    admission_reason: str = ''


@dataclass(frozen=True)
class SolverRunResult:
    record: Mapping[str, Any]
    candidate: OpticalPoseCandidate | None = None
    prior_poses: tuple[CameraPoseNed, CameraPoseNed] | None = None
    rotation_context: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        object.__setattr__(self, 'record', freeze_json(self.record))
        object.__setattr__(self, 'rotation_context', freeze_json(self.rotation_context))

    def to_record(self):
        return thaw_json(self.record)


@dataclass(frozen=True)
class PreparedSolverBatch:
    batch_id: str
    calls: tuple[PreparedSolverCall, ...]
    observations: tuple[Mapping[str, Any], ...]
    created_utc_ns: int = field(default_factory=time.time_ns)

    def __post_init__(self):
        object.__setattr__(self, 'calls', tuple(self.calls))
        object.__setattr__(self, 'observations', tuple(freeze_json(row) for row in self.observations))
        keys = [call.run_id for call in self.calls]
        if len(keys) != len(set(keys)):
            raise ValueError('duplicate solver run in batch')

    def pending_records(self):
        return tuple({'batch_id': self.batch_id, 'method_id': call.spec.method_id,
                      'solver_id': call.spec.solver_id, 'solver_config_id': call.spec.config_id,
                      'solver_run_id': call.run_id, 'observation_set_id': call.observation_set_id,
                      'status': 'WAITING', 'reason': ''} for call in self.calls)

    def run(self, cancel_event: threading.Event, on_result: Callable[[SolverRunResult], None]):
        results = []
        for call in self.calls:
            start = time.monotonic_ns()
            record = {'schema': 'workstation-solver-run-v1', 'batch_id': self.batch_id,
                      'method_id': call.spec.method_id, 'solver_id': call.spec.solver_id,
                      'solver_config_id': call.spec.config_id, 'solver_run_id': call.run_id,
                      'observation_set_id': call.observation_set_id, 'pose_solution_id': '',
                      'dispatched_monotonic_ns': start, 'started_monotonic_ns': None,
                      'status': '', 'reason': ''}
            candidate = None
            rotation_context = {}
            if cancel_event.is_set():
                record.update(status='CANCELLED', reason='cancel requested before solver start')
            elif call.compute is None:
                record.update(status='INPUT_MISSING', reason=call.admission_reason)
            else:
                try:
                    record['started_monotonic_ns'] = time.monotonic_ns()
                    computed = call.compute()
                    if isinstance(computed, tuple):
                        candidate, rotation_context = computed
                    else:
                        candidate = computed
                    if not isinstance(candidate, OpticalPoseCandidate):
                        raise TypeError('solver did not return an optical pose candidate')
                    candidate = replace(candidate, solver_id=call.spec.solver_id,
                                        solver_config_id=call.spec.config_id, solver_run_id=call.run_id,
                                        observation_set_id=call.observation_set_id, batch_id=self.batch_id)
                    record.update(status='SUCCEEDED', pose_solution_id=candidate.candidate_id)
                except Exception as exc:
                    candidate = None
                    record.update(status=_failure_status(exc), error_type=type(exc).__name__, reason=f'{type(exc).__name__}: {exc}')
            end = time.monotonic_ns()
            record.update(completed_monotonic_ns=end, execution_ms=(end-record['started_monotonic_ns'])/1e6
                          if record['started_monotonic_ns'] is not None else None)
            result = SolverRunResult(record, candidate, call.priors, rotation_context)
            results.append(result)
            on_result(result)
        return tuple(results)


class SolverEvidenceLedger:
    """Owner-thread admitted/terminal evidence; callers receive detached records."""
    def __init__(self):
        self._rows = {name: {} for name in ('observation_sets', 'solver_configs', 'solver_batches',
                                            'solver_runs', 'pose_solutions')}
        self._expected = {}
        self._rt_revision = 0

    def admit(self, batch: PreparedSolverBatch):
        if batch.batch_id in self._rows['solver_batches']:
            raise ValueError('batch already admitted')
        for row in batch.observations:
            row = thaw_json(row)
            self._rows['observation_sets'][row['observation_set_id']] = row
        for call in batch.calls:
            self._rows['solver_configs'][call.spec.config_id] = call.spec.to_record()
            self._expected[call.run_id] = (batch.batch_id, call.spec.method_id, call.spec.solver_id,
                                           call.spec.config_id, call.observation_set_id)
        self._rows['solver_batches'][batch.batch_id] = {
            'batch_id': batch.batch_id, 'created_utc_ns': batch.created_utc_ns,
            'solver_run_ids': [call.run_id for call in batch.calls], 'status': 'RUNNING',
            'completed_count': 0, 'requested_count': len(batch.calls)}
        self._rt_revision += 1

    def validate_result(self, result: SolverRunResult):
        row = result.to_record()
        run_id = row['solver_run_id']
        expected = self._expected.get(run_id)
        actual = tuple(row[key] for key in ('batch_id', 'method_id', 'solver_id',
                                            'solver_config_id', 'observation_set_id'))
        if expected != actual:
            raise ValueError('result does not match admitted solver identity')
        if run_id in self._rows['solver_runs']:
            raise ValueError('solver result already committed')
        if (row['status'] == 'SUCCEEDED') != (result.candidate is not None):
            raise ValueError('solver status/candidate mismatch')
        if result.candidate is not None:
            candidate = result.candidate
            if (candidate.solver_run_id != run_id or candidate.solver_config_id != row['solver_config_id']
                    or candidate.solver_id != row['solver_id'] or candidate.batch_id != row['batch_id']
                    or candidate.observation_set_id != row['observation_set_id']
                    or candidate.candidate_id != row['pose_solution_id']):
                raise ValueError('candidate does not match admitted solver identity')

    def commit(self, result: SolverRunResult):
        self.validate_result(result)
        row = result.to_record()
        if result.candidate is not None:
            if result.prior_poses is None:
                raise ValueError('successful solver requires its admitted priors')
            pose = candidate_mapping_with_prior(result.candidate, result.prior_poses)
            pose['pose_solution_id'] = result.candidate.candidate_id
            if result.rotation_context:
                pose['rotation_context'] = thaw_json(result.rotation_context)
            self._rows['pose_solutions'][result.candidate.candidate_id] = pose
        self._rows['solver_runs'][row['solver_run_id']] = row
        batch = self._rows['solver_batches'][row['batch_id']]
        terminals = [self._rows['solver_runs'][run] for run in batch['solver_run_ids']
                     if run in self._rows['solver_runs']]
        batch['completed_count'] = len(terminals)
        batch['status_counts'] = {status: sum(r['status'] == status for r in terminals)
                                  for status in sorted({r['status'] for r in terminals})}
        if len(terminals) == batch['requested_count']:
            batch['status'] = 'COMPLETED'
        self._rt_revision += 1

    def abort_uncommitted(self, batch_id, reason, *, status="START_FAILED"):
        if status not in {"START_FAILED", "ABORTED"}:
            raise ValueError("unsupported batch abort status")
        if batch_id not in self._rows['solver_batches']:
            raise ValueError('unknown solver batch')
        for run_id in self._rows['solver_batches'][batch_id]['solver_run_ids']:
            if run_id in self._rows['solver_runs']:
                continue
            identity = self._expected[run_id]
            row = dict(zip(('batch_id','method_id','solver_id','solver_config_id','observation_set_id'), identity))
            row.update(schema='workstation-solver-run-v1', solver_run_id=run_id,
                       status=status, reason=str(reason), pose_solution_id='',
                       started_monotonic_ns=None, completed_monotonic_ns=time.monotonic_ns(), execution_ms=None)
            self.commit(SolverRunResult(row))

    def snapshot(self):
        return {name: copy.deepcopy(list(rows.values())) for name, rows in self._rows.items()}

    @property
    def rt_revision(self):
        return self._rt_revision

    def rt_snapshot(self):
        """Small detached read model; never copy observation images/point sets."""
        configs = [{key: copy.deepcopy(row.get(key)) for key in (
            'method_id', 'solver_id', 'solver_config_id', 'settings')}
            for row in self._rows['solver_configs'].values()]
        pending = []
        for run_id, identity in self._expected.items():
            if run_id in self._rows['solver_runs']:
                continue
            row = dict(zip(('batch_id', 'method_id', 'solver_id', 'solver_config_id',
                            'observation_set_id'), identity))
            row.update(solver_run_id=run_id, status='PENDING',
                       reason='대기 또는 계산 중', pose_solution_id='')
            pending.append(row)
        return {'solver_configs': configs,
                'solver_batches': copy.deepcopy(list(self._rows['solver_batches'].values())),
                'solver_runs': copy.deepcopy(list(self._rows['solver_runs'].values())),
                'pending_runs': pending}
