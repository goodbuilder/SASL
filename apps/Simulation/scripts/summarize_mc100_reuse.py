#!/usr/bin/env python3
"""Verify immutable reused-fit outputs and report MC100 and paper-MC20 separately.

No optimizer, sensor generator or simulator is imported. Triangulation outputs
are fixed source inputs; this program calculates run-level descriptive statistics.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

SIM_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_ROOT))
from campaigns.stereo_v1_1.paper_reanalysis_statistics import summarize_cases


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def owned(root, relative):
    path = (root / relative).resolve()
    if Path(relative).is_absolute() or not path.is_relative_to(root):
        raise ValueError('Result path escapes its execution root')
    return path


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def collect(root):
    root = root.resolve(strict=True)
    completion = read(root / 'completion.json')
    reuse_completion = read(root / 'reuse_completion.json')
    manifest = read(root / 'execution_manifest.json')
    plan = read(root / 'reuse_plan.json')
    for record in (plan, manifest, reuse_completion):
        if any(record.get(field) is not False for field in
               ('calibration_recomputed', 'sensor_regenerated', 'new_flight')):
            raise ValueError('This report only accepts archived-fit reuse without new noise or flight')
    if (reuse_completion.get('status') != 'COMPLETE'
            or reuse_completion.get('execution_plan_sha256') != sha(root / 'reuse_plan.json')
            or manifest.get('execution_plan_sha256') != sha(root / 'reuse_plan.json')
            or completion.get('source_integrity_after_execution') != 'PASS'):
        raise ValueError('Reuse plan/completion integrity is not established')
    for name, expected_hash in manifest['code_sha256'].items():
        if Path(name).name != name or sha(root / 'source_snapshot' / name) != expected_hash:
            raise ValueError('Execution source snapshot checksum mismatch')
    expected = plan['cases']
    if completion.get('status') != 'COMPLETE' or completion.get('completed_cases') != len(expected):
        raise ValueError('A complete evaluation is required')
    if len(expected) != 15000:
        raise ValueError('This report requires the complete nominal MC100 population of 15000 fits')
    freeze = read(root / 'calibration_freeze.json')['cases']
    expected_keys = {row['case_key'] for row in expected}
    if len(expected_keys) != len(expected) or set(freeze) != expected_keys:
        raise ValueError('Expected/frozen population is incomplete or duplicated')
    records, sources, seen = [], [], set()
    for line in (root / 'result_index.jsonl').read_text().splitlines():
        row = json.loads(line)
        key = row['case_key']
        if key not in expected_keys or key in seen:
            raise ValueError('Unexpected/duplicate result index entry')
        path = owned(root, row['result_path'])
        if sha(path) != row['result_sha256']:
            raise ValueError(f'Result checksum mismatch: {key}')
        result = read(path)
        if result['case']['case_key'] != key:
            raise ValueError('Result index identity differs from its record')
        if (read(path.parent / 'calibration.json') != result['calibration']
                or sha(path.parent / 'calibration.json') != freeze[key]['calibration_sha256']
                or result['calibration_sha256'] != freeze[key]['calibration_sha256']
                or sha(path.parent / 'estimator_inputs.json') != freeze[key]['estimator_inputs_sha256']
                or sha(path.parent / 'samples.jsonl') != result['samples_sha256']):
            raise ValueError(f'Case artifact checksum mismatch: {key}')
        records.append(result)
        sources.append({'case_key': key, 'result_path': row['result_path'], 'result_sha256': row['result_sha256']})
        seen.add(key)
    if seen != expected_keys:
        raise ValueError('Missing completed results')
    all_summary = summarize_cases(records, expected)
    subset = [r for r in records if r['case']['trial_index'] % 5 == 0]
    subset_expected = [c for c in expected if c['trial_index'] % 5 == 0]
    if len(subset) != 3000:
        raise ValueError('Paper MC identifiers must select exactly 3000 cases')
    paper_summary = summarize_cases(subset, subset_expected)
    sources = {r['case_key']: r for r in sources}
    flat = []
    for result in records:
        case, fit, evaluation = result['case'], result['calibration'], result['evaluation']
        metrics = evaluation['metrics']
        trace = evaluation['attitude_trace']['per_camera']

        def angle(side, stage, component, source_trace=trace):
            return (source_trace[side].get(stage) or {}).get(component)

        flat.append({
            'case_key': case['case_key'], 'method': case['method'], 'variant': case['attitude_variant'],
            'path': case['calibration_run_id'].split('-')[1],
            'repetition': int(case['calibration_run_id'][-2:]), 'trial': case['trial_index'],
            'convergence': fit['convergence_status'],
            'valid_count': metrics['valid_position_estimate_count'] if metrics else 0,
            'detected_count': metrics['both_detected_pair_count'] if metrics else None,
            'error_count': metrics['error_evaluable_pair_count'] if metrics else 0,
            'rmse_m': metrics['position_3d_rmse_m'] if metrics else None,
            'actual_yaw_left_deg': angle('left', 'actual', 'yaw_heading_deg'),
            'actual_yaw_right_deg': angle('right', 'actual', 'yaw_heading_deg'),
            'initial_yaw_left_deg': angle('left', 'initial', 'yaw_heading_deg'),
            'initial_yaw_right_deg': angle('right', 'initial', 'yaw_heading_deg'),
            'estimated_yaw_left_deg': angle('left', 'estimated', 'yaw_heading_deg'),
            'estimated_yaw_right_deg': angle('right', 'estimated', 'yaw_heading_deg'),
            'roll_error_left_deg': angle('left', 'estimated_error', 'roll_optical_deg'),
            'pitch_error_left_deg': angle('left', 'estimated_error', 'pitch_correction_deg'),
            'roll_error_right_deg': angle('right', 'estimated_error', 'roll_optical_deg'),
            'pitch_error_right_deg': angle('right', 'estimated_error', 'pitch_correction_deg'),
            'result_path': sources[case['case_key']]['result_path'],
            'result_sha256': sources[case['case_key']]['result_sha256'],
        })
    # Put the paper subset first inside each 500-run group. Both populations
    # can then use ordinary, inspectable percentile ranges without array formulas.
    flat.sort(key=lambda row: (row['method'], row['variant'], row['path'],
                              row['trial'] % 5 != 0, row['repetition'], row['trial']))
    return {
        'schema_version': 'mc100_reuse_report_v1',
        'scope': 'G0/Y0/matched-200 calibration, IMU 0.02 degrees, all original V0 science pairs',
        'calibration_recomputed': False, 'sensor_regenerated': False, 'new_gazebo_flight': False,
        'populations': {'MC100': all_summary, 'paper_MC20': paper_summary},
        'records': flat,
        'provenance': {'execution_manifest_sha256': sha(root / 'execution_manifest.json'),
                       'reuse_plan_sha256': sha(root / 'reuse_plan.json'),
                       'calibration_freeze_sha256': sha(root / 'calibration_freeze.json'),
                       'completion_sha256': sha(root / 'completion.json'),
                       'summarizer_sha256': sha(Path(__file__)),
                       'statistics_sha256': sha(SIM_ROOT / 'campaigns/stereo_v1_1/paper_reanalysis_statistics.py')},
        'limitations': [
            'MC100 means 100 conditional sensor-error draws per flight; there are five flights per path.',
            'Paper-MC20 selects identifiers 0,5,...,95 from exactly the same evaluated fits.',
            'The prior matched_200 evaluation also subsampled V0 to 200 pairs; its position metrics have a different population.',
            'Only the archived nominal 0.02-degree full-path grid is included here. The six-level final postprocessor is unavailable.',
            'The archived 0.05-degree P0/P2 sensitivity is not mixed with the nominal five-path grid.',
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--analysis-root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    report = collect(args.analysis_root)
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write('\n')
    print(json.dumps({'case_count':len(report['records']), 'populations':list(report['populations']),
                      'output':str(args.output)},ensure_ascii=False))


if __name__ == '__main__':
    main()
