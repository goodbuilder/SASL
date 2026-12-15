"""Immutable supplemental MC100/MC20 reporting; no fitting or source rewriting.

Position errors are ENU metres, conditional on finite/front-facing and GT-aligned
reconstructions. MC20 is the fixed 0,5,...,95 subset of the same MC100 results.
Angle modes are local Euler-parameter diagnostics, not geodesic orientation
precision: individual stage-minus-actual errors are shortest wrapped degrees;
common=(left+right)/2 and differential=left-right WITHOUT a second wrap.
"""
from __future__ import annotations

import csv
import ast
import hashlib
import inspect
import json
import math
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import tempfile
import sys

from campaigns.stereo_v1_1 import paper_reanalysis_statistics as stats

METHODS=('A_rtk_independent','B_rtk_joint','C_no_drone_rtk_joint')
VARIANTS=('RPY_IMU','YAW_ONLY')
MC100_IDS=tuple(range(100))
MC20_IDS=tuple(range(0,100,5))
TARGETS_M=(1.0,2.0,5.0,10.0)
MIN_VALID_FRACTION=0.99
AXES=('roll_optical_deg','pitch_correction_deg','yaw_heading_deg')
STAGES=('actual','initial','estimated','initial_error','estimated_error')
CASE_FIELDS=('calibration_run_id','evaluation_run_id','rig_group','path_id','repetition','trial_index','method','attitude_variant','yaw_case','calibration_scope','evaluation_scope')
ANGLE_KEYS=tuple(f'{stage}_{side}_{axis}' for stage in ('initial_error','estimated_error') for side in ('left','right') for axis in AXES)+tuple(f'{stage}_{mode}_yaw_deg' for stage in ('initial_error','estimated_error') for mode in ('common','differential'))
FIGURE_SOURCE_TABLES=('case_metrics.csv','group_summary.csv','flight_summary.csv','attitude_trace.csv','angle_summary.csv')
FIGURE_SOURCE_FIELDS=('source_table','source_table_sha256','source_row_number','source_row_identity_json',
                      'source_column','source_value','value_kind','coordinate_contract','value_unit')
POSITION_METRIC_METHOD='bbox-center stereo triangulation with fixed calibrated R_WC and camera ENU centers'
POSITION_TRUTH_SOURCE='world ENU vehicle_reference_link at pair midpoint; evaluator only'
POSITION_ERROR_DEFINITION='estimated minus truth; lateral=world east, forward=world north, vertical=world up'
ATTITUDE_ACTUAL_SOURCE='recorded Gazebo camera-link FLU pose converted to optical RDF to world ENU'
ATTITUDE_ANGLE_CONTRACT='phi optical-forward roll; theta elevation correction; psi clockwise North-to-East heading'
ATTITUDE_TRACE_SCHEMA='stereo_v1_1_attitude_trace_v1'
POSITION_AXIS_FIELDS={'lateral_east':'east','forward_north':'north','vertical_up':'up'}
ATTITUDE_SOURCE_CONTRACT={
 'camera_source_frame':'Gazebo camera-link FLU [x forward,y left,z up] to world ENU',
 'reported_attitude_frame':'optical RDF [right,down,forward] to world ENU',
 'conversion':'recorded camera-link FLU pose explicitly converted to optical RDF before angle reporting',
 'angle_fields':list(AXES),'unit':'deg',
 'angle_semantics':ATTITUDE_ANGLE_CONTRACT,
}
DEFINITIONS={
 'rmse_population':'finite run-level RMSE including unconverged fits; errors conditional on finite/front-facing, GT-aligned reconstructed pairs; no instantaneous-error pooling',
 'validity_population':'every planned case, calibration failure contributes zero; valid_position_estimate_count/both_detected_pair_count, zero if denominator zero',
 'attainment':'descriptive only: CONVERGED and valid/detected>=0.99 and finite RMSE<=target; denominator every planned case; never an input admission gate',
 'targets_m':list(TARGETS_M),'minimum_valid_reconstruction_fraction':MIN_VALID_FRACTION,
 'quantiles':'linear interpolation at (n-1)*p',
 'mc20':'fixed subset identifiers 0,5,...,95 from the same MC100 outputs; not additional trials',
 'experiment_units':'per path G0 has5 simulated flights and G1 has3; each has100MC draws (or20 fixed subset); pooled500/300MC cases are not independent flights; no MC-as-flight confidence interval',
 'group_means':'pooled finite case-RMSE mean and mean of available per-flight means are separate; finite-count imbalance can make them differ',
 'applicability':'fixed YOLO observations and simulated geometry/sensor model, same-repetition V0 science segment3D RMSE; not instantaneous2m assurance or physical-flight/operational success guarantee',
 'provenance_boundary':'parent protocol supplies the numerical model; new capture environment belongs to the raw frozen workbook/environment/runtime evidence; neither old-paper reproduction nor descent-limit-only causal attribution is claimed',
 'angle_individual':'stage-minus-actual shortest wrapped degrees; no missing-value zero fill',
 'angle_initial_kind':'initial statistics can include recorded requested-but-not-executed starts; per-camera initial_kind is preserved in attitude_trace.csv and is not evidence of an actual solver call',
 'angle_common':'(wrapped_left_error+wrapped_right_error)/2',
 'angle_differential':'wrapped_left_error-wrapped_right_error, no second wrap',
 'angle_limit':'local Euler-parameter diagnostic; branch cuts can yield common=0 with individual errors near +/-180; not global orientation precision',
 'coordinate_contract':'world ENU east,north,up metres at vehicle_reference_link; camera optical RDF; phi optical-forward roll, theta correction to nominal20deg elevation, psi clockwise North-to-East heading',
}


