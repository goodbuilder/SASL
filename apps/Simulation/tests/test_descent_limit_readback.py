"""Read-only MAVLink parameter evidence, timing, identity and controller wiring."""
from __future__ import annotations

import hashlib
import json
import math
import socket
import threading
import time
import sys
from types import SimpleNamespace

import pytest
from pymavlink import mavutil

from campaigns.stereo_v1_1 import descent_limit_readback as readback


def samples():
    return [dict(t_science_s=t, velocity_world_enu_mps=[0, -5*math.cos(math.radians(20)), up],
                 position_world_enu_m=[0, 400-t, 100], acceleration_world_enu_mps2=[0, 0, 0],
                 heading_deg_clockwise_from_north=180)
            for t, up in [(0, 0), (1, -5*math.sin(math.radians(20))), (2, 0)]]


class Message(SimpleNamespace):
    def get_srcSystem(self): return getattr(self, 'system', 1)
    def get_srcComponent(self): return getattr(self, 'component', 1)


def response(value=1.5, **kwargs):
    return Message(param_id=kwargs.pop('param_id', readback.PARAMETER_NAME),
                   param_type=kwargs.pop('param_type', mavutil.mavlink.MAV_PARAM_TYPE_REAL32),
                   param_value=value, **kwargs)


@pytest.fixture
def harness(monkeypatch):
    clock=[0.0]; queue=[]; sent=[]; events=[]
    monkeypatch.setattr(readback.time,'monotonic',lambda:clock[0])
    monkeypatch.setattr(readback.time,'monotonic_ns',lambda:round(clock[0]*1e9))
    def receive(*,type,blocking,timeout=0):
        assert type=='PARAM_VALUE'
        queue.sort(key=lambda item:item[0])
        end=clock[0]+timeout if blocking else clock[0]
        if queue and queue[0][0]<=end:
            when,msg=queue.pop(0);clock[0]=max(clock[0],when);return msg
        clock[0]=end
        return None
    master=SimpleNamespace(target_system=1,target_component=1,
        mav=SimpleNamespace(param_request_read_send=lambda *args:sent.append(args)),recv_match=receive)
    def run(**kwargs):
        return readback.read_descent_parameter(master,emit=lambda event,**data:events.append((event,data)),**kwargs)
    return SimpleNamespace(clock=clock,queue=queue,sent=sent,events=events,master=master,run=run)


def test_exact_enu_sign_and_observed_limit_comparison():
    required=readback.reference_descent_requirement(samples())
    assert required['required_peak_down_mps']==pytest.approx(1.7101007166283435)
    assert required['peak_reference_time_s']==1
    report=readback.compare_descent_limit(samples(),dict(status='READ',value_mps=1.5))
    assert report['comparison_status']=='LIMIT_BELOW_REFERENCE'
    assert report['limit_margin_mps']==pytest.approx(-.2101007166283435)
    assert readback.compare_descent_limit(samples(),dict(status='READ',value_mps=5))['comparison_status']=='REFERENCE_WITHIN_LIMIT'
    assert readback.compare_descent_limit(samples(),dict(status='TIMEOUT',value_mps=None))['comparison_status']=='UNVERIFIED'
    ascent=samples();ascent[1]['velocity_world_enu_mps'][2]=2
    assert readback.reference_descent_requirement(ascent)['required_peak_down_mps']==0


def test_fresh_target_exact_id_and_real32_are_required(harness):
    h=harness
    h.queue.extend([(0,response(5)),(.01,response(8,system=2)),(.02,response(8,component=2)),
                    (.03,response(9,param_id='MPC_Z_VEL_MAX_UP')), (.04,response(1.5,param_id=b'MPC_Z_VEL_MAX_DN\x00'))])
    result=h.run()
    assert h.sent==[(1,1,b'MPC_Z_VEL_MAX_DN',-1)]
    assert result['status']=='READ' and result['value_mps']==1.5
    assert result['discarded_buffered_responses']==1
    assert result['ignored_responses']=={'wrong_source':2,'wrong_parameter':1}
    assert result['response_host_monotonic_ns']>result['request_host_monotonic_ns']
    assert not result['parameter_write_performed']


