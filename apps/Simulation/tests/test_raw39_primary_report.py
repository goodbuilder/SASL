"""Independent scalar reporting fixtures; no sensor generation, fit or V0 read."""
from copy import deepcopy
import importlib.util
import json
import math
import hashlib
from pathlib import Path
import sys

import pytest

HERE=Path(__file__).resolve().parents[1]
TEST_SIMULATION_ROOT=Path(__file__).absolute().parents[1]
sys.path.insert(0,str(TEST_SIMULATION_ROOT))
spec=importlib.util.spec_from_file_location('raw39_report_under_test',HERE/'campaigns/stereo_v1_1/raw39_primary_report.py')
reporter=importlib.util.module_from_spec(spec);spec.loader.exec_module(reporter)


def record(rep,trial,rmse,*,converged=True,valid=100,detected=100,yaw=(1.,3.),group='G0',path='P0'):
    case={'calibration_run_id':f'{group}-{path}-R{rep:02d}','evaluation_run_id':f'{group}-V0-R{rep:02d}',
          'rig_group':group,'path_id':path,'repetition':rep,'trial_index':trial,'method':'C_no_drone_rtk_joint',
          'attitude_variant':'RPY_IMU','yaw_case':'Y0' if group=='G0' else 'G1_PRIMARY_ZERO',
          'calibration_scope':'matched_200','evaluation_scope':'all_science'}
    status='CONVERGED' if converged else 'RANK_DEFICIENT'
    axis_values={'lateral_east':rmse,'forward_north':0. if rmse is not None else None,'vertical_up':0. if rmse is not None else None}
    evaluation={'calibration_status':status,'evaluation_status':'EVALUATED' if valid else 'NO_VALID_POSITION_ESTIMATES',
                'metrics':{'position_3d_rmse_m':rmse,'both_detected_pair_count':detected,'valid_position_estimate_count':valid,
                           'nominal_science_pair_count':1000,'metric_method':reporter.POSITION_METRIC_METHOD,
                           'truth_source':reporter.POSITION_TRUTH_SOURCE,
                           'position_error_definition':reporter.POSITION_ERROR_DEFINITION,
                           'axis_rmse_m':axis_values,'axis_bias_m':axis_values.copy()},
                'attitude_trace':{'schema_version':reporter.ATTITUDE_TRACE_SCHEMA,'evaluation_only':True,
                    'record_kind':'CALIBRATION','actual_source':reporter.ATTITUDE_ACTUAL_SOURCE,
                    'angle_contract':reporter.ATTITUDE_ANGLE_CONTRACT,'per_camera':{}}}
    for side,value in zip(('left','right'),yaw):
        actual={'roll_optical_deg':0.,'pitch_correction_deg':0.,'yaw_heading_deg':0.}
        initial=actual.copy()
        estimated={'roll_optical_deg':0.,'pitch_correction_deg':0.,'yaw_heading_deg':value}
        initial_error=actual.copy()
        estimated_error=estimated.copy()
        evaluation['attitude_trace']['per_camera'][side]={
            'actual':actual,'initial':initial,'estimated':estimated,
            'initial_error':initial_error,'estimated_error':estimated_error,'initial_kind':'SOLVER_START',
            'actual_camera_truth_sha256':None}
    return {'case':case,'calibration':{'convergence_status':status,'solver_call_attempted':True,'optimizer_record_completed':True},'evaluation':evaluation}


def summary(rows):return reporter.summarize_records(iter(rows),[row['case'] for row in rows])