def sha(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as handle:
        for block in iter(lambda:handle.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()


def read(path):
    def reject(value):raise ValueError(f'nonfinite JSON constant: {value}')
    with Path(path).open(encoding='utf-8') as handle:return json.load(handle,parse_constant=reject)


def reporting_source_manifest():
    """Bound by the coordinator before opening V0 position-error outputs."""
    parent=Path(__file__).resolve().parent
    return {f'campaigns/stereo_v1_1/{name}':sha(path) for name,path in (
        ('raw39_primary_report.py',Path(__file__).resolve()),
        ('raw39_primary_report_workbook.mjs',parent/'raw39_primary_report_workbook.mjs'),
        ('paper_reanalysis_statistics.py',Path(stats.__file__).resolve()),
    )}


def _number(value,name):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
        raise ValueError(f'{name} must be finite numeric or explicit null')
    return float(value)


def _count(value,name):
    if isinstance(value,bool) or not isinstance(value,int) or value<0:raise ValueError(f'invalid {name}')
    return value


def _validate_coordinate_label_contracts(position,attitude,pixel_raster=None):
    """Fail closed on ambiguous axis names, frame swaps, and unit labels."""
    expected_position={
        'frame':'world ENU [east,north,up]',
        'reference':'vehicle_reference_link',
        'unit':'m',
        'error_sign':'estimated minus truth',
        'axis_fields':POSITION_AXIS_FIELDS,
        'rmse_source_field':'position_3d_rmse_m',
    }
    for key,value in expected_position.items():
        if position.get(key)!=value:raise ValueError(f'ambiguous or mislabelled position coordinate contract: {key}')
    for key,value in ATTITUDE_SOURCE_CONTRACT.items():
        if attitude.get(key)!=value:raise ValueError(f'ambiguous or mislabelled attitude coordinate contract: {key}')
    if pixel_raster is not None:
        expected_pixel={
            'frame':'original optical image pixels',
            'axes':{'u':'right','v':'down'},
            'raster_axes':{'image_width_px':'u columns','image_height_px':'v rows'},
            'unit':'px',
            'camera_identity':'left/right preserved',
        }
        for key,value in expected_pixel.items():
            if pixel_raster.get(key)!=value:raise ValueError(f'ambiguous or mislabelled pixel/raster coordinate contract: {key}')
    return True


def _validate_position_metric_contract(metrics):
    if (metrics.get('metric_method')!=POSITION_METRIC_METHOD
        or metrics.get('truth_source')!=POSITION_TRUTH_SOURCE
        or metrics.get('position_error_definition')!=POSITION_ERROR_DEFINITION):
        raise ValueError('position RMSE producer/schema coordinate contract mismatch')
    for name in ('axis_rmse_m','axis_bias_m'):
        axes=metrics.get(name)
        if not isinstance(axes,dict) or set(axes)!=set(POSITION_AXIS_FIELDS):
            raise ValueError(f'{name} axes must be explicitly labelled east, north and up')


def _validate_attitude_trace_contract(trace):
    if (not isinstance(trace,dict) or trace.get('schema_version')!=ATTITUDE_TRACE_SCHEMA
        or trace.get('actual_source')!=ATTITUDE_ACTUAL_SOURCE
        or trace.get('angle_contract')!=ATTITUDE_ANGLE_CONTRACT):
        raise ValueError('attitude trace producer/schema coordinate contract mismatch')
    cameras=trace.get('per_camera')
    if not isinstance(cameras,dict) or set(cameras)!= {'left','right'}:
        raise ValueError('attitude trace must preserve left/right camera identity')
    for side in ('left','right'):
        record=cameras[side]
        if not isinstance(record,dict):raise ValueError(f'invalid {side} attitude trace')
        for stage in STAGES:
            values=record.get(stage)
            if values is None:continue
            if not isinstance(values,dict) or set(values)!=set(AXES):
                raise ValueError(f'{side} {stage} attitude axes must be explicitly optical roll/pitch/yaw')
            for axis,value in values.items():
                if value is not None:_number(value,f'{side}_{stage}_{axis}')


def case_key(case):
    return '|'.join(str(case[key]) for key in CASE_FIELDS)


def _identity(case):
    if not isinstance(case,dict) or any(key not in case for key in CASE_FIELDS):raise ValueError('incomplete planned case')
    run=case['calibration_run_id']
    match=re.fullmatch(r'(G[01])-(P[0-4])-R(0[1-5])',run) if isinstance(run,str) else None
    if not match:raise ValueError('invalid calibration run identity')
    group,path,rep=match[1],match[2],int(match[3])
    _count(case['trial_index'],'trial_index');_count(case['repetition'],'repetition')
    if group=='G1' and (path not in ('P0','P4') or rep>3):raise ValueError('unsupported G1 planned case')
    if (case['rig_group']!=group or case['path_id']!=path or case['repetition']!=rep
        or case['evaluation_run_id']!=f'{group}-V0-R{rep:02d}'
        or case['method'] not in METHODS or case['attitude_variant'] not in VARIANTS
        or isinstance(case['trial_index'],bool) or case['trial_index'] not in MC100_IDS
        or case['yaw_case']!=('Y0' if group=='G0' else 'G1_PRIMARY_ZERO')
        or case['calibration_scope']!='matched_200' or case['evaluation_scope']!='all_science'):
        raise ValueError('planned case differs from primary scientific design')
    return group,path,case['method'],case['attitude_variant']


def _metrics(calibration,evaluation):
    if not isinstance(calibration.get('convergence_status'),str) or not calibration['convergence_status']:
        raise ValueError('missing calibration convergence status')
    if calibration.get('convergence_status')!=evaluation.get('calibration_status'):
        raise ValueError('calibration/evaluation convergence status mismatch')
    status=evaluation.get('evaluation_status');metrics=evaluation.get('metrics')
    converged=calibration.get('convergence_status')=='CONVERGED'
    attempted=calibration.get('solver_call_attempted');optimizer=calibration.get('optimizer_record_completed')
    if not isinstance(attempted,bool) or not isinstance(optimizer,bool) or (optimizer and not attempted) or (converged and not optimizer):
        raise ValueError('missing or inconsistent actual solver/optimizer execution flags')
    if metrics is None:
        if status!='NOT_EVALUATED_CALIBRATION_FAILED' or converged or calibration.get('estimated_R_WC') is not None:
            raise ValueError('unavailable metrics without a genuine unavailable calibration')
        return {'rmse':None,'validity':0.0,'valid_count':0,'detected_count':0,'evaluable_count':0,
                'not_evaluated':True,'converged':False,'actual_fit_attempted':attempted,'optimizer_record_completed':optimizer,
                'calibration_status':calibration['convergence_status'],'status':status}
    if not isinstance(metrics,dict) or status not in ('EVALUATED','NO_VALID_POSITION_ESTIMATES'):
        raise ValueError('unsupported evaluation metrics/status')
    _validate_position_metric_contract(metrics)
    if not attempted:raise ValueError('evaluated calibration without an actual solver call')
    detected=_count(metrics.get('both_detected_pair_count'),'both_detected_pair_count')
    valid=_count(metrics.get('valid_position_estimate_count'),'valid_position_estimate_count')
    # Current core counts valid error rows after GT alignment; explicit richer
    # producer metrics may separately expose the evaluable subset.
    evaluable=_count(metrics.get('error_evaluable_pair_count',valid),'error_evaluable_pair_count')
    if not 0<=evaluable<=valid<=detected or (status=='NO_VALID_POSITION_ESTIMATES')!=(valid==0):
        raise ValueError('inconsistent reconstruction/evaluable counts or status')
    fraction=valid/detected if detected else 0.0
    if 'valid_reconstruction_fraction' in metrics and not math.isclose(_number(metrics['valid_reconstruction_fraction'],'validity'),fraction,rel_tol=1e-12,abs_tol=1e-12):
        raise ValueError('invalid reconstruction fraction denominator')
    rmse=metrics.get('position_3d_rmse_m')
    if rmse is not None:
        rmse=_number(rmse,'RMSE')
        if rmse<0 or not evaluable:raise ValueError('RMSE requires nonnegative finite error and evaluable samples')
    elif evaluable:raise ValueError('missing RMSE for nonempty error population')
    return {'rmse':rmse,'validity':fraction,'valid_count':valid,'detected_count':detected,'evaluable_count':evaluable,
            'not_evaluated':False,'converged':converged,'actual_fit_attempted':attempted,'optimizer_record_completed':optimizer,
            'calibration_status':calibration['convergence_status'],'status':status}


def _wrapped(value):
    # Same atan2(sin,cos) convention as the current angle trace producer.
    rad=math.radians(value)
    return math.degrees(math.atan2(math.sin(rad),math.cos(rad)))


def angle_values(evaluation):
    trace=evaluation.get('attitude_trace') or {}
    _validate_attitude_trace_contract(trace)
    cameras=trace.get('per_camera') or {};values={};modes={key:None for key in ANGLE_KEYS}
    for side in ('left','right'):
        record=cameras.get(side) or {}
        values[f'{side}_initial_kind']=record.get('initial_kind')
        values[f'{side}_actual_camera_truth_sha256']=record.get('actual_camera_truth_sha256')
        for stage in STAGES:
            fields=record.get(stage) or {}
            for axis in AXES:
                value=fields.get(axis)
                if value is not None:value=_number(value,f'{side}_{stage}_{axis}')
                if stage.endswith('_error') and value is not None:
                    if not -180.0000000001<=value<=180.0000000001:raise ValueError('individual angle error is not shortest wrapped')
                    actual=(record.get('actual') or {}).get(axis)
                    estimate=(record.get(stage.removesuffix('_error')) or {}).get(axis)
                    if actual is not None and estimate is not None:
                        expected=_wrapped(_number(estimate,'stage angle')-_number(actual,'actual angle'))
                        if not math.isclose(_wrapped(value-expected),0.,abs_tol=1e-9):raise ValueError('stored angle error contradicts actual/stage trace')
                    modes[f'{stage}_{side}_{axis}']=value
                values[f'{side}_{stage}_{axis}']=value
    for stage in ('initial_error','estimated_error'):
        left=modes[f'{stage}_left_yaw_heading_deg'];right=modes[f'{stage}_right_yaw_heading_deg']
        if left is not None and right is not None:
            modes[f'{stage}_common_yaw_deg']=(left+right)/2
            modes[f'{stage}_differential_yaw_deg']=left-right
    values.update({key:value for key,value in modes.items() if '_common_' in key or '_differential_' in key})
    values['attitude_trace_record_kind']=trace.get('record_kind')
    return values,modes


class Accumulator:
    def __init__(self,key):
        self.key=key;self.n=0;self.converged=0;self.zero=0;self.unavailable=0
        self.attempted=0;self.optimizer_records=0
        self.rmse=[];self.validity=[];self.flights={};self.angles={name:[] for name in ANGLE_KEYS}
        self.flight_counts={}
        self.attainment={target:0 for target in TARGETS_M}

    def add(self,case,metrics,angles):
        self.n+=1;self.converged+=int(metrics['converged']);self.zero+=int(metrics['valid_count']==0)
        self.attempted+=int(metrics['actual_fit_attempted']);self.optimizer_records+=int(metrics['optimizer_record_completed'])
        self.unavailable+=int(metrics['not_evaluated']);self.validity.append(metrics['validity'])
        flight=self.flights.setdefault(case['repetition'],[])
        fc=self.flight_counts.setdefault(case['repetition'],{'planned_count':0,'converged_count':0,'actual_fit_attempted_count':0,'optimizer_record_completed_count':0,'validity_sum':0.,'attainment':{t:0 for t in TARGETS_M}})
        fc['planned_count']+=1;fc['converged_count']+=int(metrics['converged']);fc['validity_sum']+=metrics['validity']
        fc['actual_fit_attempted_count']+=int(metrics['actual_fit_attempted']);fc['optimizer_record_completed_count']+=int(metrics['optimizer_record_completed'])
        if metrics['rmse'] is not None:self.rmse.append(metrics['rmse']);flight.append(metrics['rmse'])
        for target in TARGETS_M:
            attained=int(metrics['converged'] and metrics['validity']>=MIN_VALID_FRACTION and metrics['rmse'] is not None and metrics['rmse']<=target)
            self.attainment[target]+=attained;fc['attainment'][target]+=attained
        for name,value in angles.items():
            if value is not None:self.angles[name].append(value)

    def finish(self):
        pop,group,path,method,variant=self.key
        distribution=stats._distribution(self.rmse);distribution.pop('rmse');distribution.pop('q95_absolute')
        flights=[]
        for rep,values in sorted(self.flights.items()):
            counts=self.flight_counts[rep];dist=stats._distribution(values)
            flights.append({'repetition':rep,'calibration_run_id':f'{group}-{path}-R{rep:02d}',
                'evaluation_run_id':f'{group}-V0-R{rep:02d}','planned_count':counts['planned_count'],
                'converged_count':counts['converged_count'],'finite_count':len(values),
                'result_record_count':counts['planned_count'],'actual_fit_attempted_count':counts['actual_fit_attempted_count'],'optimizer_record_completed_count':counts['optimizer_record_completed_count'],
                'rmse_sum_m':math.fsum(values),'mean_rmse_m':dist['mean'],'median_rmse_m':dist['median'],'q95_rmse_m':dist['q95'],
                'validity_sum':counts['validity_sum'],'mean_validity_fraction':counts['validity_sum']/counts['planned_count'],
                **{f'attained_{int(t)}m_count':n for t,n in counts['attainment'].items()},
                **{f'attained_{int(t)}m_fraction':n/counts['planned_count'] for t,n in counts['attainment'].items()}})
        means=[row['mean_rmse_m'] for row in flights if row['mean_rmse_m'] is not None]
        return {'population':pop,'rig_group':group,'path_id':path,'method':method,'attitude_variant':variant,
                'planned_count':self.n,'converged_count':self.converged,'convergence_fraction_all_planned':self.converged/self.n,
                'result_record_count':self.n,'actual_fit_attempted_count':self.attempted,'optimizer_record_completed_count':self.optimizer_records,
                'finite_rmse_count':len(self.rmse),'rmse_sum_m':math.fsum(self.rmse),'rmse_m':distribution,
                'zero_valid_count':self.zero,'not_evaluated_calibration_failed_count':self.unavailable,
                'validity_sum':math.fsum(self.validity),'mean_validity_failure_inclusive':statistics.fmean(self.validity),
                'target_attainment':[{'target_m':target,'count':count,'denominator':self.n,'fraction':count/self.n} for target,count in self.attainment.items()],
                'flight_means':flights,'finite_flight_mean_count':len(means),
                'planned_flight_count':len(flights),'mean_of_finite_flight_means_m':statistics.fmean(means) if means else None,
                'between_flight_mean_sample_sd_m':statistics.stdev(means) if len(means)>1 else None,
                'angle_errors_deg':{name:{**stats._distribution(values),'sum':math.fsum(values),'sum_squares':math.fsum(v*v for v in values)} for name,values in self.angles.items()}}


def summarize_records(records,expected_cases,on_record=None):
    """Streaming metadata/statistics only; never retain complete case payloads."""
    expected={};groups={};seen=set();mc_counts={'MC100':0,'MC20':0}
    for case in expected_cases:
        _identity(case);key=case_key(case)
        if key in expected:raise ValueError('duplicate planned case')
        expected[key]=case
    if not expected:raise ValueError('empty planned case list')
    for record in records:
        case=record['case'];group=_identity(case);key=case_key(case)
        if key not in expected or key in seen:raise ValueError('unexpected or duplicate completed case')
        if any(case[name]!=expected[key][name] for name in CASE_FIELDS):raise ValueError('completed case identity mismatch')
        metrics=_metrics(record['calibration'],record['evaluation']);angles,modes=angle_values(record['evaluation'])
        seen.add(key)
        populations=('MC100','MC20') if case['trial_index'] in MC20_IDS else ('MC100',)
        for population in populations:
            group_key=(population,*group)
            groups.setdefault(group_key,Accumulator(group_key)).add(case,metrics,modes);mc_counts[population]+=1
        if on_record:on_record(case,metrics,angles,record.get('source',{}))
    if seen!=set(expected):raise ValueError(f'missing {len(set(expected)-seen)} planned case records')
    return {'schema_version':'raw39_supplemental_primary_statistics_v1','purpose':'supplemental_validation_only',
            'replace_paper_primary_results':False,'case_counts':mc_counts,'groups':[groups[key].finish() for key in sorted(groups)],
            'definitions':DEFINITIONS,'finite_rmse_includes_unconverged':True,'global_orientation_precision_claim':False}


def _relative(root,name):
    if not isinstance(name,str) or Path(name).is_absolute():raise ValueError('result path must be relative')
    path=(root/name).resolve()
    if not path.is_relative_to(root) or not path.is_file():raise ValueError('result missing or outside primary root')
    return path


def iter_bundle_records(primary,contract,source_rows):
    batches=read(primary/'calibration_run_index.json')['batches'];seen_batches=set()
    frozen_calibration=read(primary/'calibration_freeze_manifest.json')
    by_batch={}
    for case in contract['cases']:by_batch.setdefault((case['calibration_run_id'],case['trial_index']),{})[(case['method'],case['attitude_variant'])]=case
    freeze_sha=sha(primary/'analysis_freeze.json')
    for batch in batches:
        key=(batch['run_id'],batch['trial_index'])
        if key in seen_batches or key not in by_batch:raise ValueError('duplicate or unexpected calibration batch')
        seen_batches.add(key);directory=_relative(primary,batch['case_directory']+'/calibration_results.json').parent
        if str((directory/'calibration_checksums.json').relative_to(primary)) not in frozen_calibration:
            raise ValueError('indexed batch is absent from frozen calibration manifest')
        paths={kind:directory/f'{kind}_results.json' for kind in ('calibration','evaluation')}
        bundles={kind:read(path) for kind,path in paths.items()};hashes={kind:sha(path) for kind,path in paths.items()}
        if hashes['calibration']!=batch['calibration_results_sha256']:raise ValueError('frozen calibration bundle changed')
        for filename in ('calibration_checksums.json','evaluation_checksums.json'):
            receipt=read(directory/filename)
            for name,digest in receipt.items():
                if sha(_relative(primary,str((directory/name).relative_to(primary))))!=digest:raise ValueError('case checksum mismatch')
        if bundles['evaluation'].get('freeze_sha256')!=freeze_sha or bundles['evaluation'].get('evaluation_pair_scope')!='all_science':
            raise ValueError('evaluation freeze or all-science policy mismatch')
        for kind,path in paths.items():source_rows.append({'path_from_primary':str(path.relative_to(primary)),'sha256':hashes[kind],'kind':kind})
        maps={kind:{(row['method'],row['attitude_variant']):row for row in payload['results']} for kind,payload in bundles.items()}
        expected=by_batch[key]
        if any(len(payload['results'])!=6 or set(maps[kind])!=set(expected) for kind,payload in bundles.items()):raise ValueError('result method/variant census changed')
        for identity,case in expected.items():
            calibration,evaluation=maps['calibration'][identity],maps['evaluation'][identity]
            for payload in bundles.values():
                if payload.get('trial_index')!=case['trial_index'] or payload.get('yaw_case')!=case['yaw_case'] or payload.get('data_scope')!=case['calibration_scope']:
                    raise ValueError('bundle identity differs from frozen case')
            if bundles['calibration'].get('source_run_id')!=case['calibration_run_id'] or bundles['evaluation'].get('calibration_run_id')!=case['calibration_run_id'] or bundles['evaluation'].get('evaluation_run_id')!=case['evaluation_run_id']:
                raise ValueError('bundle run/V0 identity mismatch')
            for row in (calibration,evaluation):
                if row.get('calibration_run_id') not in (None,case['calibration_run_id']) or row.get('mc_seed') not in (None,case['trial_index']):raise ValueError('method result run/MC identity mismatch')
            if evaluation.get('evaluation_run_id')!=case['evaluation_run_id']:raise ValueError('method result evaluated a different V0')
            yield {'case':case,'calibration':calibration,'evaluation':evaluation,'source':{
                'calibration_path':str(paths['calibration'].relative_to(primary)),'calibration_sha256':hashes['calibration'],
                'evaluation_path':str(paths['evaluation'].relative_to(primary)),'evaluation_sha256':hashes['evaluation']}}
    if seen_batches!=set(by_batch):raise ValueError('missing planned batch')


def _write(path,content):
    path=Path(path)
    if path.exists():
        if path.read_bytes()!=content:raise FileExistsError(f'immutable reporting output differs: {path}')
        return
    with path.open('xb') as handle:handle.write(content);handle.flush();os.fsync(handle.fileno())


def _json(path,value):_write(path,(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())


def _csv(path,rows,fields):
    with Path(path).open('x',newline='',encoding='utf-8-sig') as handle:
        writer=csv.DictWriter(handle,fieldnames=fields);writer.writeheader();writer.writerows(rows)


def _report_table(path):
    with Path(path).open(newline='',encoding='utf-8-sig') as handle:
        reader=csv.DictReader(handle)
        if not reader.fieldnames or len(reader.fieldnames)!=len(set(reader.fieldnames)):
            raise ValueError(f'report table has missing or duplicate columns: {path.name}')
        rows=list(reader)
        return reader.fieldnames,rows


def _figure_identity_fields(table,fields):
    candidates={
        'case_metrics.csv':(*CASE_FIELDS,'case_key'),
        'group_summary.csv':('population','rig_group','path_id','method','attitude_variant'),
        'flight_summary.csv':('population','rig_group','path_id','method','attitude_variant','repetition','calibration_run_id','evaluation_run_id'),
        'attitude_trace.csv':(*CASE_FIELDS,'case_key'),
        'angle_summary.csv':('population','rig_group','path_id','method','attitude_variant','angle_metric'),
    }[table]
    return tuple(name for name in candidates if name in fields)


def _position_source_value(table,column):
    if table=='case_metrics.csv':return column=='rmse_m'
    if table in ('group_summary.csv','flight_summary.csv'):
        return (column.endswith('_m') and ('rmse' in column or column in
            ('mean_of_finite_flight_means_m','between_flight_mean_sample_sd_m')))
    return False


def _pixel_source_value(column):
    return (column in ('bbox_xyxy_px','bbox_center_uv_px','left_uv_px','right_uv_px',
                       'image_width_px','image_height_px')
            or column.endswith(('_bbox_xyxy_px','_uv_px')))


def _source_value_labels(table,row,column):
    if _position_source_value(table,column):
        return ('position_rmse_or_distribution','world ENU [east,north,up] at vehicle_reference_link; 3D position-error magnitude','m')
    if table=='attitude_trace.csv' and re.fullmatch(
            r'(left|right)_(actual|initial|estimated|initial_error|estimated_error)_(roll_optical_deg|pitch_correction_deg|yaw_heading_deg)',column):
        return ('optical_attitude_angle','camera-link FLU explicitly converted to optical RDF; reported angle parameter','deg')
    if table=='angle_summary.csv' and column=='angle_metric':
        if row.get('angle_metric') not in ANGLE_KEYS:raise ValueError('angle_summary contains an unknown attitude axis label')
        return ('optical_attitude_angle_label','camera-link FLU explicitly converted to optical RDF; reported angle parameter','deg')
    if table=='angle_summary.csv' and row.get('angle_metric') in ANGLE_KEYS and column in ('count','mean','median','q95','min','max','rmse','sum','sum_squares'):
        unit='deg^2' if column=='sum_squares' else ('count' if column=='count' else 'deg')
        return ('optical_attitude_angle_statistic','camera-link FLU explicitly converted to optical RDF; reported angle parameter',unit)
    if _pixel_source_value(column):
        raise ValueError(f'pixel/raster field lacks an explicit per-table coordinate contract: {table}.{column}')
    return ('source_value','not a coordinate-valued field','')


def write_figure_source_data(report_dir,destination):
    """Write exact source cells as a long-form index; no values are recomputed."""
    report_dir=Path(report_dir);destination=Path(destination)
    rows=[];inventory={}
    for table in FIGURE_SOURCE_TABLES:
        path=report_dir/table
        if not path.is_file():raise ValueError(f'figure source table is missing: {table}')
        fields,source_rows=_report_table(path);digest=sha(path)
        identity_fields=_figure_identity_fields(table,fields)
        if not identity_fields:raise ValueError(f'figure source table has no recognized row identity: {table}')
        inventory[table]={'sha256':digest,'row_count':len(source_rows),'fields':fields}
        for row_number,source_row in enumerate(source_rows,1):
            identity=json.dumps({name:source_row[name] for name in identity_fields},ensure_ascii=False,
                                sort_keys=True,separators=(',',':'))
            for column in fields:
                kind,coordinate_contract,unit=_source_value_labels(table,source_row,column)
                rows.append({'source_table':table,'source_table_sha256':digest,'source_row_number':row_number,
                    'source_row_identity_json':identity,'source_column':column,'source_value':source_row[column],
                    'value_kind':kind,'coordinate_contract':coordinate_contract,'value_unit':unit})
    _csv(destination,rows,FIGURE_SOURCE_FIELDS)
    return inventory


def _read_relative(root,name):
    if not isinstance(name,str) or Path(name).is_absolute():raise ValueError('contract source path must be relative')
    path=(Path(root)/name).resolve()
    if not path.is_relative_to(Path(root).resolve()) or not path.is_file():raise ValueError('contract source missing or outside output root')
    return path


def _require_source_fragments(path,fragments,label):
    text=Path(path).read_text(encoding='utf-8')
    missing=[fragment for fragment in fragments if fragment not in text]
    if missing:raise ValueError(f'{label} producer/schema coordinate contract changed: {missing[0]}')


def _coordinate_producer_evidence(primary,contract,table_inventory):
    """Check the frozen evaluator, attitude, pixel schema and their producers."""
    campaign=Path(stats.__file__).resolve().parent
    algorithm=contract.get('algorithm_sha256',{})
    analysis_source=_frozen_source_file('analyze_campaign.py',algorithm.get('analyze_campaign.py'))
    bag_index=_frozen_source_file('bag_index.py',algorithm.get('bag_index.py'))
    _require_source_fragments(analysis_source,(
        '"truth_source": "world ENU vehicle_reference_link at pair midpoint; evaluator only"',
        '"position_error_definition": "estimated minus truth; lateral=world east, forward=world north, vertical=world up"',
        'axis_names = {"lateral_east": 0, "forward_north": 1, "vertical_up": 2}',
        '"position_3d_rmse_m": rmse',
        '"position_frame": "gazebo_world_enu:east,north,up_m"',
        '"orientation_frame": "optical_rdf:right,down,forward_to_world_enu"',
        '"source_orientation_frame": "gazebo_camera_link_flu:x_forward,y_left,z_up_to_world_enu"',
        '"actual_source": "recorded Gazebo camera-link FLU pose converted to optical RDF to world ENU"',
        '"angle_contract": "phi optical-forward roll; theta elevation correction; psi clockwise North-to-East heading"',
        'ATTITUDE_TRACE_COMPONENTS = ("roll_optical_deg", "pitch_correction_deg", "yaw_heading_deg")',
    ),'frozen analyze_campaign.py')
    _require_source_fragments(bag_index,(
        '"axis_contract": "opencv_optical_rdf:right,down,forward; K row-major pixels"',
    ),'frozen bag_index.py')

    output_root=Path(primary).resolve().parent
    protocol_path=_read_relative(output_root,contract.get('protocol_path_from_output_root'))
    if sha(protocol_path)!=contract.get('protocol_sha256'):raise ValueError('pixel/raster parent schema hash mismatch')
    protocol=read(protocol_path)
    required=set(protocol.get('required_observation_fields',[]))
    pixel_schema_fields={'bbox_xyxy_px','bbox_center_uv_px','image_width_px','image_height_px'}
    if not pixel_schema_fields<=required:raise ValueError('pixel/raster observation schema fields are incomplete')

    freeze_path=output_root/'replay_input_freeze.json'
    if not freeze_path.is_file() or sha(freeze_path)!=contract.get('input_freeze_sha256'):
        raise ValueError('replay input freeze identity mismatch during pixel/raster QA')
    freeze=read(freeze_path)
    postprocessor=campaign/'postprocess_detections.py'
    if sha(postprocessor)!=freeze.get('postprocessor_sha256'):
        raise ValueError('pixel/raster postprocessor differs from the replay input freeze')
    _require_source_fragments(postprocessor,(
        '"bbox_xyxy_px": None','"bbox_center_uv_px": None',
        '"image_width_px": int(image.width)','"image_height_px": int(image.height)',
        'xyxy = unletterbox_xyxy(box, transform)',
        'result["bbox_center_uv_px"] = [(xyxy[0] + xyxy[2]) / 2, (xyxy[1] + xyxy[3]) / 2]',
    ),'frozen postprocess_detections.py')

    # The final figure-source tables intentionally contain metrics/angles only;
    # pixel/raster source labels are emitted only if a future selected source
    # table actually carries those values and a matching explicit contract.
    present_pixel_fields=sorted({field for table in table_inventory.values() for field in table['fields']
                                 if _pixel_source_value(field)})
    if present_pixel_fields:
        raise ValueError('pixel/raster labels are not yet specified for the selected figure source tables')
    return {
        'position_rmse':{'producer':'campaigns/stereo_v1_1/analyze_campaign.py::_evaluate_pose',
            'producer_metric_method':POSITION_METRIC_METHOD,'producer_truth_source':POSITION_TRUTH_SOURCE,
            'producer_error_definition':POSITION_ERROR_DEFINITION,'frame':'world ENU [east,north,up]',
            'reference':'vehicle_reference_link','unit':'m','rmse_source_field':'position_3d_rmse_m',
            'quantity':'3D RMSE of estimated-minus-truth position error magnitude',
            'axis_rmse_field_mapping':POSITION_AXIS_FIELDS},
        'attitude':{'producer':'campaigns/stereo_v1_1/analyze_campaign.py::_attitude_trace',
            **ATTITUDE_SOURCE_CONTRACT,'source_quaternion_frame':'camera-link FLU to world ENU',
            'reported_rotation_frame':'optical RDF to world ENU'},
        'pixel_raster':{'status':'NOT_PRESENT_IN_FIGURE_SOURCE_TABLES','present_fields':present_pixel_fields,
            'input_schema_fields':sorted(pixel_schema_fields),
            'schema_contract':'the frozen protocol requires original bbox xyxy/center uv and image width/height pixels; frozen postprocessor restores original image coordinates and computes uv from xyxy',
            'display_label_contract_when_values_are_present':None},
        'producer_source_sha256':{
            'campaigns/stereo_v1_1/analyze_campaign.py':sha(analysis_source),
            'campaigns/stereo_v1_1/bag_index.py':sha(bag_index),
            'campaigns/stereo_v1_1/postprocess_detections.py':sha(postprocessor),
            'protocol_schema':sha(protocol_path),
            'replay_input_freeze':sha(freeze_path)},
    }


def write_coordinate_label_qa(primary,contract,table_inventory,figure_source_path,qa_path):
    contracts=_coordinate_producer_evidence(primary,contract,table_inventory)
    position={'frame':contracts['position_rmse']['frame'],'reference':contracts['position_rmse']['reference'],
        'unit':contracts['position_rmse']['unit'],'error_sign':'estimated minus truth',
        'axis_fields':POSITION_AXIS_FIELDS,'rmse_source_field':contracts['position_rmse']['rmse_source_field']}
    attitude={key:contracts['attitude'][key] for key in ATTITUDE_SOURCE_CONTRACT}
    _validate_coordinate_label_contracts(position,attitude)
    evidence={'case_metrics_fields':table_inventory['case_metrics.csv']['fields'],
        'attitude_trace_fields':table_inventory['attitude_trace.csv']['fields'],
        'angle_summary_fields':table_inventory['angle_summary.csv']['fields']}
    expected_angle_columns={f'{side}_{stage}_{axis}' for side in ('left','right') for stage in STAGES for axis in AXES}
    if not expected_angle_columns<=set(evidence['attitude_trace_fields']):
        raise ValueError('attitude_trace.csv does not expose the declared optical angle axes')
    if not {'rmse_m','valid_count','detected_count','evaluable_count'}<=set(evidence['case_metrics_fields']):
        raise ValueError('case_metrics.csv does not expose its position RMSE and population fields')
    if 'angle_metric' not in evidence['angle_summary_fields']:
        raise ValueError('angle_summary.csv has no explicit source angle identity')
    payload={'schema_version':'raw39_coordinate_label_qa_v1','status':'PASS_SOURCE_SCHEMA_CHECKS',
        'source_contracts':contracts,'report_source_tables':table_inventory,
        'figure_source_data_sha256':sha(figure_source_path),
        'checks':[
            {'name':'world_position_rmse','status':'PASS','checked':'frozen evaluator declarations, per-case producer metadata, source table field and ENU axis labels'},
            {'name':'optical_attitude','status':'PASS','checked':'frozen FLU-to-optical-RDF trace declarations, per-case trace schema, angle field names and degree units'},
            {'name':'pixel_raster','status':'NOT_PRESENT_IN_FIGURE_SOURCE_TABLES','checked':'frozen parent schema, camera-info axis contract and postprocessor output schema; no pixel/raster values or labels were exported'},
        ],
        'document_axis_caption_review':{'status':'NOT_RUN','scope':'revised manuscript DOCX rendered figure axes/captions and figure-to-source-table mapping','note':'source-table checks do not establish final document label correctness'},
    }
    _json(qa_path,payload)
    return payload


def output_hash_manifest(directory):
    directory=Path(directory)
    return {str(path.relative_to(directory)):sha(path) for path in sorted(directory.rglob('*'))
            if path.is_file() and path.name!='report_complete.json'}


def _bound_reporting(primary,contract_path,contract):
    if contract.get('schema_version')!='raw39_supplemental_primary_contract_v1' or contract.get('purpose')!='supplemental_validation_only' or contract.get('replace_paper_primary_results') is not False or contract.get('development_benchmark_only'):
        raise ValueError('report requires the formal supplemental disposition')
    if contract.get('mc_identifiers')!=list(MC100_IDS) or contract.get('manuscript_mc20_identifiers')!=list(MC20_IDS) or len(contract.get('cases',[]))!=18600:
        raise ValueError('report census differs from frozen MC100/MC20 design')
    definitions=contract.get('fixed_reporting_definitions',{})
    if (definitions.get('targets_m')!=list(TARGETS_M)
        or definitions.get('target_attainment')!='CONVERGED AND valid/detected>=0.99 AND finite case 3D RMSE<=target'
        or definitions.get('target_attainment_denominator')!='all planned cases'
        or definitions.get('common_yaw_error')!='(wrapped_left_error+wrapped_right_error)/2'
        or definitions.get('differential_yaw_error')!='wrapped_left_error-wrapped_right_error; no second wrap'
        or definitions.get('quantiles')!='linear interpolation at (n-1)*p'):
        raise ValueError('frozen reporting metric definitions changed')
    admission=read(primary/'evaluation_reporting_admission.json');freeze=read(primary/'analysis_freeze.json')
    if freeze.get('status')!='FROZEN_BEFORE_V0_POSITION_EVALUATION' or freeze.get('analysis_id')!=contract.get('analysis_id'):
        raise ValueError('formal calibration freeze identity/status mismatch')
    if freeze.get('algorithm_sha256')!=contract.get('algorithm_sha256'):raise ValueError('fitted numerical source identity differs from contract')
    for name,digest in contract.get('algorithm_sha256',{}).items():_frozen_source_file(name,digest)
    if (admission.get('reporting_source_sha256')!=reporting_source_manifest()
        or admission.get('analysis_contract_sha256')!=sha(contract_path)
        or admission.get('analysis_freeze_sha256')!=sha(primary/'analysis_freeze.json')
        or admission.get('v0_position_errors_read_before_reporting_admission') is not False
        or admission.get('fixed_reporting_definitions')!=definitions
        or freeze.get('analysis_contract_sha256')!=sha(contract_path)):
        raise ValueError('reporting code/contract was not bound before V0 evaluation')
    frozen_path=primary/'calibration_freeze_manifest.json'
    if sha(frozen_path)!=freeze.get('calibration_freeze_manifest_sha256'):
        raise ValueError('frozen calibration manifest changed')
    frozen=read(frozen_path)
    if len(frozen)!=3100:raise ValueError('frozen calibration batch census changed')
    for name,digest in frozen.items():
        if sha(_relative(primary,name))!=digest:raise ValueError('frozen calibration checksum receipt changed')
    if sha(primary/'calibration_input_admission.json')!=freeze.get('calibration_input_admission_sha256'):
        raise ValueError('calibration input admission changed')
    complete=read(primary/'evaluation_complete.json')
    if (complete.get('evaluation_case_count')!=18600 or complete.get('analysis_freeze_sha256')!=sha(primary/'analysis_freeze.json')
        or complete.get('analysis_id')!=contract.get('analysis_id') or complete.get('v0_recalibration_performed') is not False):
        raise ValueError('formal V0 evaluation is incomplete')


def _frozen_source_file(name,digest):
    if not isinstance(name,str) or Path(name).name!=name:raise ValueError('numerical source names must be flat local module filenames')
    candidates=(Path(__file__).resolve().parent/name,Path(stats.__file__).resolve().parent/name)
    for path in candidates:
        if path.is_file() and sha(path)==digest:return path
    raise ValueError(f'frozen numerical source is unavailable or changed: {name}')


def _workbook(primary,report_dir,payload):
    cache=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node'
    node=Path(os.environ.get('RAW39_REPORT_NODE',str(cache/'bin/node')))
    modules=Path(os.environ.get('RAW39_REPORT_NODE_MODULES',str(cache/'node_modules')))
    if not node.is_file() or not (modules/'@oai/artifact-tool').is_dir():raise RuntimeError('bundled artifact-tool/Node unavailable; set machine-local RAW39_REPORT_NODE and RAW39_REPORT_NODE_MODULES')
    with tempfile.TemporaryDirectory(prefix='raw39-report-') as temporary:
        work=Path(temporary);(work/'node_modules').symlink_to(modules,target_is_directory=True)
        builder=work/'builder.mjs';shutil.copy2(Path(__file__).with_name('raw39_primary_report_workbook.mjs'),builder)
        data=work/'report_input.json';data.write_text(json.dumps(payload,ensure_ascii=False,allow_nan=False))
        # Artifact accounting is an authoring host integration, not a numerical dependency.
        markers=sorted((Path.home()/'.codex/plugins/cache/openai-primary-runtime/spreadsheets').glob('*/skills/spreadsheets/container_tools/mark_artifact_operation_started.mjs'))
        if markers:subprocess.run([str(node),str(markers[-1]),'--operation-kind','create','--expected-output-count','1','--output-format','xlsx'],check=True)
        subprocess.run([str(node),str(builder),str(data),str(report_dir)],check=True,cwd=work)


def report(primary_dir,contract_path):
    primary=Path(primary_dir).resolve();contract_path=Path(contract_path).resolve();contract=read(contract_path)
    output=primary.parent
    if primary.name!='primary' or not contract_path.is_relative_to(output):raise ValueError('report/contract must belong to the separate primary output root')
    raw=(output/contract['input_root_from_output_root']).resolve()
    if output==raw or output.is_relative_to(raw) or raw.is_relative_to(output):raise ValueError('report output must not overlap immutable raw source')
    _bound_reporting(primary,contract_path,contract)
    destination=primary/'report'
    if (destination/'report_complete.json').is_file():
        complete=read(destination/'report_complete.json')
        if complete.get('analysis_contract_sha256')!=sha(contract_path) or complete.get('reporting_source_sha256')!=reporting_source_manifest():raise ValueError('stored report identity changed')
        for name,digest in complete['output_sha256'].items():
            if sha(_relative(destination,name))!=digest:raise ValueError('stored report changed')
        for source in read(destination/'case_source_manifest.json')['sources']:
            if sha(_relative(primary,source['path_from_primary']))!=source['sha256']:raise ValueError('reported source bundle changed')
        return read(destination/'primary_summary.json')
    if destination.exists() and any(destination.iterdir()):raise FileExistsError('incomplete report directory exists; preserve it for audit before rebuilding')
    destination.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.report-build-',dir=primary) as temporary:
        out=Path(temporary);source_rows=[]
        case_fields=[*CASE_FIELDS,'case_key','convergence_status','actual_fit_attempted','optimizer_record_completed','evaluation_status','rmse_m','valid_count','detected_count','evaluable_count','valid_reconstruction_fraction','finite_rmse','calibration_path','calibration_sha256','evaluation_path','evaluation_sha256']
        angle_fields=[*CASE_FIELDS,'case_key',*[f'{side}_{stage}_{axis}' for side in ('left','right') for stage in STAGES for axis in AXES],*[f'{side}_{name}' for side in ('left','right') for name in ('initial_kind','actual_camera_truth_sha256')],*[key for key in ANGLE_KEYS if '_common_' in key or '_differential_' in key],'attitude_trace_record_kind']
        with (out/'case_metrics.csv').open('x',newline='',encoding='utf-8-sig') as case_handle,(out/'attitude_trace.csv').open('x',newline='',encoding='utf-8-sig') as angle_handle:
            cw=csv.DictWriter(case_handle,fieldnames=case_fields);aw=csv.DictWriter(angle_handle,fieldnames=list(dict.fromkeys(angle_fields)));cw.writeheader();aw.writeheader()
            def row(case,metrics,angles,source):
                base={name:case[name] for name in CASE_FIELDS};base['case_key']=case_key(case)
                cw.writerow({**base,'convergence_status':metrics['calibration_status'],'evaluation_status':metrics['status'],
                    'actual_fit_attempted':metrics['actual_fit_attempted'],'optimizer_record_completed':metrics['optimizer_record_completed'],
                    'rmse_m':metrics['rmse'],'valid_count':metrics['valid_count'],'detected_count':metrics['detected_count'],'evaluable_count':metrics['evaluable_count'],
                    'valid_reconstruction_fraction':metrics['validity'],'finite_rmse':metrics['rmse'] is not None,**source})
                aw.writerow({**base,**angles})
            summary=summarize_records(iter_bundle_records(primary,contract,source_rows),contract['cases'],row)
        if summary['case_counts']!={'MC100':18600,'MC20':3720}:raise ValueError('completed reporting populations differ from frozen census')
        summary.update(analysis_id=contract['analysis_id'],analysis_contract_sha256=sha(contract_path),analysis_freeze_sha256=sha(primary/'analysis_freeze.json'),reporting_source_sha256=reporting_source_manifest(),frozen_reporting_definitions=contract['fixed_reporting_definitions'],
            numerical_model_provenance={'protocol_sha256':contract.get('protocol_sha256'),'audited_method_specification':contract.get('audited_method_specification')},
            new_capture_provenance={'workbook_sha256':contract.get('workbook_sha256'),'replay_input_freeze_sha256':contract.get('input_freeze_sha256'),'environment_identity_source':'new raw frozen workbook/environment_report/dataset runtime evidence, not the legacy protocol environment'})
        _json(out/'primary_summary.json',summary);_json(out/'case_source_manifest.json',{'sources':source_rows})
        simple=[];angles=[];flights=[]
        for group in summary['groups']:
            keys={key:group[key] for key in ('population','rig_group','path_id','method','attitude_variant')}
            simple.append({**keys,**{key:group[key] for key in ('planned_count','converged_count','convergence_fraction_all_planned','finite_rmse_count','zero_valid_count','not_evaluated_calibration_failed_count','mean_validity_failure_inclusive','between_flight_mean_sample_sd_m')},
                'result_record_count':group['result_record_count'],'actual_fit_attempted_count':group['actual_fit_attempted_count'],'optimizer_record_completed_count':group['optimizer_record_completed_count'],
                'planned_flight_count':group['planned_flight_count'],'finite_flight_mean_count':group['finite_flight_mean_count'],
                'mean_of_finite_flight_means_m':group['mean_of_finite_flight_means_m'],
                **{f'rmse_{key}_m':group['rmse_m'][key] for key in ('mean','median','q05','q95','min','max')},
                **{f'attained_{int(row["target_m"])}m_count':row['count'] for row in group['target_attainment']},
                **{f'attained_{int(row["target_m"])}m_fraction':row['fraction'] for row in group['target_attainment']}})
            for name,dist in group['angle_errors_deg'].items():angles.append({**keys,'angle_metric':name,**dist})
            for flight in group['flight_means']:flights.append({**keys,**flight})
        _csv(out/'group_summary.csv',simple,list(simple[0]));_csv(out/'angle_summary.csv',angles,list(angles[0]));_csv(out/'flight_summary.csv',flights,list(flights[0]))
        table_inventory=write_figure_source_data(out,out/'figure_source_data.csv')
        write_coordinate_label_qa(primary,contract,table_inventory,out/'figure_source_data.csv',out/'coordinate_label_qa.json')
        provenance={'analysis_id':contract['analysis_id'],'analysis_contract_sha256':sha(contract_path),'analysis_freeze_sha256':sha(primary/'analysis_freeze.json'),
                    'protocol_sha256':contract.get('protocol_sha256'),'workbook_sha256':contract.get('workbook_sha256'),'replay_input_freeze_sha256':contract.get('input_freeze_sha256'),
                    'numerical_algorithm_sha256':contract.get('algorithm_sha256',{}),'reporting_python_version':sys.version,
                    'reporting_source_sha256':reporting_source_manifest(),'source_manifest_sha256':sha(out/'case_source_manifest.json'),
                    'case_metrics_csv_sha256':sha(out/'case_metrics.csv'),'attitude_trace_csv_sha256':sha(out/'attitude_trace.csv')}
        payload={'summary':summary,'provenance':provenance,'formula_source':{'distribution':{'file':'campaigns/stereo_v1_1/paper_reanalysis_statistics.py','symbol':'_distribution','line':inspect.getsourcelines(stats._distribution)[1]},
                 **{name:{'file':'campaigns/stereo_v1_1/raw39_primary_report.py','symbol':symbol,'line':inspect.getsourcelines(function)[1]}
                    for name,symbol,function in [('aggregation','Accumulator.finish',Accumulator.finish),('attainment','Accumulator.add',Accumulator.add),('angles','angle_values',angle_values),('metrics','_metrics',_metrics)]}}}
        numerical_source=_frozen_source_file('analyze_campaign.py',contract['algorithm_sha256']['analyze_campaign.py'])
        tree=ast.parse(numerical_source.read_text())
        payload['formula_source']['evaluation']={'file':'campaigns/stereo_v1_1/analyze_campaign.py','symbol':'_evaluate_pose',
            'line':next(node.lineno for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=='_evaluate_pose')}
        _workbook(primary,out,payload)
        workbook_qa=read(out/'workbook_qa.json')
        if workbook_qa.get('status')!='PASS' or workbook_qa.get('workbook_sha256')!=sha(out/'supplemental_primary_report.xlsx'):
            raise ValueError('workbook verification receipt is missing or changed')
        outputs=output_hash_manifest(out)
        _json(out/'report_complete.json',{'schema_version':'raw39_supplemental_report_receipt_v1','analysis_id':contract['analysis_id'],
             'analysis_contract_sha256':sha(contract_path),'reporting_source_sha256':reporting_source_manifest(),'output_sha256':outputs,
             'case_counts':summary['case_counts'],'raw_mutated':False,'replace_paper_primary_results':False})
        files=[path for path in sorted(out.rglob('*')) if path.is_file() and path.name!='report_complete.json']
        files.append(out/'report_complete.json')  # Publish completion only after every artifact.
        for path in files:
            if path.is_file():
                target=destination/path.relative_to(out);target.parent.mkdir(parents=True,exist_ok=True);os.link(path,target)
    return summary
