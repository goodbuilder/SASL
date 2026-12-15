"""Admission/ownership/policy handoffs, without fitting or V0 metrics."""
import json
from pathlib import Path
import pytest
from campaigns.stereo_v1_1 import analysis_inputs as inputs
from campaigns.stereo_v1_1 import analyze_raw39_primary as primary
from campaigns.stereo_v1_1 import analyze_campaign as core

def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value))

def slots():
    rows=[]
    for group,repetitions,paths in [('G0',5,['P0','P1','P2','P3','P4','V0']),('G1',3,['P0','P4','V0'])]:
        for repetition in range(1,repetitions+1):
            for path in paths:
                run=f'{group}-{path}-R{repetition:02d}'
                rows.append({'run_id':run,'rig_group':group,'path_id':path,'repetition':repetition,
                    'collection_contract':{'pipeline_mode':'raw_only','schema_version':'1.1'},
                    'status':'RAW_DATA_READY','recording_path':run+'/a01',
                    'attempts':[{'attempt_id':'a01','recording_path':run+'/a01'}]})
    return rows

def test_primary_matrix_is_18600_paired_cases_not_independent_fit_plus_eval_cases():
    cases=primary.planned_cases(slots())
    assert len(cases)==18600
    assert sum(row['trial_index'] in primary.MC20_IDS for row in cases)==3720
    assert {row['yaw_case'] for row in cases if row['rig_group']=='G1'}=={'G1_PRIMARY_ZERO'}
    assert {row['calibration_scope'] for row in cases}=={'matched_200'}
    assert {row['evaluation_scope'] for row in cases}=={'all_science'}
    assert len({tuple(row[key] for key in ['calibration_run_id','trial_index','method','attitude_variant']) for row in cases})==18600

def test_raw_admission_preserves_native_status_and_requires_frozen_match(tmp_path,monkeypatch):
    from campaigns.stereo_v1_1 import workbook_campaign
    rows=slots();write(tmp_path/'run_status.json',{'planned_run_count':39,'raw_data_ready_count':39,'valid_run_count':0,'run_slots':rows})
    planned=[{key:value for key,value in row.items() if key!='attempts'} for row in rows]
    monkeypatch.setattr(workbook_campaign,'_load_frozen_plan',lambda root:{'planned_runs':planned})
    status,admitted=inputs.raw_source_slots(tmp_path)
    assert status['valid_run_count']==0 and all(row['status']=='RAW_DATA_READY' for row in admitted)
    rows[0]['status']='VALID';write(tmp_path/'run_status.json',{'planned_run_count':39,'raw_data_ready_count':39,'run_slots':rows})
    with pytest.raises(ValueError,match='RAW_DATA_READY'):inputs.raw_source_slots(tmp_path)

def replay_fixture(tmp_path):
    raw=tmp_path/'raw';analysis=tmp_path/'analysis';observations=analysis/'preprocessing/observations';slot=slots()[0]
    source=raw/slot['attempts'][0]['recording_path'];source.mkdir(parents=True)
    write(raw/'run_status.json',{'identity':'new_raw_source'})
    (source/'checksums.sha256').write_text('frozen raw file inventory\n');write(source/'run_manifest.json',{'run_id':slot['run_id'],'attempt_id':'a01'})
    source_hashes={name:inputs.sha(source/name) for name in ['checksums.sha256','run_manifest.json']}
    freeze={'raw_root_from_analysis_root':'../raw','source_campaign_status_sha256':inputs.sha(raw/'run_status.json'),
            'selected_runs':[{'run_id':slot['run_id'],'attempt_id':'a01','source_sha256':source_hashes}]}
    write(analysis/'replay_input_freeze.json',freeze)
    directory=observations/slot['run_id']/'a01';directory.mkdir(parents=True)
    for name in inputs.OBSERVATION_FILES:(directory/name).write_text('{}\n')
    receipt={'status':'REPLAY_COMPLETE_NO_INFERENCE_ERRORS','run_id':slot['run_id'],'attempt_id':'a01',
        'input_freeze_sha256':inputs.sha(analysis/'replay_input_freeze.json'),'source_sha256':source_hashes,
        'output_sha256':{name:inputs.sha(directory/name) for name in inputs.OBSERVATION_FILES}}
    write(directory/'replay_admission.json',receipt)
    return raw,observations,slot,directory