def test_finite_and_planned_denominators_with_unequal_flight_counts():
    rows=[record(1,0,1),record(1,5,3),record(2,0,5,converged=False),record(2,5,None,converged=False,valid=0,yaw=(None,None))]
    group=summary(rows)['groups'][0]
    assert group['planned_count']==4 and group['finite_rmse_count']==3
    assert group['converged_count']==2 and group['convergence_fraction_all_planned']==.5
    assert group['rmse_m']['mean']==3 and group['rmse_m']['median']==3
    assert group['rmse_m']['q95']==pytest.approx(4.8)
    assert group['mean_validity_failure_inclusive']==.75
    assert group['target_attainment'][1]=={'target_m':2.,'count':1,'denominator':4,'fraction':.25}
    assert group['target_attainment'][2]['count']==2  # finite 5m rank-deficient fit is not attained
    assert group['mean_of_finite_flight_means_m']==3.5  # (mean[1,3]+mean[5])/2 differs from pooled3
    assert group['between_flight_mean_sample_sd_m']==pytest.approx(3/math.sqrt(2))
    assert group['planned_flight_count']==group['finite_flight_mean_count']==2
    assert [f['planned_count'] for f in group['flight_means']]==[2,2]
    assert [f['finite_count'] for f in group['flight_means']]==[2,1]


def test_fixed_mc20_subset_is_not_another_mc100_population():
    rows=[record(1,1,100),record(1,5,2)]
    result=summary(rows);groups={g['population']:g for g in result['groups']}
    assert result['case_counts']=={'MC100':2,'MC20':1}
    assert groups['MC100']['rmse_m']['mean']==51 and groups['MC20']['rmse_m']['mean']==2
    assert groups['MC20']['target_attainment'][1]['fraction']==1


def test_unavailable_fit_counts_against_availability_not_as_zero_rmse():
    failed=record(1,5,None,converged=False,valid=0,yaw=(None,None))
    failed['evaluation'].update(evaluation_status='NOT_EVALUATED_CALIBRATION_FAILED',metrics=None)
    failed['calibration'].update(solver_call_attempted=False,optimizer_record_completed=False)
    result=summary([record(1,0,1),failed])['groups'][0]
    assert result['finite_rmse_count']==1 and result['rmse_m']['mean']==1
    assert result['mean_validity_failure_inclusive']==.5 and result['not_evaluated_calibration_failed_count']==1
    assert result['target_attainment'][1]['fraction']==.5
    assert result['planned_count']==result['result_record_count']==2
    assert result['actual_fit_attempted_count']==result['optimizer_record_completed_count']==1


def test_all_invalid_and_zero_detection_are_unavailable_not_zero_error():
    group=summary([record(1,0,None,valid=0,detected=0,yaw=(None,None))])['groups'][0]
    assert group['rmse_m']['count']==0 and group['rmse_m']['mean'] is None
    assert group['mean_of_finite_flight_means_m'] is None and group['between_flight_mean_sample_sd_m'] is None
    assert group['mean_validity_failure_inclusive']==0


def test_validity_uses_detected_pairs_not_nominal_pairs():
    group=summary([record(1,0,2,valid=99,detected=100)])['groups'][0]
    assert group['mean_validity_failure_inclusive']==.99
    assert group['target_attainment'][1]['fraction']==1


def test_exact_zero_error_is_a_finite_value_not_missing():
    group=summary([record(1,0,0.)])['groups'][0]
    assert group['finite_rmse_count']==1 and group['rmse_m']['mean']==0
    assert group['target_attainment'][0]['fraction']==1


def test_g1_is_not_pooled_with_g0_and_retains_matching_v0():
    result=summary([record(1,0,1),record(3,0,3,group='G1',path='P4')])
    assert len(result['groups'])==4
    g1=next(g for g in result['groups'] if g['population']=='MC100' and g['rig_group']=='G1')
    assert g1['flight_means'][0]['evaluation_run_id']=='G1-V0-R03'


