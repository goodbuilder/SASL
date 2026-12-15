"""Calibration detection leases must not implicitly start Measurement/recording."""
from types import SimpleNamespace
import pytest
from Workstation.camera_runtime.calibration_detection import CalibrationDetectionConsumer, CalibrationDetectionPorts


def rig(**overrides):
    state=dict(run_state='IDLE',camera_connected=False,detection_enabled=False,
        both_detection_streams=False,partial_streams=False,pending_start=False,
        manual_recording=False,recording_active=False,stus_active=False,
        busy_reason='',shutdown=False)
    state.update(overrides);calls=[]
    def start():
        calls.append('detection');state.update(camera_connected=True,detection_enabled=True,both_detection_streams=True);return True
    def preview():
        calls.append('preview');state.update(camera_connected=True,detection_enabled=False,both_detection_streams=False);return True
    def stop():
        calls.append('stop');state.update(camera_connected=False,detection_enabled=False,both_detection_streams=False);return True
    owner=CalibrationDetectionConsumer(CalibrationDetectionPorts(lambda:dict(state),start,preview,stop))
    return owner,state,calls


def test_idle_calibration_starts_detection_without_measurement_or_recording():
    owner,state,calls=rig()
    row=owner.acquire('calibration-1')
    assert calls==['detection'] and row['state']=='LIVE'
    assert state['run_state']=='IDLE' and not state['recording_active']
    assert row['measurement_started'] is False and row['recording_started'] is False
    assert owner.release('calibration-1')['last_release']=='owned_camera_stop_complete'
    assert calls==['detection','stop']


def test_existing_preview_is_restored_and_same_token_is_idempotent():
    owner,state,calls=rig(camera_connected=True)
    owner.acquire('a');owner.acquire('a')
    assert calls==['detection']
    owner.release('a');owner.release('a')
    assert calls==['detection','preview']
    assert state['camera_connected'] and not state['detection_enabled']


def test_running_measurement_can_be_observed_passively_without_camera_mutation():
    owner,state,calls=rig(run_state='RUNNING',camera_connected=True,detection_enabled=True,
                          both_detection_streams=True,recording_active=True)
    assert owner.acquire('a')['passive']
    owner.release('a')
    assert not calls
    assert state['recording_active'] and state['detection_enabled']


def test_existing_idle_detector_is_passive_and_left_running():
    owner,state,calls=rig(camera_connected=True,detection_enabled=True,both_detection_streams=True)
    owner.acquire('a');owner.release('a')
    assert calls==[] and state['detection_enabled']


@pytest.mark.parametrize('state',[{'run_state':'QUEUED'},{'run_state':'STARTING'},{'run_state':'STOPPING'},
    {'run_state':'RUNNING'},{'pending_start':True},{'stus_active':True},{'busy_reason':'zoom changing'},
    {'manual_recording':True},{'recording_active':True},{'partial_streams':True},{'shutdown':True}])
def test_unsafe_state_rejects_without_mutation(state):
    owner,_,calls=rig(**state)
    with pytest.raises(RuntimeError):owner.acquire('a')
    assert calls==[] and not owner.snapshot()['active']


def test_new_measurement_taking_over_preserves_new_mode_on_release():
    owner,state,calls=rig(camera_connected=True)
    owner.acquire('a');state['run_state']='RUNNING';state['recording_active']=True
    owner.release('a')
    assert calls==['detection'] and state['detection_enabled']


def test_later_operator_stop_is_not_undone_and_missing_input_does_not_restart():
    owner,state,calls=rig(camera_connected=True)
    owner.acquire('a');owner.external_intent('stop_yolo_streams')
    state.update(camera_connected=False,detection_enabled=False,both_detection_streams=False)
    assert owner.snapshot()['state']=='INPUT_UNAVAILABLE'
    assert not owner.snapshot()['restore_allowed']
    owner.release('a')
    assert calls==['detection'] and not state['camera_connected']


def test_tokens_prevent_release_of_someone_elses_camera_mode():
    owner,_,calls=rig()
    owner.acquire('a')
    with pytest.raises(RuntimeError):owner.acquire('b')
    with pytest.raises(RuntimeError):owner.release('b')
    assert owner.snapshot()['owner_token']=='a' and calls==['detection']


