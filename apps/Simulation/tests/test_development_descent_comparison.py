import copy
import json

import pytest

from campaigns.stereo_v1_1 import compare_development_descent_limits as comparison
from test_altitude_tracking_diagnostic import _fixture


def _case(root, path, limit, attempt='a01'):
    target=root/'개발시험'/f'runner_G0-{path}-R01_{attempt}';target.mkdir(parents=True)
    environment=root/'environment_report.json'
    if not environment.exists():environment.write_text(json.dumps({'status':'PREFLIGHT_PASS'}))
    states, gt, px4, reference, frame, events, motion=copy.deepcopy(_fixture())
    if limit==2:
        for row in gt:row['position_world_enu_m'][2]-=.9
        for row in states:row['px4_local_position_ned_m'][2]+=.9
        for row in px4:row['position_local_ned_m'][2]+=.9
    override={'parameter_name':'MPC_Z_VEL_MAX_DN','requested_limit_mps':limit}
    payloads={
        'run_manifest.json':dict(run_id=f'G0-{path}-R01',attempt_id=attempt,seed_requested=1,development_parameter_override=override),
        'effective_config.json':dict(development_parameter_override=override,campaign_code_sha256={'fixture':'same-code'},environment_report_sha256=comparison.sha(environment)),
        'coordinate_frame_check.json':frame,'workbook_parameters.json':{'Motion':motion},'flight_reference.json':reference,
        'descent_limit_application.json':dict(requested_limit_mps=limit,confirmation_status='CONFIRMED'),
        'descent_limit_readback.json':{'readback':{'status':'READ','value_mps':limit}},
        'qc_report.json':dict(status='VALID',development=True,counted_in_campaign=False),
        'runner_result.json':dict(qc_status='VALID')}
    for name,value in payloads.items():(target/name).write_text(json.dumps(value))
    for name,value in [('events.jsonl',events),('flight_state.jsonl',states),('ground_truth.jsonl',gt),('px4_local_position.jsonl',px4)]:
        (target/name).write_text(''.join(json.dumps(row)+'\n' for row in value))
    (target/'controller_result.json').write_text(json.dumps({'controller_status':'science_completed',
        'descent_limit_application':{'sha256':comparison.sha(target/'descent_limit_application.json')},
        'descent_limit_readback':{'sha256':comparison.sha(target/'descent_limit_readback.json')}}))
    _hashes(target)
    return target


def _hashes(target):
    (target/'checksums.sha256').write_text('\n'.join(
        f'{comparison.sha(target/name)}  {name}' for name in (*comparison.INPUT_FILES,*comparison.EXTRA_FILES)))


def test_completed_paired_cases_use_all_samples_and_actual_setting(tmp_path):
    for path in ['P0','V0']:
        _case(tmp_path,path,1.5,'a01');_case(tmp_path,path,2,'a02')
    result=comparison.collect(tmp_path)
    assert len(result['runs'])==4
    for row in result['comparisons']:
        assert row['baseline_rmse_m']==pytest.approx(1)
        assert row['modified_rmse_m']==pytest.approx(.1)
        assert row['rmse_reduction_fraction']==pytest.approx(.9)


@pytest.mark.parametrize('problem',['counted','setting','incomplete','tampered'])
def test_non_development_or_unverified_inputs_are_rejected(tmp_path,problem):
    p=_case(tmp_path,'P0',2)
    name='qc_report.json' if problem=='counted' else 'descent_limit_readback.json' if problem=='setting' else 'controller_result.json'
    data=json.loads((p/name).read_text())
    if problem=='counted':data['counted_in_campaign']=True
    elif problem=='setting':data['readback']['value_mps']=1.5
    elif problem=='incomplete':data['controller_status']='failed'
    else:data['unused_extra']='tamper'
    (p/name).write_text(json.dumps(data))
    with pytest.raises(ValueError):comparison.verify_case(p,2)


def test_mismatched_paired_source_is_not_a_controlled_comparison(tmp_path):
    for path in ['P0','V0']:
        _case(tmp_path,path,1.5,'a01');p=_case(tmp_path,path,2,'a02')
    data=json.loads((p/'effective_config.json').read_text());data['campaign_code_sha256']={'fixture':'changed-code'}
    (p/'effective_config.json').write_text(json.dumps(data));_hashes(p)
    with pytest.raises(ValueError,match='source code'):comparison.collect(tmp_path)


def test_incomplete_conditions_are_not_summarized_as_four_successes(tmp_path):
    _case(tmp_path,'P0',1.5)
    with pytest.raises(ValueError,match='no completed'):comparison.collect(tmp_path)