def test_angle_branch_cut_diagnostics_keep_individual_large_errors():
    row=record(1,0,1,yaw=(179.,-179.))
    values,modes=reporter.angle_values(row['evaluation'])
    assert values['left_estimated_error_yaw_heading_deg']==179
    assert values['right_estimated_error_yaw_heading_deg']==-179
    assert modes['estimated_error_common_yaw_deg']==0
    assert modes['estimated_error_differential_yaw_deg']==358  # deliberately no second wrap
    result=summary([row]);assert result['global_orientation_precision_claim'] is False
    assert 'branch cuts' in result['definitions']['angle_limit']
    assert result['groups'][0]['angle_errors_deg']['estimated_error_left_yaw_heading_deg']['rmse']==179


def test_missing_angles_are_not_zero_filled_and_trace_mismatch_is_rejected():
    group=summary([record(1,0,1,yaw=(None,2.))])['groups'][0]
    assert group['angle_errors_deg']['estimated_error_left_yaw_heading_deg']['count']==0
    assert group['angle_errors_deg']['estimated_error_common_yaw_deg']['mean'] is None
    bad=record(1,0,1)
    bad['evaluation']['attitude_trace']['per_camera']['left']['estimated_error']['yaw_heading_deg']=2.
    with pytest.raises(ValueError,match='contradicts'):summary([bad])


def test_coordinate_contracts_reject_ambiguous_or_mislabelled_axes():
    position={'frame':'world ENU [east,north,up]','reference':'vehicle_reference_link','unit':'m',
        'error_sign':'estimated minus truth','axis_fields':deepcopy(reporter.POSITION_AXIS_FIELDS),
        'rmse_source_field':'position_3d_rmse_m'}
    attitude=deepcopy(reporter.ATTITUDE_SOURCE_CONTRACT)
    pixels={'frame':'original optical image pixels','axes':{'u':'right','v':'down'},
        'raster_axes':{'image_width_px':'u columns','image_height_px':'v rows'},'unit':'px',
        'camera_identity':'left/right preserved'}
    assert reporter._validate_coordinate_label_contracts(position,attitude,pixels)
    bad_position=deepcopy(position);bad_position['axis_fields']={'x':'east','y':'north','z':'up'}
    with pytest.raises(ValueError,match='position coordinate contract'):
        reporter._validate_coordinate_label_contracts(bad_position,attitude,pixels)
    bad_position=deepcopy(position);bad_position['frame']='world NED [north,east,down]'
    with pytest.raises(ValueError,match='position coordinate contract'):
        reporter._validate_coordinate_label_contracts(bad_position,attitude,pixels)
    bad_attitude=deepcopy(attitude);bad_attitude['reported_attitude_frame']='world ENU to body FRD'
    with pytest.raises(ValueError,match='attitude coordinate contract'):
        reporter._validate_coordinate_label_contracts(position,bad_attitude,pixels)
    bad_pixels=deepcopy(pixels);bad_pixels['axes']={'u':'down','v':'right'}
    with pytest.raises(ValueError,match='pixel/raster coordinate contract'):
        reporter._validate_coordinate_label_contracts(position,attitude,bad_pixels)


def test_metric_and_trace_schema_reject_mislabelled_producer_axes():
    row=record(1,0,1.)
    row['evaluation']['metrics']['axis_rmse_m']={'lateral_x':1.,'forward_north':0.,'vertical_up':0.}
    with pytest.raises(ValueError,match='explicitly labelled east, north and up'):
        summary([row])
    row=record(1,0,1.)
    row['evaluation']['attitude_trace']['per_camera']['left']['estimated']={
        'roll_world_deg':0.,'pitch_correction_deg':0.,'yaw_heading_deg':0.}
    with pytest.raises(ValueError,match='attitude axes'):
        summary([row])