def test_observations_bound_to_frozen_raw_and_cache_invalidates_file_change(tmp_path):
    raw,observations,slot,directory=replay_fixture(tmp_path)
    assert inputs.observation_directory(raw,slot,observations)==directory
    (directory/'observations_left.jsonl').write_text('{"tampered":true}\n')
    with pytest.raises(ValueError,match='hash'):inputs.observation_directory(raw,slot,observations)

def test_other_replay_freeze_or_raw_source_is_rejected(tmp_path):
    raw,observations,slot,directory=replay_fixture(tmp_path)
    receipt=inputs.read(directory/'replay_admission.json');receipt['input_freeze_sha256']='another_freeze';write(directory/'replay_admission.json',receipt)
    with pytest.raises(ValueError,match='another replay'):inputs.observation_directory(raw,slot,observations)

def test_generated_output_never_overlaps_capture(tmp_path):
    raw=tmp_path/'raw'
    with pytest.raises(ValueError):inputs.require_separate_output(raw,raw/'derived')
    with pytest.raises(ValueError):inputs.require_separate_output(raw,tmp_path)


def test_raw_v0_uses_all_250_pairs_without_changing_legacy_200(tmp_path,monkeypatch):
    slot=slots()[0];slot['path_id']='V0';slot['run_id']='G0-V0-R01'
    directory=tmp_path/slot['attempts'][0]['recording_path'];directory.mkdir(parents=True)
    (directory/'ground_truth.jsonl').write_text('')
    sensor=tmp_path/'sensor.json';write(sensor,{'cameras':{}})
    pairs=[{'pair_id':str(index)} for index in range(250)]
    monkeypatch.setattr(core,'_image_pairs',lambda *args:(pairs,{'nominal_science_pair_count':250,'both_detected_science_pair_count':250}))
    monkeypatch.setattr(core,'_camera_sensor_path',lambda *args:sensor)
    from campaigns.stereo_v1_1 import analysis_inputs
    monkeypatch.setattr(analysis_inputs,'authoritative_gt_path',lambda *args:directory/'ground_truth.jsonl')
    monkeypatch.setattr(core,'GroundTruthSeries',lambda rows:object())
    monkeypatch.setattr(core,'_camera_truth',lambda path:{})
    monkeypatch.setattr(core,'_matched_pair_selection',lambda all_pairs,cache:(all_pairs[:200],{'selected':200}))
    actual=core._v0_evaluation_inputs(tmp_path,slot,0,core.MATCHED_DATA,{},evaluation_scope='all_science')
    assert len(actual['pairs'])==250 and actual['pair_summary']['nominal_science_pair_count']==250
    assert actual['matched_200_selection'] is None and actual['matched_200_met']
    legacy={**slot,'collection_contract':{}}
    original=core._v0_evaluation_inputs(tmp_path,legacy,0,core.MATCHED_DATA,{})
    assert len(original['pairs'])==200 and original['pair_summary']['nominal_science_pair_count']==200


def test_v0_metric_evaluator_is_not_entered_without_calibration_freeze(tmp_path,monkeypatch):
    from types import SimpleNamespace
    args=SimpleNamespace(analysis_contract_json=tmp_path/'contract.json')
    monkeypatch.setattr(primary,'context',lambda *args,**kwargs:(tmp_path/'raw',tmp_path,tmp_path/'obs',{},[],{},tmp_path/'protocol'))
    monkeypatch.setattr(core,'_evaluate_calibration_batch',lambda *args,**kwargs:pytest.fail('V0 evaluator entered before freeze'))
    with pytest.raises(FileNotFoundError):primary.evaluate(args)


