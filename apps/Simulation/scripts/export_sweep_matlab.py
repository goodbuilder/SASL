#!/usr/bin/env python3
"""Export immutable v1.2 results into portable MATLAB v5 files.

Coordinates are copied verbatim: world ENU [east,north,up], metres;
camera angles/optical RDF are not transformed. Missing numeric CSV values
become NaN; status and reason columns are retained using 1-based dictionaries.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
import shutil
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.io import loadmat, savemat

SIM = Path(__file__).resolve().parents[1]
CAMPAIGN = SIM / 'recordings/stereo_v1_1/paper1_v1_2_001'
ANALYSIS = CAMPAIGN / 'analysis_versions/analysis_9cfd7c6cd10b'
TEXT = set('calibration_run_id evaluation_run_id yaw_case data_scope method attitude_variant convergence_status evaluation_status scenario_id factor factor_value path_id baseline_data_scope calibration_status input_branch comparison_status_vs_main_y0 direction_vs_main_y0 family rig_group condition_kind condition_id rpy_calibration_status yaw_calibration_status rpy_evaluation_status yaw_evaluation_status rpy_failure_reason yaw_failure_reason comparison_status outcome rmse_direction p95_direction'.split())
DATASETS = ['calibration_metrics','evaluation_metrics','gps_yaw90_calibration_metrics','gps_yaw90_evaluation_metrics','sensitivity_evaluation_metrics','attitude_variant_comparisons']

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def cell(values):return np.asarray(values,dtype=object).reshape(-1,1)

def matlab_text(v):
    if isinstance(v,np.ndarray):return '' if not v.size else ''.join(map(str,v.ravel()))
    return str(v)

def write_table(path, rows, fields, *, source, expected=None):
    columns={k:[] for k in fields};dictionary={k:[] for k in fields if k in TEXT}
    lookup={k:{} for k in dictionary};missing=Counter();groups=defaultdict(list);n=0
    for row in rows:
        n+=1
        for key in fields:
            v=row[key]
            if key in dictionary:
                if v not in lookup[key]:
                    lookup[key][v]=len(dictionary[key])+1;dictionary[key].append(v)
                columns[key].append(lookup[key][v])
            else:
                if v is None or str(v).strip() in ('','None','null'):
                    v=float('nan');missing[key]+=1
                else:v=float(v)
                columns[key].append(v)
        if expected is not None and row['method'] in ('A_rtk_independent','B_rtk_joint','C_no_drone_rtk_joint') and row['attitude_variant'] in ('RPY_IMU','YAW_ONLY'):
            raw=row['position_3d_rmse_m']
            if raw not in ('','None','null',None):
                value=float(raw)
                if math.isfinite(value):groups[(row['method'],row['attitude_variant'],row['data_scope'])].append(value)
    encoded={k:np.array(columns.pop(k),dtype=np.uint32 if k in dictionary else np.float64).reshape(-1,1) for k in fields}
    meta={'column_order':cell(fields),'row_count':n,'analysis_id':'analysis_9cfd7c6cd10b',
          'source':source,'text_encoding':'uint32 codes are 1-based indexes into dictionary; empty strings are preserved',
          'missing_numeric':'NaN; zero and failure rows retained',
          'axis_contract':'world ENU [east,north,up], m; no coordinate transformation'}
    savemat(path,{'data':encoded,'dictionary':{k:cell(v) for k,v in dictionary.items()},'meta':meta},long_field_names=True,do_compression=True)
    back=loadmat(path,squeeze_me=True,struct_as_record=False)
    for key,a in encoded.items():
        b=np.asarray(getattr(back['data'],key)).reshape(-1)
        np.testing.assert_equal(b,a.ravel())
    for key,values in dictionary.items():
        loaded=np.atleast_1d(getattr(back['dictionary'],key)).ravel()
        assert [matlab_text(x) for x in loaded]==values,(path,key)
    compared=[]
    for e in expected or []:
        vals=groups[(e['method'],e['attitude_variant'],e['data_scope'])]
        assert len(vals)==e['metric_available_case_count'],(path,e,len(vals))
        mean=math.fsum(vals)/len(vals)
        assert math.isclose(mean,e['position_3d_rmse_mean_m'],rel_tol=1e-11,abs_tol=1e-11)
        compared.append({'method':e['method'],'variant':e['attitude_variant'],'scope':e['data_scope'],'n':len(vals),'rmse_mean_m':mean})
    return {'file':path.name,'row_count':n,'column_count':len(fields),'numeric_missing_counts':dict(missing),
            'roundtrip':'all encoded values and dictionaries matched', 'saved_summary_reconciliation':compared,'sha256':digest(path)}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output-dir',type=Path,default=SIM/'outputs/sweep-matlab')
    args=ap.parse_args();out=args.output_dir.resolve()
    if out.is_relative_to(CAMPAIGN.resolve()):raise ValueError('Export must be outside immutable campaign output.')
    if out.exists():raise FileExistsError(f'Choose a new output directory: {out}')
    stage=out.parent/('.'+out.name+'-building');(stage/'data').mkdir(parents=True,exist_ok=True)
    (stage/'provenance').mkdir(exist_ok=True)
    summary=json.loads((ANALYSIS/'analysis_summary.json').read_text())
    receipts=[];source_hashes={}
    for name in DATASETS:
        source=ANALYSIS/(name+'.csv');before=digest(source)
        family='existing_yaw' if name=='evaluation_metrics' else 'gps_yaw90' if name=='gps_yaw90_evaluation_metrics' else None
        with source.open(newline='') as f:
            reader=csv.DictReader(f)
            receipt=write_table(stage/'data'/(name+'.mat'),reader,reader.fieldnames,source=str(source.relative_to(SIM)),
                expected=summary['yaw_source_summaries'][family]['main_comparison_summary'] if family else None)
        assert digest(source)==before
        source_hashes[str(source.relative_to(SIM))]=before
        receipts.append(receipt)
        print(json.dumps({'dataset':name,'rows':receipt['row_count'],'roundtrip':'PASS'},ensure_ascii=False),flush=True)
    rows=[]
    for family,s in summary['yaw_source_summaries'].items():
        for row in s['main_comparison_summary']:rows.append({'family':family,**row})
    receipts.append(write_table(stage/'data/main_summary.mat',rows,list(rows[0]),source='analysis_summary.json'))
    refs={}
    for pid in ('P0','P1','P2','P3','P4','V0'):
        p=CAMPAIGN/f'source_evidence/reference_regeneration_v12_001/{pid}_reference.json'
        r=json.loads(p.read_text());samples=r['samples']
        refs[pid]={'time_science_s':np.array([x['t_science_s'] for x in samples]).reshape(-1,1),
                   'position_world_enu_m':np.array([x['position_world_enu_m'] for x in samples]),
                   'reference_duration_s':r['science_duration_s'],'reference_length_3d_m':r['length_3d_m']}
        source_hashes[str(p.relative_to(SIM))]=digest(p)
    savemat(stage/'data/reference_paths.mat',{'references':refs,'axis_contract':'world ENU [east,north,up], m; archived planned reference, not measured tracking'},long_field_names=True,do_compression=True)
    back=loadmat(stage/'data/reference_paths.mat',squeeze_me=True,struct_as_record=False)
    for pid in refs:np.testing.assert_equal(getattr(back['references'],pid).position_world_enu_m,refs[pid]['position_world_enu_m'])
    for name in ('analysis_summary.json','analysis_methodology.md','path_selection.json','sensitivity_summary.json','analysis_freeze.json'):
        src=ANALYSIS/name;shutil.copy2(src,stage/'provenance'/name);source_hashes[str(src.relative_to(SIM))]=digest(src)
    for p in (SIM/'scripts/matlab').iterdir():
        if p.is_file():shutil.copy2(p,stage/p.name)
    report={'status':'PASS','analysis_id':summary['analysis_id'],'mc_trials':100,'datasets':receipts,
            'reference_paths_roundtrip':'PASS; all 6 ENU reference arrays matched',
            'source_sha256':source_hashes,'matlab_execution':'NOT_RUN: MATLAB and Octave executables unavailable',
            'coordinate_contract':'ENU [east,north,up], metres, unchanged; no relabeling to NED or optical RDF',
            'runtime_notes':'MAT v5 compressed structs; 1-based text dictionaries decoded by load_sweep_data.m'}
    (stage/'export_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    stage.rename(out)
    archive=out.with_suffix('.zip')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for p in sorted(out.rglob('*')):
            if p.is_file():z.write(p,Path(out.name)/p.relative_to(out))
    print(json.dumps({'status':'PASS','output':str(out),'zip':str(archive),'zip_bytes':archive.stat().st_size}),flush=True)

if __name__=='__main__':main()
