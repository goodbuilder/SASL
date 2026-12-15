"""Owner-thread admission of detached optical solver inputs.

No controller/panel is captured by a prepared compute callable. Input loading,
local NED origin selection and all live reads finish before returning the job.
"""
from __future__ import annotations

import copy
import uuid
from functools import partial
from collections.abc import Mapping
from .solver_batch import PreparedSolverBatch, PreparedSolverCall, SolverSpec, FrozenSolverComputation, optical_solver_catalog
from .geometry_values import _payload_sha256, _pose_mapping
from .horizon import HorizonPoseSolver
from .checkerboard_solvers import solve_checkerboard_candidate
from .sensor_solvers import solve_sensor_pose_candidate
from .combined_solvers import solve_combined_candidate
from .candidates import candidate_mapping_with_prior
from .mountain import solve_mountain_candidate
from .terrain_solver import solve_terrain_candidate
from .drone import solve_drone_multiview_candidate, solve_drone_yaw_candidate
from Workstation.workstation_core.pose_solvers import PnpEnsembleConfig
from Workstation.workstation_core.optical_yaw90_reference import reference_poses


def prepare_solver_batch(owner, payload):
    """Read the owner only during admission; missing inputs remain terminal rows."""
    payload = copy.deepcopy(dict(payload))
    batch_id = f'solver-batch-{uuid.uuid4().hex}'
    specs = optical_solver_catalog()
    requested_method = str(payload.get('method_id') or '')
    requested_configs = payload.get('solver_config_ids')
    if requested_method:
        specs = tuple(spec for spec in specs if spec.method_id == requested_method)
    if requested_configs is not None:
        requested_configs = tuple(str(value) for value in requested_configs)
        unknown = set(requested_configs) - {spec.config_id for spec in specs}
        if unknown:
            raise ValueError('unknown solver configuration requested')
        specs = tuple(spec for spec in specs if spec.config_id in requested_configs)
    overrides = payload.get('solver_overrides', {})
    if not isinstance(overrides, Mapping):
        raise ValueError('solver overrides must be a mapping')
    known_ids = {spec.config_id for spec in optical_solver_catalog()}
    if set(overrides) - known_ids:
        raise ValueError('override references unknown solver configuration')
    configured = []
    for spec in specs:
        values = overrides.get(spec.config_id, {})
        if not isinstance(values, Mapping) or set(values) - {'seed', 'ransac'}:
            raise ValueError('only PnP seed/ransac settings may be overridden')
        if values and 'refinement' not in spec.settings:
            raise ValueError('solver does not accept PnP settings')
        if 'ransac' in values and type(values['ransac']) is not bool:
            raise TypeError('ransac must be bool')
        if 'seed' in values and (type(values['seed']) is not int or not 0 <= values['seed'] <= 2147483647):
            raise ValueError('seed must be a nonnegative signed 32-bit integer')
        configured.append(SolverSpec(spec.method_id, spec.solver_id, {**dict(spec.settings), **dict(values)}))
    specs = tuple(configured)
    if not specs:
        raise ValueError('no solver configurations selected')
    calls, observations = [], []
    for method_id in dict.fromkeys(spec.method_id for spec in specs):
        # Record consumed domain options, not every other Method's imported
        # dataset or the execution selection. Large observations are added
        # once below to their owning Method's input set.
        option_keys = {
            'horizon_hybrid': ('horizon_model','camera_height_above_reference_surface_m','ransac_threshold_normalized'),
            'mountain_gnss': ('lever_arm_baseline_correction_left_rdf_m',),
            'cloud_gnss': ('lever_arm_baseline_correction_left_rdf_m',),
            'combined_hybrid': ('candidate_ids','candidate_dofs'),
        }.get(method_id, ())
        kwargs, evidence, priors, reason = {}, {'payload': {
            key: copy.deepcopy(payload[key]) for key in option_keys if key in payload
        }}, None, ''
        if payload.get('solver_input_sha256'):
            evidence['source_input_json_sha256'] = str(payload['solver_input_sha256'])
        try:
            profile, _ = owner._require_frozen_intrinsics()
            priors = owner._resolve_prior_poses(payload, prefer_frozen=True)
            annotations = copy.deepcopy(owner._annotation_root(payload))
            artifacts = {side: row['artifact'] for side, row in owner._frozen_frames.items()}
            evidence.update(profile=profile.to_mapping(), priors=[_pose_mapping(p) for p in priors],
                            annotations=annotations, artifacts={side: a.to_mapping() for side,a in artifacts.items()})
            kwargs = dict(profile=profile, priors=priors, annotations=annotations, artifacts=artifacts)
            if method_id in ('mountain_gnss', 'cloud_gnss'):
                reference = copy.deepcopy(owner._frozen_yaw90_reference)
                if reference is None:
                    raise ValueError('capture-associated Yaw90/GNSS reference missing')
                priors = reference_poses(reference)
                kwargs.update(priors=priors, reference=reference,
                              rotation_only=method_id == 'cloud_gnss',
                              simultaneity=owner._frozen_pair_simultaneity() if method_id == 'cloud_gnss' else (None,None,''))
                evidence.update(reference=reference, priors=[_pose_mapping(p) for p in priors],
                                simultaneity=kwargs['simultaneity'])
            elif method_id == 'terrain_pnp':
                metadata = owner._terrain_metadata
                if metadata is None or not metadata.full_pnp_height_ready:
                    raise ValueError('GeoTIFF with declared vertical datum required')
                root = payload.get('correspondences')
                if not isinstance(root, Mapping) or not root:
                    raise ValueError('import Terrain 3D/2D correspondences before batch execution')
                kwargs.update(correspondence_root=copy.deepcopy(root), correspondence_file_sha256='', terrain_metadata=metadata)
                evidence.update(correspondences=copy.deepcopy(root), terrain=metadata.to_mapping() if hasattr(metadata,'to_mapping') else {'sha256':metadata.sha256})
            elif method_id == 'drone_rtk_multiview':
                root = payload.get('drone_rtk_multiview', payload.get('multiview'))
                if not isinstance(root, Mapping):
                    root = owner._accumulated_drone_rtk_multiview_root()
                # Imported/accumulated origins are authoritative. Do not replace
                # them with a newer live GNSS origin during algorithm comparison.
                kwargs = dict(profile=profile, priors=priors, root=copy.deepcopy(root),
                              source_file_sha256='', live_geometry=None)
                evidence.update(drone_rtk_multiview=copy.deepcopy(root))
            elif method_id == 'drone_rtk_rotation_hybrid':
                root = payload.get('drone_yaw', payload.get('observations'))
                if not isinstance(root, Mapping) or not root:
                    raise ValueError('Drone RTK rotation observations required')
                kwargs.update(root=copy.deepcopy(root), drone_file_sha256='')
                evidence.update(drone_yaw=copy.deepcopy(root))
            elif method_id == 'checkerboard_stereo':
                root = payload.get('checkerboard_observations')
                if not isinstance(root, Mapping) or not root:
                    raise ValueError('Checkerboard corner observations required; import input JSON')
                kwargs = dict(profile=profile, priors=priors, root=copy.deepcopy(root))
                evidence.update(checkerboard_observations=copy.deepcopy(root))
            elif method_id in ('pixhawk_rtk_live','pixhawk_rp_gps_baseline_yaw'):
                windows = payload.get('sensor_pose_windows', {})
                root = windows.get(method_id) if isinstance(windows, Mapping) else None
                if not isinstance(root, Mapping) or not root:
                    raise ValueError('camera-RDF/NED sensor sample window required; raw body FRD attitude is not camera pose')
                expected_prior_hash = _payload_sha256({'left':_pose_mapping(priors[0]), 'right':_pose_mapping(priors[1])})
                if root.get('prior_pose_sha256') != expected_prior_hash:
                    raise ValueError('sensor window prior_pose_sha256 must match frozen local-NED reference poses')
                root = copy.deepcopy(dict(root))
                root['operating_intrinsics_profile_sha256'] = profile.profile_sha256
                kwargs = dict(priors=priors, root=root, method_id=method_id)
                evidence.update(sensor_pose_window=root)
            elif method_id == 'combined_hybrid':
                ids = payload.get('candidate_ids', ())
                if not isinstance(ids,(tuple,list)) or len(ids)<2:
                    raise ValueError('select at least two compatible candidate IDs and DOFs explicitly')
                candidates = tuple(owner._candidates[str(key)] for key in ids)
                priors = owner._candidate_priors[str(ids[0])]
                if any(owner._candidate_priors[str(key)] != priors for key in ids[1:]):
                    raise ValueError('Combined candidates must share explicit local-NED priors')
                kwargs = dict(candidates=candidates, priors=priors,
                              candidate_dofs=copy.deepcopy(payload.get('candidate_dofs',{})))
                evidence.update(candidates=[candidate_mapping_with_prior(c,priors) for c in candidates],
                                priors=[_pose_mapping(p) for p in priors])
        except Exception as exc:
            reason = f'{type(exc).__name__}: {exc}'
        if priors is not None:
            evidence['prior_pose_sha256'] = _payload_sha256({'left':_pose_mapping(priors[0]), 'right':_pose_mapping(priors[1])})
        if 'artifacts' in evidence:
            evidence['artifact_path_base'] = 'recording_session_root'
        observation_id = _payload_sha256({'method_id':method_id, 'inputs':evidence})
        observations.append({'observation_set_id': observation_id, 'method_id':method_id,
                             'inputs':evidence, 'coordinate_contract':'local NED metres; optical RDF rays; R_NED_from_optical_RDF'})
        for spec in (spec for spec in specs if spec.method_id == method_id):
            if method_id in ('pixhawk_rtk_live','pixhawk_rp_gps_baseline_yaw') and not reason:
                sensor_root = kwargs['root']
                settings = {name: sensor_root.get(name, default) for name, default in (
                    ('rotation_outlier_threshold_deg',5.0), ('baseline_outlier_threshold_m',0.5),
                    ('center_outlier_threshold_m',0.5))}
                if method_id == 'pixhawk_rp_gps_baseline_yaw':
                    settings['yaw90_offset_deg'] = sensor_root.get('yaw90_offset_deg')
                spec = SolverSpec(spec.method_id,spec.solver_id,settings)
            compute = None
            if not reason:
                # Each native call receives its own detached mutable containers.
                args = copy.deepcopy(kwargs)
                if method_id == 'horizon_hybrid':
                    values = dict(payload, solver_id=spec.solver_id)
                    if spec.settings.get('horizon_model'):
                        values['horizon_model'] = spec.settings['horizon_model']
                    elif spec.solver_id in ('tls','ransac_tls'):
                        values['horizon_model'] = 'flat_local'
                    compute = partial(HorizonPoseSolver().solve, values, **args)
                elif method_id in ('mountain_gnss','cloud_gnss'):
                    compute = partial(solve_mountain_candidate, payload, solver_id=spec.solver_id, **args)
                elif method_id == 'terrain_pnp':
                    refinement = spec.settings['refinement']
                    config = PnpEnsembleConfig(methods=('SQPNP','ROBUST_LSQ') if spec.solver_id=='ROBUST_LSQ' else (spec.solver_id,), refinements=() if refinement=='NONE' else (refinement,), use_ransac=spec.settings['ransac'], ransac_seed=spec.settings['seed'])
                    compute = partial(solve_terrain_candidate, pnp_config=config, refinement=refinement, solver=spec.solver_id, **args)
                elif method_id == 'drone_rtk_multiview':
                    if spec.solver_id == 'RAY_LSQ':
                        compute = partial(solve_drone_multiview_candidate, **args)
                    else:
                        refinement = spec.settings['refinement']
                        config = PnpEnsembleConfig(methods=('SQPNP','ROBUST_LSQ') if spec.solver_id=='ROBUST_LSQ' else (spec.solver_id,), refinements=() if refinement=='NONE' else (refinement,), use_ransac=spec.settings['ransac'], ransac_seed=spec.settings['seed'])
                        compute = partial(solve_drone_multiview_candidate, solver=spec.solver_id,
                                          pnp_config=config, refinement=refinement, **args)
                elif method_id == 'drone_rtk_rotation_hybrid':
                    compute = partial(solve_drone_yaw_candidate, solver_id=spec.solver_id, **args)
                elif method_id == 'checkerboard_stereo':
                    compute = partial(solve_checkerboard_candidate, solver_id=spec.solver_id, **args)
                elif method_id in ('pixhawk_rtk_live','pixhawk_rp_gps_baseline_yaw'):
                    compute = partial(solve_sensor_pose_candidate, solver_id=spec.solver_id, **args)
                elif method_id == 'combined_hybrid':
                    compute = partial(solve_combined_candidate, solver_id=spec.solver_id, **args)
            if compute is not None:
                compute = FrozenSolverComputation(compute.func, compute.args, compute.keywords)
            calls.append(PreparedSolverCall(spec, observation_id, f'solver-run-{uuid.uuid4().hex}', priors, compute, reason))
    return PreparedSolverBatch(batch_id, tuple(calls), tuple(observations))
