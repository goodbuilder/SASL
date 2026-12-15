"""Read-only R,t projection of solved poses and admitted solver evidence.

R maps left optical RDF to right optical RDF; t is in right optical RDF metres.
Compact R/P/Y describes RIGHT virtual FRD orientation relative to LEFT virtual
FRD, i.e. the inverse/basis-converted rotation, not Euler angles of that R.
Frozen candidates retain their own prior-bearing poses. This projection never
fills missing DOFs with newer sensors, runs a solver, applies or writes a profile.
"""
from __future__ import annotations

import copy
from .geometry_values import _payload_sha256
from collections.abc import Mapping
from Workstation.workstation_core.measurement_methods import (
    CHECKERBOARD_STEREO, MEASUREMENT_METHOD_IDS, MEASUREMENT_METHOD_LABELS,
    measurement_method_id_for_candidate,
)
from Workstation.workstation_core.optical_pose import (
    StereoPoseRdf, stereo_relative_virtual_frd_rpy_deg,
)


# These rows show raw frozen poses, before Measurement's per-pair sensor fill.
# Do not label a frozen Horizon/Cloud result as "+ live Pixhawk/GNSS".
_POSE_LABELS = {'horizon_hybrid': 'Horizon', 'cloud_gnss': 'Cloud',
                'drone_rtk_rotation_hybrid': 'Drone RTK Rotation'}


def _method(candidate_method):
    known = measurement_method_id_for_candidate(candidate_method)
    if known:
        return known
    if candidate_method == 'reference/checkerboard' or str(candidate_method).startswith('checkerboard'):
        return CHECKERBOARD_STEREO
    return str(candidate_method)


def _empty_row(method_id, solver_id, config_id):
    return {'row_id': f'solver:{method_id}:{config_id}', 'method_id': method_id,
            'label': _POSE_LABELS.get(method_id, MEASUREMENT_METHOD_LABELS.get(method_id, method_id)),
            'solver_id': solver_id, 'solver_label': solver_id,
            'solver_config_id': config_id, 'solver_settings': {},
            'value_source': 'NONE', 'state': 'NOT_COMPUTED', 'compute_status': 'NOT_COMPUTED',
            'reason': '아직 계산하지 않음',
            'warnings': [], 'rotation_right_from_left_rdf': None,
            'translation_right_from_left_rdf_m': None, 'right_origin_in_left_rdf_m': None,
            'relative_rpy_deg': None, 'created_utc_ns': None, 'age_basis': 'unknown',
            'candidate_id': '', 'solver_run_id': '', 'observation_set_id': '', 'batch_id': '',
            'active': False}


def relative_fields(stereo):
    """Validate a real RDF transform; preserve it if only Euler display is singular."""
    if not isinstance(stereo, StereoPoseRdf):
        stereo = StereoPoseRdf(stereo.rotation_right_from_left_rdf,
                               stereo.translation_right_from_left_rdf_m)
    result = {'rotation_right_from_left_rdf': stereo.rotation_right_from_left_rdf,
              'translation_right_from_left_rdf_m': stereo.translation_right_from_left_rdf_m,
              'right_origin_in_left_rdf_m': stereo.right_origin_in_left_rdf_m,
              'baseline_m': stereo.baseline_m}
    try:
        result['relative_rpy_deg'] = stereo_relative_virtual_frd_rpy_deg(stereo.rotation_right_from_left_rdf)
        result['rpy_reason'] = ''
    except ValueError as exc:
        # StereoPoseRdf already validates SO(3); a singular Euler chart does
        # not invalidate the full matrix or the metric translation.
        result['relative_rpy_deg'] = None
        result['rpy_reason'] = str(exc)
    return result


