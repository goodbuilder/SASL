import hashlib
import json
from types import SimpleNamespace

import pytest

from campaigns.stereo_v1_1 import descent_limit_override as override
from test_descent_limit_readback import harness, response, samples


def initial(value=1.5):
    return dict(status='READ',value_mps=value,target_system=1,target_component=1,parameter_write_performed=False)


def test_write_echo_is_discarded_and_explicit_read_confirms_exact_real32(harness):
    h=harness;writes=[]
    def write(*args):
        writes.append(args);h.queue.append((h.clock[0],response(2)))
    def request(*args):
        h.sent.append(args);h.queue.append((h.clock[0]+.01,response(2)))
    h.master.mav.param_set_send=write
    h.master.mav.param_request_read_send=request
    result=override.apply_descent_limit(h.master,2,initial(),attempts=1)
    assert writes==[(1,1,b'MPC_Z_VEL_MAX_DN',2.0,9)]
    assert h.sent==[(1,1,b'MPC_Z_VEL_MAX_DN',-1)]
    assert result['confirmation_status']=='CONFIRMED'
    assert result['attempts'][0]['set_echo']['status']=='EXPECTED_SET_ECHO'
    assert result['confirmed_readback']['value_mps']==2


def test_echo_without_readback_cannot_confirm_and_retries_are_bounded(harness):
    h=harness;writes=[]
    def write(*args):
        writes.append(args);h.queue.append((h.clock[0],response(2)))
    h.master.mav.param_set_send=write
    result=override.apply_descent_limit(h.master,2,initial(),attempts=2,timeout_s=.1)
    assert result['confirmation_status']=='UNVERIFIED'
    assert result['parameter_write_performed'] and len(writes)==2
    assert h.clock[0]==pytest.approx(.2)


def test_mismatched_target_readback_does_not_confirm_requested_value(harness):
    h=harness
    h.master.mav.param_set_send=lambda *_:h.queue.append((h.clock[0],response(2)))
    def request(*args):
        h.queue.extend([(h.clock[0]+.01,response(2,system=2)),(h.clock[0]+.02,response(1.5))])
    h.master.mav.param_request_read_send=request
    result=override.apply_descent_limit(h.master,2,initial(),attempts=1)
    assert result['confirmation_status']=='UNVERIFIED'
    assert result['confirmed_readback']['value_mps']==1.5


def test_delayed_set_echo_alone_is_not_independent_confirmation(harness):
    h=harness
    h.master.mav.param_set_send=lambda *_:h.queue.append((h.clock[0]+.01,response(2)))
    result=override.apply_descent_limit(h.master,2,initial(),attempts=1,timeout_s=.1)
    assert result['attempts'][0]['set_echo']['status']=='EXPECTED_SET_ECHO'
    assert result['confirmation_status']=='UNVERIFIED'
    assert result['confirmed_readback']['status']=='TIMEOUT'


def test_already_set_is_idempotent_and_unknown_initial_value_is_not_written(harness):
    assert override.apply_descent_limit(harness.master,2,initial(2))['confirmation_status']=='ALREADY_SET'
    bad=initial();bad['status']='TIMEOUT';bad['value_mps']=None
    result=override.apply_descent_limit(harness.master,2,bad)
    assert result['confirmation_status']=='UNVERIFIED' and not result['parameter_write_performed']
    assert harness.sent==[]


@pytest.mark.parametrize('value',[True,0,4.1,float('nan'),float('inf')])
def test_invalid_request_is_rejected_before_any_write(harness,value):
    with pytest.raises(ValueError):override.apply_descent_limit(harness.master,value,initial())
    assert harness.sent==[]


def test_cancel_after_write_is_retained_without_confirmation(harness):
    h=harness;writes=[]
    h.master.mav.param_set_send=lambda *args:writes.append(args)
    def stop():
        if writes:raise KeyboardInterrupt()
    result=override.apply_descent_limit(h.master,2,initial(),check_stop=stop)
    assert result['confirmation_status']=='CANCELLED'
    assert result['parameter_write_performed'] and len(writes)==1