def test_rejected_start_does_not_leave_a_lease():
    calls=[]
    owner=CalibrationDetectionConsumer(CalibrationDetectionPorts(lambda:{},lambda:False,lambda:calls.append('preview'),lambda:calls.append('stop')))
    with pytest.raises(RuntimeError,match='rejected'):owner.acquire('a')
    assert not owner.snapshot()['active'] and not calls


class Control:
    def __init__(self):self.values=[]
    def setEnabled(self,value):self.values.append(value)
    def setText(self,value):self.values.append(value)


def controller_fixture():
    from Workstation.controllers.camera_stream_controller import CameraStreamLifecycleController
    run={'state':'IDLE'};confirm=[];starts=[]
    pane=lambda:SimpleNamespace(worker=object(),thread=None,detection_stream_active=False)
    panel=SimpleNamespace(camera_connected=True,yolo_enabled=False,left_pane=pane(),right_pane=pane(),
        measurement_run_snapshot=lambda:dict(run),_session_recording_active=lambda:False,
        _manual_recording_active=False,_pending_camera_start=None,
        _refresh_session_toggle_buttons=lambda:None,_refresh_operation_header=lambda:None,
        start_button=Control(),camera_connect_button=Control(),camera_connection_label=Control(),
        confirm_measurement_running=lambda sides:confirm.append(sides),
        start_automatic_session_recording=lambda:pytest.fail('calibration must not start recording'),
        begin_measurement_run=lambda:pytest.fail('calibration must not start Measurement'),
        _log=lambda message:None)
    c=CameraStreamLifecycleController(panel)
    c._cancel_camera_start_readiness=lambda:None
    def start(*,enable_detection,switch_to_depth):
        starts.append((enable_detection,switch_to_depth))
        panel.left_pane.detection_stream_active=enable_detection
        panel.right_pane.detection_stream_active=enable_detection
        c._confirm_camera_start_readiness({'enable_detection':enable_detection},('left','right'))
        return True
    c._start_camera_streams=start
    return c,panel,run,starts,confirm


def test_production_controller_owned_start_skips_measurement_ack_and_restores_preview():
    c,panel,run,starts,confirm=controller_fixture()
    assert c.acquire_calibration_detection('owned')['state']=='LIVE'
    assert starts==[(True,False)] and confirm==[] and run['state']=='IDLE'
    c.release_calibration_detection('owned')
    assert starts==[(True,False),(False,False)] and confirm==[]
    assert panel.camera_connected and not panel.yolo_enabled


def test_normal_measurement_start_ack_is_preserved():
    c,panel,run,starts,confirm=controller_fixture();run['state']='STARTING'
    c._confirm_camera_start_readiness({'enable_detection':True},('left','right'))
    assert confirm==[('left','right')]


def test_production_passive_measurement_observer_does_not_restart_streams():
    c,panel,run,starts,confirm=controller_fixture();run['state']='RUNNING'
    panel.yolo_enabled=True;panel.left_pane.detection_stream_active=True;panel.right_pane.detection_stream_active=True
    assert c.acquire_calibration_detection('passive')['passive']
    c.release_calibration_detection('passive')
    assert starts==[] and confirm==[] and panel.yolo_enabled


def test_live_flags_do_not_override_pending_frame_readiness():
    from Workstation.camera_runtime.calibration_detection import CalibrationDetectionConsumer,CalibrationDetectionPorts
    state={'camera_connected':True,'detection_enabled':True,'both_detection_streams':True,'run_state':'IDLE'}
    owner=CalibrationDetectionConsumer(CalibrationDetectionPorts(read_state=lambda:state,start_detection=lambda:True,restore_preview=lambda:True,stop_owned_streams=lambda:True))
    assert owner.acquire('cal')['state']=='LIVE'
    state['pending_start']=True;assert owner.snapshot()['state']=='STARTING'
    state['pending_start']=False;state['stus_active']=True;assert owner.snapshot()['state']=='CLOCK_TRANSITION'