def tag_live_rows(snapshot):
    rows = []
    for original in snapshot.get('rows', ()):
        row = copy.deepcopy(dict(original))
        method_id = str(row['method_id'])
        row.update(row_id=f'live:{method_id}', solver_id='live_sensor',
                   solver_label='센서 갱신', value_source='LIVE', age_basis='oldest_input_monotonic')
        if row.get('rotation_right_from_left_rdf') is not None and row.get('translation_right_from_left_rdf_m') is not None:
            row.update(relative_fields(StereoPoseRdf(row['rotation_right_from_left_rdf'],
                                                    row['translation_right_from_left_rdf_m'])))
        if row.get('rpy_reason'):
            row['reason'] = str(row.get('reason') or '') + ' · 상대 R/P/Y 특이점: 전체 행렬로 확인'
        rows.append(row)
    return rows


def _candidate_row(row, candidate, cache, *, active_candidate_id,
                   current_profile_hash, geometry_allowed, intrinsics_reasons):
    cached = cache.get(candidate.candidate_id)
    if cached is None or cached[0] is not candidate:
        fields = relative_fields(candidate.stereo_pose_rdf)
        cache[candidate.candidate_id] = (candidate, fields)
    else:
        fields = cached[1]
    row.update(copy.deepcopy(fields))
    row.update(value_source='FROZEN', state='FROZEN', compute_status='SUCCEEDED',
               reason='고정 관측으로 계산한 후보 pose · Apply/실시간 보완 전',
               candidate_id=candidate.candidate_id, pose_solution_id=candidate.candidate_id,
               created_utc_ns=candidate.created_utc_ns, age_basis='pose_created_utc',
               solver_run_id=candidate.solver_run_id, observation_set_id=candidate.observation_set_id,
               batch_id=candidate.batch_id, active=candidate.candidate_id == active_candidate_id,
               input_hashes=dict(candidate.input_hashes), warnings=list(candidate.warnings),
               observability_by_side={side: dict(values) for side, values in candidate.observability_by_side},
               optimized_dofs=list(candidate.optimized_dofs.selected_names),
               translation_source='candidate_pose',
               quality_metrics=dict(candidate.quality_metrics))
    missing = {side: [name for name, observed in values if not observed]
               for side, values in candidate.observability_by_side}
    row['prior_dofs_by_side'] = missing
    if any(missing.values()):
        row['reason'] += ' · 미관측 DOF는 기존 기준값 포함'
    expected = dict(candidate.input_hashes).get('operating_intrinsics_profile_sha256', '')
    if not geometry_allowed:
        row['state'] = 'BLOCKED'
        row['reason'] += ' · 현재 K,D 사용 불가: ' + '; '.join(str(v) for v in intrinsics_reasons)
    elif expected and expected != current_profile_hash:
        row['state'] = 'BLOCKED'
        row['reason'] += ' · 계산 당시 K,D와 현재 K,D가 다름'
    if row.get('rpy_reason'):
        row['reason'] += ' · 상대 R/P/Y 특이점: 전체 행렬로 확인'
    row['intrinsics_compatible'] = (row['state'] != 'BLOCKED') if expected else None
    if not geometry_allowed:
        row['intrinsics_compatible'] = False
    elif not expected:
        row['reason'] += ' · 원본 K,D 식별자 없음 (현재 K,D 호환성 미확인)'