@pytest.mark.parametrize('value',[float('nan'),float('inf'),0,-1])
def test_invalid_value_is_unverified_and_json_safe(harness,value):
    harness.queue.append((.01,response(value)))
    result=harness.run()
    assert result['status']=='INVALID_VALUE' and result['value_mps'] is None
    assert readback.compare_descent_limit(samples(),result)['comparison_status']=='UNVERIFIED'
    json.dumps(result,allow_nan=False)


def test_wrong_parameter_type_is_not_reinterpreted_as_float(harness):
    harness.queue.append((.01,response(1.5,param_type=mavutil.mavlink.MAV_PARAM_TYPE_INT32)))
    assert harness.run()['status']=='INVALID_TYPE'


def test_timeout_is_bounded_and_never_falls_back_to_config(harness):
    result=harness.run(attempts=2,timeout_s=.25)
    assert result['status']=='TIMEOUT' and result['value_mps'] is None
    assert len(harness.sent)==2
    assert harness.clock[0]==pytest.approx(.5)


def test_cancel_preserves_evidence_before_further_request(harness):
    def stop():
        if harness.clock[0]>=.1:raise KeyboardInterrupt()
    result=harness.run(check_stop=stop)
    assert result['status']=='CANCELLED'
    assert len(harness.sent)==1
    assert harness.events[-1][0]=='descent_limit_read_finished'


def test_transport_failure_and_invalid_target_are_distinguished(harness):
    harness.master.mav.param_request_read_send=lambda *_: (_ for _ in ()).throw(OSError('disconnected'))
    assert harness.run()['status']=='IO_ERROR'
    harness.master.target_system=0
    with pytest.raises(ValueError,match='identified'):
        harness.run()


@pytest.mark.parametrize('cancel_during_receive',[False,True])
def test_response_cannot_override_deadline_or_cancellation_after_receive(harness,cancel_during_receive):
    h=harness
    def receive(*,type,blocking,timeout=0):
        if not blocking:return None
        h.clock[0]=.05 if cancel_during_receive else .30
        return response()
    h.master.recv_match=receive
    def stop():
        if cancel_during_receive and h.clock[0]>=.05:raise KeyboardInterrupt()
    result=h.run(attempts=1,timeout_s=.25,check_stop=stop)
    assert result['status']==('CANCELLED' if cancel_during_receive else 'TIMEOUT')
    assert result['value_mps'] is None


def test_actual_udp_mavlink_read_request_and_response_without_writes():
    reservation=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    reservation.bind(('127.0.0.1',0));port=reservation.getsockname()[1];reservation.close()
    receiver=mavutil.mavlink_connection(f'udpin:127.0.0.1:{port}',source_system=255)
    peer=mavutil.mavlink_connection(f'udpout:127.0.0.1:{port}',source_system=1,source_component=1)
    seen=[];failures=[]
    def serve():
        try:
            peer.mav.heartbeat_send(mavutil.mavlink.MAV_TYPE_QUADROTOR,mavutil.mavlink.MAV_AUTOPILOT_PX4,0,0,3)
            msg=peer.recv_match(blocking=True,timeout=2)
            assert msg is not None
            seen.append(msg.get_type())
            assert msg.get_type()=='PARAM_REQUEST_READ'
            assert msg.param_id==readback.PARAMETER_NAME and msg.param_index==-1
            assert (msg.target_system,msg.target_component)==(1,1)
            peer.mav.param_value_send(b'MPC_Z_VEL_MAX_DN',1.5,mavutil.mavlink.MAV_PARAM_TYPE_REAL32,1,0)
        except BaseException as exc:failures.append(exc)
    worker=threading.Thread(target=serve)
    try:
        worker.start()
        heartbeat=receiver.wait_heartbeat(timeout=2)
        assert heartbeat is not None
        # The production wait_heartbeat helper explicitly binds both IDs.
        receiver.target_system=heartbeat.get_srcSystem()
        receiver.target_component=heartbeat.get_srcComponent()
        result=readback.read_descent_parameter(receiver,attempts=1,timeout_s=2)
        worker.join(3)
        assert not worker.is_alive() and not failures,failures
        assert result['status']=='READ' and result['value_mps']==1.5
        assert seen==['PARAM_REQUEST_READ']
    finally:
        worker.join(3)
        peer.close();receiver.close()


