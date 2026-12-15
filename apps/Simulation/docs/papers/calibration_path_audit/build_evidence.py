#!/usr/bin/env python3
"""Reaggregate frozen ENU scalar errors; never fit or run simulation.

Default mode uses packaged source rows. --extract reads the original campaign
and refreshes the portable evidence subset. No source artifact is modified.
"""
import argparse
import csv
import hashlib
import json
import math
import shutil
import statistics as st
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CAMPAIGN = ROOT / 'apps/Simulation/recordings/stereo_v1_1/paper1_v1_2_001'
SOURCE = CAMPAIGN / 'analysis_versions/analysis_9cfd7c6cd10b'
E = HERE / 'evidence'

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def dump(name, data):
    (E / name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')

def write_csv(name, rows):
    with (E/name).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--extract', action='store_true')
    args = parser.parse_args(); E.mkdir(exist_ok=True)
    if args.extract:
        manifest = []
        for src, name in [(SOURCE/'path_selection.json','path_selection.json'),
                          (SOURCE/'analysis_methodology.md','analysis_methodology.txt'),
                          (CAMPAIGN/'frozen_protocol/v1_2_specification.json','specification.json')]:
            shutil.copyfile(src, E/name)
            manifest.append({'source':str(src.relative_to(ROOT)), 'sha256':digest(src),'packaged':name})
        rows=[]
        with (SOURCE/'evaluation_metrics.csv').open() as f:
            for r in csv.DictReader(f):
                if (r['calibration_run_id'].startswith('G0-') and
                    r['method'] in ('A_rtk_independent','B_rtk_joint') and
                    r['attitude_variant']=='RPY_IMU' and
                    r['data_scope'] in ('all_data','matched_200')):
                    rows.append(r)
        write_csv('evaluation_subset.csv', rows)
        manifest.append({'source':str((SOURCE/'evaluation_metrics.csv').relative_to(ROOT)),
                         'sha256':digest(SOURCE/'evaluation_metrics.csv'),
                         'packaged':'evaluation_subset.csv', 'subset_sha256':digest(E/'evaluation_subset.csv'),
                         'filter':'G0; A/B; RPY_IMU; all_data or matched_200; retain all statuses'})
        dump('provenance.json', manifest)
    with (E/'evaluation_subset.csv').open() as f: rows=list(csv.DictReader(f))
    assert len(rows)==70000, len(rows)
    groups=defaultdict(list); identities=set()
    for r in rows:
        key=tuple(r[k] for k in ['calibration_run_id','evaluation_run_id','trial_index','yaw_case','data_scope','method','attitude_variant'])
        assert key not in identities; identities.add(key)
        assert r['evaluation_status']=='EVALUATED', r
        assert r['evaluation_run_id']=='G0-V0-'+r['calibration_run_id'].split('-')[-1]
        value=float(r['position_3d_rmse_m']); assert math.isfinite(value)
        groups[(r['data_scope'],r['calibration_run_id'],r['method'][0])].append(value)
    assert len(groups)==100
    runs=[]
    for (scope,run,method), values in sorted(groups.items()):
        assert len(values)==700
        runs.append(dict(scope=scope,path=run.split('-')[1],repetition=int(run[-2:]),method=method,
                         count=len(values),mean_case_rmse_m=st.mean(values)))
    write_csv('run_means.csv', runs)
    paths=[]
    selection=json.loads((E/'path_selection.json').read_text()); pred=selection['per_calibration_prediction']
    assert len(pred)==75
    for path in ['P0','P1','P2','P3','P4']:
        rr=[r for r in pred if r['path_id']==path]
        assert len(rr)==15
        score=st.median(r['predicted_position_uncertainty_mean_sigma_m'] for r in rr)
        stored=next(r for r in selection['candidate_summary'] if r['path_id']==path)
        assert abs(score-stored['predicted_position_uncertainty_mean_sigma_m'])<1e-12
        row=dict(path=path,score_m=score,duration_s=stored['reference_duration_mean_s'])
        for m in 'ABC':
            row['score_'+m+'_m']=st.median(r['predicted_position_uncertainty_mean_sigma_m'] for r in rr if r['method'][0]==m)
        for scope in ['all_data','matched_200']:
            for m in 'AB':
                row[scope+'_'+m+'_m']=st.mean(r['mean_case_rmse_m'] for r in runs if r['path']==path and r['scope']==scope and r['method']==m)
        paths.append(row)
    write_csv('path_summary.csv',paths)
    loo=[]
    for omit in range(1,6):
        scores={p:st.median(r['predicted_position_uncertainty_mean_sigma_m'] for r in pred if r['path_id']==p and r['repetition']!=omit) for p in ['P0','P1','P2','P3','P4']}
        order=sorted(scores,key=lambda p:(scores[p],next(r['duration_s'] for r in paths if r['path']==p),p))
        loo.append(dict(omitted_repetition=omit,winner=order[0],**scores))
    write_csv('leave_one_repetition.csv',loo)
    paired=[]
    for scope in ['all_data','matched_200']:
        for m in 'AB':
            for rep in range(1,6):
                vals={r['path']:r['mean_case_rmse_m'] for r in runs if r['scope']==scope and r['method']==m and r['repetition']==rep}
                paired.append(dict(scope=scope,method=m,repetition=rep,P0_m=vals['P0'],P2_m=vals['P2'],delta_P2_minus_P0_m=vals['P2']-vals['P0']))
    write_csv('paired_deltas.csv',paired)
    dump('audit.json',dict(rows=len(rows),unique_identities=len(identities),run_groups=len(runs),
                         cases_per_run_group=700,finite_evaluated=True,selection_rows=len(pred),
                         frame='world ENU [east,north,up], metres; scalar 3D RMSE',
                         aggregation='arithmetic mean of case RMSE, not pooled-frame RMSE',
                         build_sha256=digest(Path(__file__))))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(9,3.6),sharey=True)
    for ax,scope in zip(axes,['all_data','matched_200']):
        for m,marker in [('A','o'),('B','s')]:
            vals=[r['delta_P2_minus_P0_m']*1000 for r in paired if r['scope']==scope and r['method']==m]
            ax.plot(range(1,6),vals,marker=marker,label=m)
        ax.axhline(0,color='black',lw=.8); ax.set_title(scope);ax.set_xlabel('Recorded repetition ID'); ax.set_xticks(range(1,6));ax.legend()
    axes[0].set_ylabel('Mean case RMSE: P2 minus P0 (mm)')
    fig.suptitle('Descriptive paired differences; not independent-flight inference')
    fig.tight_layout();fig.savefig(HERE/'paired_deltas.svg');fig.savefig(HERE/'paired_deltas.png',dpi=180);plt.close(fig)
    print(json.dumps({'audit':json.loads((E/'audit.json').read_text()),'paths':paths,'loo':loo,'paired':paired},indent=2))

if __name__=='__main__': main()