def build_optical_rt_rows(*, catalog, candidates, evidence, active_candidate_id='',
                          current_profile_hash='', geometry_allowed=True,
                          intrinsics_reasons=(), profiles=(), geometry_cache=None):
    """One latest-admitted result per Method/config; all no-result slots remain.

    Batch insertion order, not completion time/UTC, decides latest admission.
    A pending/failed new run does not reuse an older successful matrix. Older
    candidates remain in candidate history and a separately loaded active
    profile remains available as a PROFILE row.
    """
    cache = geometry_cache if geometry_cache is not None else {}
    candidates = tuple(candidates)
    present_ids = {candidate.candidate_id for candidate in candidates}
    for key in tuple(cache):
        if key not in present_ids:
            cache.pop(key)
    configs = {}
    for config in (*catalog, *evidence.get('solver_configs', ())):
        method = str(config['method_id']); config_id = str(config['solver_config_id'])
        configs[(method, config_id)] = dict(config)
    rows = {}
    for key, config in configs.items():
        row = _empty_row(key[0], str(config['solver_id']), key[1])
        settings = copy.deepcopy(config.get('settings') or {})
        row['solver_settings'] = settings
        if settings.get('refinement'):
            row['solver_label'] += ' / ' + str(settings['refinement'])
        rows[key] = row

    candidate_by_id = {candidate.candidate_id: candidate for candidate in candidates}
    latest_candidates = {}
    for position, candidate in enumerate(candidates):
        method = _method(candidate.method)
        config_id = candidate.solver_config_id or f'untagged:{candidate.solver_id or candidate.method}'
        key = (method, config_id)
        current = latest_candidates.get(key)
        if current is None or (int(candidate.created_utc_ns or 0), position) > current[:2]:
            latest_candidates[key] = (int(candidate.created_utc_ns or 0), position, candidate)
        if key not in rows:
            row = _empty_row(method, candidate.solver_id or 'legacy_unspecified', config_id)
            if not candidate.solver_id:
                row['solver_label'] = '이전 후보 (Solver 식별자 없음)'
            rows[key] = row

    run_order = {}
    batch_times = {}
    for batch_index, batch in enumerate(evidence.get('solver_batches', ())):
        batch_times[str(batch['batch_id'])] = batch.get('created_utc_ns')
        for run_index, run_id in enumerate(batch.get('solver_run_ids', ())):
            run_order[str(run_id)] = (batch_index, run_index)
    latest_runs = {}
    for fallback_index, run in enumerate((*evidence.get('solver_runs', ()), *evidence.get('pending_runs', ()))):
        key = (str(run['method_id']), str(run['solver_config_id']))
        order = run_order.get(str(run['solver_run_id']), (-1, fallback_index))
        current = latest_runs.get(key)
        if current is None or order > current[0]:
            latest_runs[key] = (order, run)
        if key not in rows:
            rows[key] = _empty_row(key[0], str(run['solver_id']), key[1])

    for key, row in rows.items():
        run_entry = latest_runs.get(key)
        candidate_entry = latest_candidates.get(key)
        candidate = candidate_entry[2] if candidate_entry is not None else None
        if run_entry is not None:
            run = run_entry[1]
            row.update({name: run.get(name, '') for name in (
                'solver_run_id', 'observation_set_id', 'batch_id', 'pose_solution_id')})
            row['compute_status'] = str(run['status'])
            if run['status'] != 'SUCCEEDED':
                row.update(state=str(run['status']), reason=str(run.get('reason') or run['status']),
                           created_utc_ns=batch_times.get(str(run.get('batch_id'))),
                           age_basis='batch_admitted_utc')
                continue
            candidate = candidate_by_id.get(str(run.get('pose_solution_id') or ''))
            if candidate is None:
                row.update(state='ERROR', reason='계산 성공 기록에 해당하는 후보 pose를 찾을 수 없음')
                continue
            if (_method(candidate.method) != key[0] or candidate.solver_config_id != key[1]
                    or candidate.solver_run_id != str(run['solver_run_id'])
                    or candidate.solver_id != str(run['solver_id'])):
                row.update(state='ERROR', reason='계산 기록과 후보의 Method/Solver 실행 식별자가 다름')
                continue
        if candidate is not None:
            try:
                _candidate_row(row, candidate, cache, active_candidate_id=active_candidate_id,
                               current_profile_hash=current_profile_hash, geometry_allowed=geometry_allowed,
                               intrinsics_reasons=intrinsics_reasons)
            except (TypeError, ValueError, AttributeError) as exc:
                row.update(state='ERROR', reason=str(exc))

    seen_profiles = {}
    for entry in profiles:
        profile = entry.get('profile')
        if profile is None or getattr(profile, 'extrinsics', None) is None:
            continue
        metadata = profile.metadata if isinstance(profile.metadata, Mapping) else {}
        # content_sha256 covers R,t mathematics only. Equal R,t from two
        # different solvers/calibrations must keep their distinct provenance.
        identity = _payload_sha256({
            'profile_id': profile.profile_id, 'method': profile.method,
            'source_zoom_level': profile.source_zoom_level,
            'source_intrinsics_sha256': profile.source_intrinsics_sha256,
            'extrinsics_sha256': profile.content_sha256, 'metadata': dict(metadata)})
        if identity in seen_profiles:
            seen_profiles[identity]['active'] |= bool(entry.get('active'))
            continue
        method = _method(profile.method)
        if method not in MEASUREMENT_METHOD_IDS:
            method = str(entry.get('default_method_id') or method)
        config_id = str(metadata.get('solver_config_id') or '')
        row = _empty_row(method, str(metadata.get('solver_id') or 'loaded_profile'), config_id)
        row.update(row_id=f'profile:{identity}', profile_id=profile.profile_id,
                   profile_method=profile.method, source_zoom_level=profile.source_zoom_level,
                   solver_label=str(metadata.get('solver_id') or '저장 R,t 프로파일'),
                   value_source='PROFILE', state='PROFILE', compute_status='LOADED',
                   reason=str(entry.get('source_label') or '저장 프로파일의 고정 R,t'),
                   active=bool(entry.get('active')), input_hashes={
                       'profile_content_sha256': profile.content_sha256,
                       'profile_provenance_sha256': identity,
                       'source_intrinsics_sha256': profile.source_intrinsics_sha256},
                   pose_roles=copy.deepcopy(metadata.get('pose_roles') or {}))
        row['solver_settings'] = copy.deepcopy((configs.get((method, config_id)) or {}).get('settings') or {})
        if row['solver_settings'].get('refinement'):
            row['solver_label'] += ' / ' + str(row['solver_settings']['refinement'])
        row.update({name: str(metadata.get(name) or '') for name in (
            'candidate_id', 'solver_run_id', 'observation_set_id', 'batch_id')})
        try:
            stereo = StereoPoseRdf(profile.extrinsics.rotation_left_to_right,
                                   profile.extrinsics.translation_left_to_right_m)
            row.update(relative_fields(stereo))
        except (ValueError, TypeError, AttributeError) as exc:
            row.update(state='ERROR', reason=str(exc), value_source='NONE')
        expected = str(metadata.get('operating_intrinsics_profile_sha256') or '')
        row['intrinsics_compatible'] = None
        if row['state'] != 'ERROR':
            if not geometry_allowed:
                row.update(state='BLOCKED', intrinsics_compatible=False,
                           reason=row['reason'] + ' · 현재 K,D 사용 불가: ' + '; '.join(str(v) for v in intrinsics_reasons))
            elif expected and expected != current_profile_hash:
                row.update(state='BLOCKED', intrinsics_compatible=False,
                           reason=row['reason'] + ' · 현재 K,D와 프로파일 K,D가 다름')
            elif expected:
                row['intrinsics_compatible'] = True
            else:
                row['reason'] += ' · 현재 K,D 호환성 미확인'
        if row.get('rpy_reason'):
            row['reason'] += ' · 상대 R/P/Y 특이점: 전체 행렬로 확인'
        rows[(method, f'profile:{identity}')] = row
        seen_profiles[identity] = row

    displayed_candidates = {row.get('candidate_id') for row in rows.values()
                            if row.get('value_source') == 'FROZEN'}
    for candidate_id in tuple(cache):
        if candidate_id not in displayed_candidates:
            cache.pop(candidate_id)
    order = {method: index for index, method in enumerate(MEASUREMENT_METHOD_IDS)}
    return [rows[key] for key in sorted(rows, key=lambda key: (
        order.get(key[0], len(order)), key[0], rows[key]['solver_id'], key[1]))]