def test_raw_protocol_requires_explicit_frozen_parent_without_bundled_fallback(tmp_path):
    with pytest.raises(ValueError,match='explicit frozen protocol_path'):
        inputs.explicit_raw_protocol(tmp_path,None)


def test_scientific_contract_cannot_be_written_into_raw_or_outside_owner(tmp_path,monkeypatch):
    raw=tmp_path/'raw';output=tmp_path/'analysis'
    monkeypatch.setattr(primary,'raw_source_slots',lambda *a,**k:pytest.fail('source admission reached before ownership guard'))
    for target in (raw/'contract.json',tmp_path/'outside.json'):
        with pytest.raises(ValueError,match='owned by separate output root'):
            primary.freeze_contract(raw,output,output/'preprocessing/observations',output/'parent.json',target)
        assert not target.exists()


def test_freeze_writes_run_bound_sensor_and_interpolation_evidence(tmp_path):
    raw=tmp_path/'raw';output=tmp_path/'analysis';frozen=output/'frozen_inputs'
    raw.mkdir();frozen.mkdir(parents=True)
    write(raw/'run_status.json',{'source':'raw39','workbook_sha256':'b'*64})
    status={'workbook_sha256':'b'*64};run_slots=slots()
    protocol_source=primary.SIM_ROOT/'campaigns/stereo_v1_1/protocol/03_experiment_spec.json'
    protocol_path=frozen/'protocol.json';protocol_path.write_bytes(protocol_source.read_bytes())
    protocol=json.loads(protocol_path.read_text())
    input_freeze_path=output/'replay_input_freeze.json'
    write(input_freeze_path,{'purpose':'supplemental_validation_only','replace_paper_primary_results':False,
        'source_campaign_status_sha256':inputs.sha(raw/'run_status.json')})
    gt_manifest=frozen/'ground_truth_views_manifest.json';write(gt_manifest,{'schema_version':'fixture_gt_manifest'})
    authority=frozen/'gt_authority.json';write(authority,{'schema_version':'raw39_supplemental_gt_authority_audit_v1'})
    method_spec=frozen/'method_spec.json';write(method_spec,{'schema_version':'fixture_method_spec'})

    references=primary.freeze_method_evidence(output,raw,protocol,protocol_path,status,run_slots,
        input_freeze_path,gt_manifest,authority,method_spec)
    sensor=inputs.read(output/references['artifacts']['sensor_manifest']['path_from_output_root'])
    interpolation=inputs.read(output/references['artifacts']['interpolation_audit']['path_from_output_root'])
    binding=sensor['run_binding']
    assert sensor['schema_version']=='raw39_sensor_and_covariance_manifest_v1'
    assert interpolation['schema_version']=='raw39_rtk_interpolation_audit_v1'
    assert binding==interpolation['run_binding']
    assert binding['run_binding_id']==references['run_binding_id']
    assert binding['source_campaign_status_sha256']==inputs.sha(raw/'run_status.json')
    assert binding['replay_input_freeze_sha256']==inputs.sha(input_freeze_path)
    assert binding['protocol_sha256']==inputs.sha(protocol_path)
    assert binding['ground_truth_view_manifest_sha256']==inputs.sha(gt_manifest)
    assert binding['ground_truth_authority_audit_sha256']==inputs.sha(authority)
    assert binding['audited_method_specification_sha256']==inputs.sha(method_spec)
    assert binding['source_run_count']==39 and len(binding['source_run_inventory'])==39
    sensor_model=sensor['camera_sensor_model']
    assert sensor_model['position_sigma_enu_m']==protocol['calibration_contract']['camera_centers']['sigma_xyz_m']
    assert sensor_model['position_error_distribution'].startswith('N(0, diag(')
    assert sensor['coordinate_contract']['world_position_axis_order']==['east','north','up']
    assert sensor['coordinate_contract']['image_measurement_axis_order']==['u','v']
    assert sensor['coordinate_contract']['camera_imu_parameter_order']==['phi_optical_forward_roll','theta_nominal_pitch_correction']
    assert sensor_model['component_key_templates']['imu_pitch'].endswith(':imu:pitch')
    assert sensor['drone_rtk_sensor_model']['sigma_enu_m']==protocol['reprocessing']['rtk_sigma_xyz_m'][1]
    assert sensor['image_observation_model']['protocol_pixel_noise_policy']==protocol['reprocessing']['pixel_noise_policy']
    assert sensor['image_observation_model']['synthetic_noise_added'] is False
    assert sensor['image_observation_model']['estimator_residual_sigma_px']==core.PIXEL_SIGMA_PX
    assert sensor['ground_truth_authority_boundary']['estimator_receives_clean_ground_truth'] is False
    assert sensor['estimator_input_contract']['gt_is_not_an_estimator_argument'] is True
    assert interpolation['truth_to_synthetic_rtk_sampling']['max_bracketing_gap_ns']==40_000_000
    rtk_alignment=interpolation['synthetic_rtk_to_image_pair_alignment']
    assert rtk_alignment['max_bracketing_gap_ns']==200_000_000
    assert 'earlier endpoint covariance' in rtk_alignment['working_covariance_approximation']
    assert rtk_alignment['temporal_covariance'].startswith('ignored')
    source_hashes=sensor['source_bindings']['implementation']
    for key,path in {
        'camera_sensor_generator':'generate_sensor_observations.py',
        'drone_rtk_generator':'generate_drone_rtk_observations.py',
        'calibration_estimator':'calibration_solver.py',
        'calibration_coordinator_and_rtk_alignment':'analyze_campaign.py',
    }.items():
        bound=source_hashes[key]
        assert bound['sha256']==inputs.sha(primary.SIM_ROOT/'campaigns/stereo_v1_1'/path)

    contract={'source_run_binding_id':references['run_binding_id'],
        'method_evidence_artifacts':references['artifacts'],'input_freeze_sha256':inputs.sha(input_freeze_path),
        'protocol_sha256':inputs.sha(protocol_path),'ground_truth_manifest_sha256':inputs.sha(gt_manifest),
        'ground_truth_authority_audit':{'sha256':inputs.sha(authority)},
        'audited_method_specification':{'sha256':inputs.sha(method_spec)}}
    loaded=primary.verify_method_evidence(output,contract)
    assert set(loaded)=={'sensor_manifest','interpolation_audit'}
    (output/references['artifacts']['sensor_manifest']['path_from_output_root']).write_text('{}\n')
    with pytest.raises(ValueError,match='frozen method evidence changed'):
        primary.verify_method_evidence(output,contract)