def _figure_source_fixture(report_dir):
    report_dir.mkdir()
    base=record(1,0,1.)['case']
    case={**{key:str(base[key]) for key in reporter.CASE_FIELDS},'case_key':reporter.case_key(base),
        'rmse_m':'1.2300','valid_count':'1','detected_count':'1','evaluable_count':'1'}
    reporter._csv(report_dir/'case_metrics.csv',[case],list(case))
    group={'population':'MC100','rig_group':'G0','path_id':'P0','method':'C_no_drone_rtk_joint',
        'attitude_variant':'RPY_IMU','rmse_mean_m':'1.2300'}
    reporter._csv(report_dir/'group_summary.csv',[group],list(group))
    flight={**{key:group[key] for key in ('population','rig_group','path_id','method','attitude_variant')},
        'repetition':'1','calibration_run_id':'G0-P0-R01','evaluation_run_id':'G0-V0-R01','mean_rmse_m':'1.2300'}
    reporter._csv(report_dir/'flight_summary.csv',[flight],list(flight))
    trace={**{key:str(base[key]) for key in reporter.CASE_FIELDS},'case_key':reporter.case_key(base)}
    for side in ('left','right'):
        for stage in reporter.STAGES:
            for axis in reporter.AXES:trace[f'{side}_{stage}_{axis}']='0.000'
        trace[f'{side}_initial_kind']='SOLVER_START';trace[f'{side}_actual_camera_truth_sha256']='a'*64
    trace['attitude_trace_record_kind']='CALIBRATION'
    reporter._csv(report_dir/'attitude_trace.csv',[trace],list(trace))
    angle={'population':'MC100','rig_group':'G0','path_id':'P0','method':'C_no_drone_rtk_joint',
        'attitude_variant':'RPY_IMU','angle_metric':'estimated_error_left_yaw_heading_deg',
        'count':'1','mean':'2.500','sum_squares':'6.250'}
    reporter._csv(report_dir/'angle_summary.csv',[angle],list(angle))


def test_figure_source_long_form_preserves_source_cells_and_qa_hashes(tmp_path):
    report_dir=tmp_path/'report';_figure_source_fixture(report_dir)
    figure=report_dir/'figure_source_data.csv'
    inventory=reporter.write_figure_source_data(report_dir,figure)
    fields,rows=reporter._report_table(figure)
    assert fields==list(reporter.FIGURE_SOURCE_FIELDS)
    rmse=next(row for row in rows if row['source_table']=='case_metrics.csv' and row['source_column']=='rmse_m')
    assert rmse['source_value']=='1.2300' and rmse['value_unit']=='m'
    assert rmse['coordinate_contract']=='world ENU [east,north,up] at vehicle_reference_link; 3D position-error magnitude'
    angle=next(row for row in rows if row['source_table']=='angle_summary.csv' and row['source_column']=='sum_squares')
    assert angle['source_value']=='6.250' and angle['value_unit']=='deg^2'
    assert all(not reporter._pixel_source_value(field) for table in inventory.values() for field in table['fields'])

    output_root=tmp_path/'analysis';primary=output_root/'primary';primary.mkdir(parents=True)
    campaign=Path(reporter.stats.__file__).resolve().parent
    protocol=output_root/'protocol.json'
    protocol.write_bytes((campaign/'protocol/03_experiment_spec.json').read_bytes())
    freeze=output_root/'replay_input_freeze.json'
    postprocessor=campaign/'postprocess_detections.py'
    freeze.write_text(json.dumps({'postprocessor_sha256':reporter.sha(postprocessor)}))
    contract={'protocol_path_from_output_root':'protocol.json','protocol_sha256':reporter.sha(protocol),
        'input_freeze_sha256':reporter.sha(freeze),'algorithm_sha256':{
            'analyze_campaign.py':reporter.sha(campaign/'analyze_campaign.py'),
            'bag_index.py':reporter.sha(campaign/'bag_index.py')}}
    qa_path=report_dir/'coordinate_label_qa.json'
    qa=reporter.write_coordinate_label_qa(primary,contract,inventory,figure,qa_path)
    assert qa['status']=='PASS_SOURCE_SCHEMA_CHECKS'
    assert qa['document_axis_caption_review']['status']=='NOT_RUN'
    assert qa['figure_source_data_sha256']==reporter.sha(figure)
    hashes=reporter.output_hash_manifest(report_dir)
    assert hashes['figure_source_data.csv']==reporter.sha(figure)
    assert hashes['coordinate_label_qa.json']==reporter.sha(qa_path)


