#!/usr/bin/env python3
"""Read-only analysis of the fixed 8배줌 workbook/log manifest.
Print derived metadata and descriptive results to stdout. Never writes inputs.
Reuses the repository's reviewed XLSX/JSONL readers; requires only Python 3.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import runpy

HELPERS = Path(__file__).resolve().parent.parent / 'gnss_baseline_yaw_field_characterization' / 'analyze_selected_runs.py'
H = runpy.run_path(str(HELPERS))
MAIN, COMP = H['MAIN_METHOD'], H['COMPARATOR_METHOD']
read, number = H['read_sheet'], H['as_float']


def analyze(root, manifest_path):
    output = []
    all_pair_ids = Counter()
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    for entry in sorted(manifest, key=lambda e: e['workbook']):
        path = root / entry['workbook']
        logs = [root / log['path'] for log in entry['logs']]
        for relative, expected in [(entry['workbook'], entry['workbook_sha256'])] + [(v['path'], v['sha256']) for v in entry['logs']]:
            candidate = root / relative
            if not candidate.resolve().is_relative_to(root.resolve()):
                raise ValueError('Manifest path escapes archive root')
            if H['sha256_file'](candidate) != expected:
                raise ValueError(f'Manifest source hash mismatch: {relative}')
        before = H['sha256_file'](path)
        item = {'workbook': str(path.relative_to(root)), 'session': path.parent.name,
                'workbook_sha256': before}
        item['logs'] = [{'path': str(p.relative_to(root)), 'sha256': H['sha256_file'](p)} for p in logs]
        summary = read(path, '00_요약')
        item['summary'] = H['method_summary'](summary)
        cal = read(path, '03_Calibration')
        item['calibration'] = [
            {'side': r.get('B'), 'profile_sha256': r.get('C'),
             'width': number(r.get('E')), 'height': number(r.get('F')),
             'fx': number(r.get('G')), 'fy': number(r.get('K')),
             'cx': number(r.get('I')), 'cy': number(r.get('L')),
             'distortion': [number(r.get(c)) for c in ['R','S','T','U','V']],
             'image_count': number(r.get('AA')), 'reprojection_error_px': number(r.get('Z'))}
            for _,r in cal[1:]]
        try:
            pairs = H['parse_pair_ranges'](read(path, '01_거리비교'))
        except ValueError as e:
            item['group'] = 'no_paired_methods'
            item['reason'] = str(e)
            item['workbook_unchanged'] = H['sha256_file'](path) == before
            output.append(item)
            continue
        if len(logs) != 1:
            seqs = [int(p['pair_sequence']) for p in pairs]
            item['group'] = 'workbook_only'
            item['paired_comparison_rows'] = len(pairs)
            item['duplicate_comparison_sequences'] = len(seqs) - len(set(seqs))
            item['reason'] = 'No unique method log; identity/timing audit deferred'
            item['workbook_unchanged'] = H['sha256_file'](path) == before
            output.append(item)
            continue
        flat = read(path, '90_Flat')
        header = flat[0][1]
        for col,label in {'C':'pair_sequence','D':'method_id','AP':'Range','BB':'ray_gap_m','BD':'left_depth_m','BE':'right_depth_m'}.items():
            if header.get(col) != label:
                raise ValueError(f'{path.name}: unexpected schema {col}')
        rows = {method:{} for method in (MAIN, COMP)}
        for _,r in flat[1:]:
            method,seq = r.get('D'), number(r.get('C'))
            if method in rows and seq is not None:
                if int(seq) in rows[method]:
                    raise ValueError(f'{path.name}: duplicate pair sequence within workbook method {method} {seq}')
                rows[method][int(seq)] = r
        depths = H['parse_method_depths'](flat)
        forward = {seq for seq,d in depths[MAIN].items() if d['forward_depth']} & {seq for seq,d in depths[COMP].items() if d['forward_depth']}
        forward_pairs = [p for p in pairs if int(p['pair_sequence']) in forward]
        seqs = [int(p['pair_sequence']) for p in pairs]
        if len(seqs) != len(set(seqs)):
            raise ValueError('duplicate pair sequence in comparison sheet')
        item['all_paired_outputs'] = H['summarize_paired_ranges'](pairs)
        item['forward_paired_outputs'] = H['summarize_paired_ranges'](forward_pairs)
        item['joint_forward_counts_on_finite_pairs'] = dict(Counter(
            str((bool(depths[MAIN][int(p['pair_sequence'])]['forward_depth']),
                 bool(depths[COMP][int(p['pair_sequence'])]['forward_depth']))) for p in pairs))
        item['depth_outcomes'] = {m:dict(Counter('forward' if d['forward_depth'] else 'both_nonpositive' if d['both_nonpositive_depth'] else 'mixed_or_missing' for d in ds.values())) for m,ds in depths.items()}
        item['status_counts'] = {m:dict(Counter(r.get('F','missing') for r in rs.values())) for m,rs in rows.items()}
        item['target_classes'] = dict(Counter(r.get('N','') for r in rows[MAIN].values()))
        item['workbook_gap_m'] = {m:H['distribution']([v for seq,r in rs.items() if seq in forward and (v:=number(r.get('BB'))) is not None]) for m,rs in rows.items()}
        if len(logs) != 1:
            item['group'] = 'workbook_only'
            item['reason'] = 'Expected one method-evaluation log; observed '+str(len(logs))
        else:
            log = logs[0]
            info = H['analyze_method_log'](log, forward)
            log_sequences = []
            zooms = Counter()
            ranges = {m:{} for m in (MAIN,COMP)}
            axes = Counter()
            for line in log.open(encoding='utf-8'):
                record = json.loads(line)
                seq = int(record['pair_sequence'])
                log_sequences.append(seq)
                pair_id = record.get('pair_id')
                if pair_id:
                    all_pair_ids[pair_id] += 1
                for o in record.get('outcomes',[]):
                    m = o.get('method_id')
                    if m not in ranges:
                        continue
                    a = o.get('attempt_payload',{})
                    tri = (o.get('result',{}).get('triangulated') or {})
                    ranges[m][seq] = number(tri.get('range_m'))
                    if m == MAIN:
                        intr = a.get('intrinsics',{})
                        zooms[str((intr.get('active_zoom_level'),intr.get('intrinsics_source_zoom_level')))] += 1
                        axes[str((a.get('measurement_frame'), a.get('measurement_unit'), tri.get('output_frame')))] += 1
            if len(log_sequences) != len(set(log_sequences)):
                raise ValueError('duplicate sequence in method log')
            item['zoom_pairs_active_source'] = dict(zooms)
            item['frame_contract_counts'] = dict(axes)
            item['log_pair_count'] = len(log_sequences)
            checks = {}
            for m,key in ((MAIN,'gps_yaw_90_m'),(COMP,'pixhawk_rtk_m')):
                deltas = [abs(p[key]-ranges[m][int(p['pair_sequence'])]) for p in pairs if ranges[m].get(int(p['pair_sequence'])) is not None]
                checks[m] = {'n':len(deltas),'max_absolute_difference_m':max(deltas) if deltas else None}
            item['workbook_vs_log_range_check'] = checks
            item['finite_log_pairs_absent_from_workbook_comparison'] = sorted(
                seq for seq in set(ranges[MAIN]) & set(ranges[COMP])
                if ranges[MAIN][seq] is not None and ranges[COMP][seq] is not None
                and seq not in set(seqs))
            item['branch_and_timing'] = {k:v for k,v in info.items() if k not in ('fresh_pair_sequences','fresh_gps_pair_sequences')}
            for field,name in [('fresh_pair_sequences','yaw_fresh_forward'),('fresh_gps_pair_sequences','gps_fresh_forward')]:
                eligible = set(info[field])
                item[name] = H['summarize_paired_ranges']([p for p in forward_pairs if int(p['pair_sequence']) in eligible])
            item['both_gps_ages_within_1s_count'] = len(info['fresh_gps_pair_sequences'])
            eight_only = set(zooms) == {'(8, 8)'}
            if not eight_only:
                item['group'] = 'zoom_metadata_mismatch_or_unknown'
            elif any(c['image_count'] and c['image_count'] > 0 for c in item['calibration']):
                item['group'] = '8x_recorded_calibration'
            else:
                item['group'] = '8x_zero_image_calibration'
        item['workbook_unchanged'] = H['sha256_file'](path) == before
        item['logs_unchanged'] = all(H['sha256_file'](root/z['path']) == z['sha256'] for z in item['logs'])
        if not item['workbook_unchanged'] or not item['logs_unchanged']:
            raise ValueError('Source hash changed during read-only analysis')
        output.append(item)
    return {'scope':'Fixed manifest from the 8배줌 workbook census; not an independent physical setup census',
            'coordinate_contract':'attempt-local baseline_center_frd [F,R,D] metres; scalar Range and closest gap; host receive time ages',
            'groups':dict(Counter(x['group'] for x in output)),
            'duplicate_log_pair_ids':sum(c-1 for c in all_pair_ids.values() if c>1),
            'observed_log_pair_id_count':sum(all_pair_ids.values()),
            'sessions':output}

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root',type=Path,required=True)
    parser.add_argument('--manifest',type=Path,default=Path(__file__).with_name('inventory.json'))
    args=parser.parse_args()
    print(json.dumps(analyze(args.data_root,args.manifest),ensure_ascii=False,indent=2))