def test_freeze_contract_calls_method_evidence_producer(tmp_path,monkeypatch):
    raw=tmp_path/'raw';output=tmp_path/'analysis';frozen=output/'frozen_inputs'
    raw.mkdir();frozen.mkdir(parents=True)
    write(raw/'run_status.json',{'identity':'frozen-raw39'})
    source_status={'workbook_sha256':'c'*64}
    write(output/'replay_input_freeze.json',{'purpose':'supplemental_validation_only',
        'replace_paper_primary_results':False,'source_campaign_status_sha256':inputs.sha(raw/'run_status.json')})
    protocol=json.loads((primary.SIM_ROOT/'campaigns/stereo_v1_1/protocol/03_experiment_spec.json').read_text())
    protocol_path=frozen/'protocol.json';write(protocol_path,protocol)
    method_spec=frozen/'method_spec.json';write(method_spec,{'sources_at_inspection':{
        'solver':{'sha256':inputs.sha(primary.SIM_ROOT/'campaigns/stereo_v1_1/calibration_solver.py')}}})
    authority=frozen/'gt_authority.json';write(authority,{'schema_version':'raw39_supplemental_gt_authority_audit_v1',
        'parent_method_specification_sha256':inputs.sha(method_spec)})
    gt_manifest=frozen/'gt_manifest.json';write(gt_manifest,{'schema_version':'raw39_authoritative_gt_view_manifest_v1'})
    gt_root=frozen/'ground_truth_views_v1'
    monkeypatch.setattr(primary,'raw_source_slots',lambda *args,**kwargs:(source_status,slots()))
    monkeypatch.setattr(primary,'explicit_raw_protocol',lambda *args,**kwargs:protocol)
    monkeypatch.setattr(primary,'freeze_gt_views',lambda *args:(gt_root,gt_manifest))
    contract_path=output/'primary/analysis_contract.json'
    policy=primary.freeze_contract(raw,output,output/'preprocessing/observations',protocol_path,
        contract_path,method_spec,gt_authority_spec_path=authority)
    assert policy['method_evidence_artifacts']['sensor_manifest']['path_from_output_root']=='frozen_inputs/sensor_manifest.json'
    assert policy['method_evidence_artifacts']['interpolation_audit']['path_from_output_root']=='frozen_inputs/interpolation_audit.json'
    primary.verify_method_evidence(output,policy)