def test_missing_duplicate_and_wrong_v0_cases_are_rejected():
    a,b=record(1,0,1),record(1,5,2)
    with pytest.raises(ValueError,match='missing 1'):reporter.summarize_records([a],[a['case'],b['case']])
    with pytest.raises(ValueError,match='duplicate'):reporter.summarize_records([a,a],[a['case']])
    with pytest.raises(ValueError,match='duplicate planned'):reporter.summarize_records([a],[a['case'],a['case']])
    wrong=deepcopy(a);wrong['case']['evaluation_run_id']='G0-V0-R02'
    with pytest.raises(ValueError,match='design'):summary([wrong])


@pytest.mark.parametrize('mutation',[{'position_3d_rmse_m':float('nan')},{'position_3d_rmse_m':float('inf')},
 {'position_3d_rmse_m':-1},{'position_3d_rmse_m':None},{'valid_reconstruction_fraction':.5},
 {'valid_position_estimate_count':101},{'error_evaluable_pair_count':0}])
def test_nonfinite_or_inconsistent_metrics_fail_closed(mutation):
    row=record(1,0,1);row['evaluation']['metrics'].update(mutation)
    with pytest.raises(ValueError):summary([row])


def test_nonfinite_json_does_not_silently_become_missing(tmp_path):
    path=tmp_path/'bad.json';path.write_text('{"rmse":NaN}')
    with pytest.raises(ValueError,match='nonfinite'):reporter.read(path)


def test_reporting_manifest_is_relative_and_includes_formula_builder_and_stat_owner():
    manifest=reporter.reporting_source_manifest()
    assert len(manifest)==3 and all(key.startswith('campaigns/stereo_v1_1/') for key in manifest)
    assert all(len(value)==64 for value in manifest.values())


def test_unsafe_result_reference_is_rejected(tmp_path):
    outside=tmp_path.parent/'outside-report-fixture.json';outside.write_text('{}')
    try:
        with pytest.raises(ValueError,match='outside'):reporter._relative(tmp_path,'../outside-report-fixture.json')
    finally:outside.unlink()


def test_report_refuses_to_write_inside_raw_source(tmp_path):
    raw=tmp_path/'raw';raw.mkdir();primary=raw/'primary';primary.mkdir()
    contract=raw/'contract.json';contract.write_text(json.dumps({'input_root_from_output_root':'.'}))
    with pytest.raises(ValueError,match='overlap'):reporter.report(primary,contract)
    assert not (primary/'report').exists()


def test_six_not_run_records_are_not_six_actual_fits():
    rows=[]
    for method in ('A_rtk_independent','B_rtk_joint','C_no_drone_rtk_joint'):
        for variant in ('RPY_IMU','YAW_ONLY'):
            row=record(1,0,None,converged=False,valid=0,yaw=(None,None))
            row['case'].update(method=method,attitude_variant=variant)
            row['calibration'].update(convergence_status='NOT_RUN_INSUFFICIENT_INPUT',solver_call_attempted=False,optimizer_record_completed=False)
            row['evaluation'].update(calibration_status='NOT_RUN_INSUFFICIENT_INPUT',evaluation_status='NOT_EVALUATED_CALIBRATION_FAILED',metrics=None)
            rows.append(row)
    groups=[g for g in summary(rows)['groups'] if g['population']=='MC100']
    assert sum(g['planned_count'] for g in groups)==sum(g['result_record_count'] for g in groups)==6
    assert sum(g['actual_fit_attempted_count'] for g in groups)==0
    assert sum(g['optimizer_record_completed_count'] for g in groups)==sum(g['converged_count'] for g in groups)==0
    assert all(g['rmse_m']['mean'] is None for g in groups)