@pytest.mark.parametrize('cancel',[False,True])
def test_standalone_heartbeat_failure_still_saves_unverified_report(monkeypatch,tmp_path,cancel):
    import campaigns.stereo_v1_1.flight_controller  # Makes the existing heartbeat helper importable.
    import px4_auto_mission
    reference=tmp_path/'reference.json';reference.write_text(json.dumps({'samples':samples()}))
    target=tmp_path/'report.json';closed=[]
    monkeypatch.setattr(sys,'argv',['probe','--reference-json',str(reference),'--report',str(target)])
    monkeypatch.setattr(readback.mavutil,'mavlink_connection',lambda *a,**k:SimpleNamespace(close=lambda:closed.append(True)))
    def unavailable(*_):
        if cancel:raise KeyboardInterrupt('cancelled')
        raise RuntimeError('no PX4 heartbeat')
    monkeypatch.setattr(px4_auto_mission,'wait_heartbeat',unavailable)
    assert readback.main()==(130 if cancel else 2)
    report=json.loads(target.read_text())
    assert report['comparison_status']=='UNVERIFIED'
    assert report['readback']['status']==('CANCELLED' if cancel else 'TARGET_UNAVAILABLE')
    assert report['readback']['value_mps'] is None and closed==[True]


@pytest.mark.parametrize('status,value',[('READ',1.5),('TIMEOUT',None),('CANCELLED',None)])
def test_controller_persists_comparison_before_preflight_or_any_arm(monkeypatch,tmp_path,status,value):
    from campaigns.stereo_v1_1 import flight_controller as controller
    from campaigns.stereo_v1_1.trajectory_contract import WorldEnu
    calls=[]
    master=SimpleNamespace(close=lambda:calls.append('master_close'))
    bridge=SimpleNamespace(set_clock_handler=lambda *_:None,close=lambda:calls.append('bridge_close'))
    heartbeat=SimpleNamespace(start=lambda:calls.append('heartbeat_start'),stop=lambda:calls.append('heartbeat_stop'))
    monkeypatch.setattr(controller,'RosObservationBridge',lambda *_:bridge)
    monkeypatch.setattr(controller.mavutil,'mavlink_connection',lambda *args,**kwargs:master)
    monkeypatch.setattr(controller,'wait_heartbeat',lambda *_:calls.append('connected'))
    monkeypatch.setattr(controller,'GcsHeartbeat',lambda *_:heartbeat)
    def get_value(*args,**kwargs):
        calls.append('read_parameter');return dict(status=status,value_mps=value,parameter_write_performed=False)
    monkeypatch.setattr(controller,'read_descent_parameter',get_value)
    def origin(*args):
        assert (tmp_path/'descent_limit_readback.json').is_file()
        calls.append('origin')
        return WorldEnu(0,0,0),SimpleNamespace(simulation_epoch=0,simulation_time_ns=0),{}
    monkeypatch.setattr(controller,'_collect_origin',origin)
    for name in ['set_mode','arm','arm_with_offboard_stream','send_position_yaw']:
        monkeypatch.setattr(controller,name,lambda *a,**kw:pytest.fail('flight command in no-flight readback'))
    args=SimpleNamespace(setpoint_hz=50,entry_timeout_s=10,entry_lead_m=5,land_timeout_s=10,
                         connect='test',heartbeat_timeout_s=1,preflight_only=True,protocol_version='1.2')
    log=controller.AttemptLog(tmp_path,'G0-P0-R01','a01')
    if status=='CANCELLED':
        with pytest.raises(KeyboardInterrupt):controller._fly(args,samples(),log)
        assert 'origin' not in calls
        log.finish('failed')
    else:
        result=controller._fly(args,samples(),log)
        assert result['controller_status']=='preflight_complete'
        assert calls.index('read_parameter')<calls.index('origin')
        log.finish(result['controller_status'])
    payload=json.loads((tmp_path/'descent_limit_readback.json').read_text())
    assert payload['comparison_status']==('LIMIT_BELOW_REFERENCE' if status=='READ' else 'UNVERIFIED')
    final=json.loads((tmp_path/'controller_result.json').read_text())
    assert final['descent_limit_readback']['sha256']==hashlib.sha256((tmp_path/'descent_limit_readback.json').read_bytes()).hexdigest()
    assert 'master_close' in calls and 'bridge_close' in calls and 'heartbeat_stop' in calls