def test_calibration_estimator_input_contract_rejects_ground_truth_fields():
    import inspect
    signature=inspect.signature(core.solve_calibration)
    forbidden=('ground_truth','camera_truth','truth','reference','commanded')
    assert not any(any(term in name.lower() for term in forbidden) for name in signature.parameters)
    with pytest.raises(ValueError,match='forbidden truth/reference field'):
        core.solve_calibration(method='C_no_drone_rtk_joint',attitude_variant='YAW_ONLY',
            sensor_observations={},trial_config={'ground_truth_rows':[]},image_pairs=[],intrinsics={})


@pytest.mark.parametrize('available,attempted',[(189,0),(200,6)])
def test_planned_result_rows_do_not_masquerade_as_solver_calls(tmp_path,monkeypatch,available,attempted):
    analysis=tmp_path/'analysis';source=analysis/'generated';source.mkdir(parents=True)
    for name in ['sensor_observations.json','sensor_generation_provenance.json','drone_rtk_generation_provenance.json']:
        write(source/name,{})
    (source/'drone_rtk_observations.jsonl').write_text('')
    slot=slots()[0];pairs=[{'pair_id':str(i)} for i in range(available)]
    data={'pairs':pairs,'rtk':pairs,'sensor':{},'sensor_path':source/'sensor_observations.json',
        'rtk_path':source/'drone_rtk_observations.jsonl','pair_summary':{'nominal_science_pair_count':526,'both_detected_science_pair_count':526},
        'detected_pair_count_before_rtk':526,'pair_count_without_rtk':526-available}
    monkeypatch.setattr(core,'_calibration_input',lambda *args,**kwargs:data)
    monkeypatch.setattr(core,'_calibration_pair_subset',lambda data,scope:(pairs if available==200 else [],pairs if available==200 else [],{'selected':200 if available==200 else 0}))
    calls=[]
    def numerical_call(**kwargs):
        calls.append((kwargs['method'],kwargs['attitude_variant']))
        raise ValueError('independent test simulates a call failing before an optimizer record')
    monkeypatch.setattr(core,'solve_calibration',numerical_call)
    specification={'camera':{'physical_pose_groups':{'G0':{'heading_left_deg':0.,'heading_right_deg':0.}},'fx_px':100.,'fy_px':100.,'cx_px':1.,'cy_px':1.}}
    payload,results=core._calibrate_scope(tmp_path,slot,0,'Y0',{'left':0.,'right':0.},core.MATCHED_DATA,specification,slots(),{},analysis,include_ideal=False)
    assert len(results)==6 and payload['planned_result_case_count']==6
    assert len(calls)==attempted and payload['solver_fit_attempted_count']==attempted
    assert sum(result['solver_call_attempted'] for result in results)==attempted
    assert not any(result['optimizer_record_completed'] for result in results)
    assert {result['convergence_status'] for result in results}=={'NOT_RUN_INSUFFICIENT_INPUT'}