@pytest.mark.parametrize('changes',[{'solver_call_attempted':False},{'optimizer_record_completed':False}])
def test_execution_flags_cannot_contradict_a_converged_fit(changes):
    row=record(1,0,1);row['calibration'].update(changes)
    with pytest.raises(ValueError,match='execution flags'):summary([row])


@pytest.mark.parametrize('mutation',['source_hash','already_read_v0','different_contract','different_freeze'])
def test_reporting_binding_failure_precedes_any_metric_reads(tmp_path,mutation):
    # Real JSON bytes/hashes, but deliberately no calibration-manifest or V0
    # metric files: a reporting-admission failure must stop before opening them.
    primary=tmp_path/'output/primary';primary.mkdir(parents=True)
    raw=tmp_path/'raw';raw.mkdir()
    cases=[]
    for group,paths,reps in [('G0',('P0','P1','P2','P3','P4'),range(1,6)),('G1',('P0','P4'),range(1,4))]:
        for path in paths:
            for rep in reps:
                for trial in range(100):
                    for method in ('A_rtk_independent','B_rtk_joint','C_no_drone_rtk_joint'):
                        for variant in ('RPY_IMU','YAW_ONLY'):
                            case=record(rep,trial,1,group=group,path=path)['case'];case.update(method=method,attitude_variant=variant);cases.append(case)
    digest=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    core=Path(reporter.stats.__file__).resolve().parent/'analyze_campaign.py'
    definitions={'targets_m':[1.,2.,5.,10.],'target_attainment':'CONVERGED AND valid/detected>=0.99 AND finite case 3D RMSE<=target',
        'target_attainment_denominator':'all planned cases','common_yaw_error':'(wrapped_left_error+wrapped_right_error)/2',
        'differential_yaw_error':'wrapped_left_error-wrapped_right_error; no second wrap','quantiles':'linear interpolation at (n-1)*p'}
    contract={'schema_version':'raw39_supplemental_primary_contract_v1','purpose':'supplemental_validation_only',
        'replace_paper_primary_results':False,'development_benchmark_only':False,'mc_identifiers':list(range(100)),
        'manuscript_mc20_identifiers':list(range(0,100,5)),'cases':cases,'analysis_id':'DEVELOPMENT_BINDING_ONLY',
        'input_root_from_output_root':'../raw','fixed_reporting_definitions':definitions,
        'algorithm_sha256':{'analyze_campaign.py':digest(core)}}
    contract_path=primary.parent/'contract.json';contract_path.write_text(json.dumps(contract))
    freeze={'status':'FROZEN_BEFORE_V0_POSITION_EVALUATION','analysis_id':contract['analysis_id'],
        'analysis_contract_sha256':digest(contract_path),'algorithm_sha256':contract['algorithm_sha256']}
    freeze_path=primary/'analysis_freeze.json';freeze_path.write_text(json.dumps(freeze))
    source_paths={'raw39_primary_report.py':Path(reporter.__file__),
        'raw39_primary_report_workbook.mjs':Path(reporter.__file__).with_name('raw39_primary_report_workbook.mjs'),
        'paper_reanalysis_statistics.py':Path(reporter.stats.__file__)}
    admission={'reporting_source_sha256':{f'campaigns/stereo_v1_1/{name}':digest(path) for name,path in source_paths.items()},
        'analysis_contract_sha256':digest(contract_path),'analysis_freeze_sha256':digest(freeze_path),
        'fixed_reporting_definitions':definitions,'v0_position_errors_read_before_reporting_admission':False}
    if mutation=='source_hash':admission['reporting_source_sha256']['campaigns/stereo_v1_1/raw39_primary_report.py']='0'*64
    if mutation=='already_read_v0':admission['v0_position_errors_read_before_reporting_admission']=True
    if mutation=='different_contract':admission['analysis_contract_sha256']='0'*64
    if mutation=='different_freeze':admission['analysis_freeze_sha256']='0'*64
    (primary/'evaluation_reporting_admission.json').write_text(json.dumps(admission))
    with pytest.raises(ValueError,match='not bound before V0'):reporter.report(primary,contract_path)
    assert not (primary/'report').exists()