@pytest.mark.parametrize('outcome',['CONFIRMED','MISMATCH','UNCERTAIN_WRITE'])
def test_controller_requires_confirmed_application_before_origin_mode_or_arm(monkeypatch,tmp_path,outcome):
    from campaigns.stereo_v1_1 import flight_controller as controller
    from campaigns.stereo_v1_1.trajectory_contract import WorldEnu
    calls=[]
    confirmed=outcome=='CONFIRMED'
    master=SimpleNamespace(target_system=1,target_component=1,close=lambda:calls.append('close'))
    bridge=SimpleNamespace(set_clock_handler=lambda *_:None,close=lambda:None)
    monkeypatch.setattr(controller,'RosObservationBridge',lambda *_:bridge)
    monkeypatch.setattr(controller.mavutil,'mavlink_connection',lambda *a,**k:master)
    monkeypatch.setattr(controller,'wait_heartbeat',lambda *_:None)
    monkeypatch.setattr(controller,'GcsHeartbeat',lambda *_:SimpleNamespace(start=lambda:None,stop=lambda:None))
    monkeypatch.setattr(controller,'read_descent_parameter',lambda *a,**k:initial())
    def apply(master,value,prior,**kwargs):
        assert value==2 and prior['value_mps']==1.5
        return dict(requested_limit_mps=2,initial_readback=prior,
                    confirmed_readback=None if outcome=='UNCERTAIN_WRITE' else initial(2 if confirmed else 1.5),
                    confirmation_status='CONFIRMED' if confirmed else 'UNVERIFIED',parameter_write_performed=True)
    monkeypatch.setattr(controller,'apply_descent_limit',apply)
    def origin(*args):
        calls.append('origin');return WorldEnu(0,0,0),SimpleNamespace(simulation_epoch=0,simulation_time_ns=0),{}
    monkeypatch.setattr(controller,'_collect_origin',origin)
    for name in ['set_mode','arm','arm_with_offboard_stream','send_position_yaw']:
        monkeypatch.setattr(controller,name,lambda *a,**kw:pytest.fail('flight command during preflight'))
    args=SimpleNamespace(setpoint_hz=50,entry_timeout_s=10,entry_lead_m=5,land_timeout_s=10,
                         connect='test',heartbeat_timeout_s=1,preflight_only=True,protocol_version='1.2',descent_limit_mps=2)
    log=controller.AttemptLog(tmp_path,'G0-P0-R01','a01')
    if confirmed:
        assert controller._fly(args,samples(),log)['controller_status']=='preflight_complete'
        assert 'origin' in calls
    else:
        with pytest.raises(RuntimeError,match='not confirmed'):controller._fly(args,samples(),log)
        assert 'origin' not in calls
    log.finish('preflight_complete' if confirmed else 'failed')
    app=json.loads((tmp_path/'descent_limit_application.json').read_text())
    result=json.loads((tmp_path/'controller_result.json').read_text())
    assert app['requested_limit_mps']==2
    if outcome=='UNCERTAIN_WRITE':
        current=json.loads((tmp_path/'descent_limit_readback.json').read_text())
        assert current['comparison_status']=='UNVERIFIED'
        assert current['readback']['value_mps'] is None
        assert app['initial_readback']['value_mps']==1.5
    assert result['descent_limit_application']['sha256']==hashlib.sha256((tmp_path/'descent_limit_application.json').read_bytes()).hexdigest()
    assert 'close' in calls


def test_only_development_runs_accept_override_and_persist_condition(monkeypatch,tmp_path):
    from campaigns.stereo_v1_1 import campaign_run as runner
    source=dict(run_id='G0-P0-R01',rig_group='G0',path_id='P0')
    with pytest.raises(ValueError,match='development'):
        runner._prepare_attempt(tmp_path,source,False,2)
    assert not list(tmp_path.iterdir())
    monkeypatch.setattr(runner,'_reference',lambda *_:{'samples':samples()})
    monkeypatch.setattr(runner,'_effective_config',lambda *a,**k:{'development':True})
    _,directory,_=runner._prepare_attempt(tmp_path,source,True,2)
    for name in ['run_manifest.json','effective_config.json']:
        assert json.loads((directory/name).read_text())['development_parameter_override']['requested_limit_mps']==2