def bundle_fixture(primary):
    digest=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    put=lambda path,value:path.write_text(json.dumps(value))
    directory=primary/'derived/G0/G0-P0-R01/trial_000/Y0/matched_200';directory.mkdir(parents=True)
    freeze=primary/'analysis_freeze.json';put(freeze,{'fixture':'immutable golden6case bundle; not a formal18600 evaluation'})
    rows=[]
    for method in ('A_rtk_independent','B_rtk_joint','C_no_drone_rtk_joint'):
        for variant in ('RPY_IMU','YAW_ONLY'):
            row=record(1,0,1);row['case'].update(method=method,attitude_variant=variant)
            common={'method':method,'attitude_variant':variant,'calibration_run_id':'G0-P0-R01','mc_seed':0}
            row['calibration'].update(common);row['evaluation'].update(common,evaluation_run_id='G0-V0-R01')
            rows.append(row)
    put(directory/'calibration_results.json',{'schema_version':'stereo_v1_1_calibration_results_bundle_v1','source_run_id':'G0-P0-R01',
        'trial_index':0,'yaw_case':'Y0','data_scope':'matched_200','results':[row['calibration'] for row in rows]})
    put(directory/'evaluation_results.json',{'schema_version':'stereo_v1_1_evaluation_results_v1','calibration_run_id':'G0-P0-R01',
        'evaluation_run_id':'G0-V0-R01','trial_index':0,'yaw_case':'Y0','data_scope':'matched_200','freeze_sha256':digest(freeze),
        'evaluation_pair_scope':'all_science','results':[row['evaluation'] for row in rows]})
    for kind in ('calibration','evaluation'):put(directory/f'{kind}_checksums.json',{f'{kind}_results.json':digest(directory/f'{kind}_results.json')})
    put(primary/'calibration_freeze_manifest.json',{str((directory/'calibration_checksums.json').relative_to(primary)):digest(directory/'calibration_checksums.json')})
    put(primary/'calibration_run_index.json',{'batches':[{'run_id':'G0-P0-R01','trial_index':0,'case_directory':str(directory.relative_to(primary)),
        'calibration_results_sha256':digest(directory/'calibration_results.json')}]})
    return directory,{'cases':[row['case'] for row in rows]}


def test_saved_bundle_streaming_keeps_six_cases_and_source_hashes(tmp_path):
    _,contract=bundle_fixture(tmp_path);sources=[]
    result=reporter.summarize_records(reporter.iter_bundle_records(tmp_path,contract,sources),contract['cases'])
    assert result['case_counts']=={'MC100':6,'MC20':6}
    assert len(sources)==2 and all(len(row['sha256'])==64 for row in sources)
    assert all(group['rmse_m']['mean']==1 for group in result['groups'])


@pytest.mark.parametrize('mutation',['changed_bytes','different_freeze','not_frozen'])
def test_saved_bundle_provenance_failures_are_not_reported_as_unavailable(tmp_path,mutation):
    directory,contract=bundle_fixture(tmp_path)
    if mutation=='changed_bytes':
        path=directory/'evaluation_results.json';payload=json.loads(path.read_text());payload['results'][0]['metrics']['position_3d_rmse_m']=2.;path.write_text(json.dumps(payload))
    elif mutation=='different_freeze':
        path=tmp_path/'analysis_freeze.json';path.write_text('{"different":"freeze"}')
    else:(tmp_path/'calibration_freeze_manifest.json').write_text('{}')
    with pytest.raises(ValueError):list(reporter.iter_bundle_records(tmp_path,contract,[]))
