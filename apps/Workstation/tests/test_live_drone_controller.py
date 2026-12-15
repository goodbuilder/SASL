"""Live Start -> callbacks -> background fit/new-pair error -> Stop -> file."""
from copy import deepcopy
import time
import json
from PyQt5 import QtCore,QtWidgets
import pytest
from Workstation.tests.test_drone_gnss_calibration import synthetic_dataset
from Workstation.tests.test_live_drone_session import initial,gps_packet,pair_packet,IDENTITY
from Workstation.controllers.live_drone_calibration_controller import LiveDroneCalibrationController
from Workstation.workstation_core.drone_gnss_calibration import load_profile


def make_controller(tmp_path):
    d=synthetic_dataset();clock=[d['track']['times'][0]];source={'ready':True,'identity':dict(IDENTITY),'fix':6,'age_s':0.,'receiver':'GPS1'};events=[]
    owner=LiveDroneCalibrationController(read_initial=lambda:initial(d),read_source=lambda:deepcopy(source),
        make_gps_packet=deepcopy,make_pair_packet=deepcopy,acquire_detection=lambda token:events.append(('acquire',token)),
        release_detection=lambda token:events.append(('release',token)),profile_root=tmp_path/'owned',on_use=lambda p:events.append(('use',p['profile_id'])),now=lambda:clock[0])
    return owner,d,clock,source,events


def wait_until(predicate,owner,timeout=5):
    deadline=time.monotonic()+timeout
    while not predicate() and time.monotonic()<deadline:
        QtWidgets.QApplication.processEvents();owner.tick();QtCore.QThread.msleep(2)
    assert predicate(),owner.snapshot()['status']


def stream(owner,d,clock):
    events=[]
    for t,x in zip(d['track']['times'][::10],d['track']['points_ned_m'][::10]):events.append((t,0,gps_packet(t,x,d['origin_gps'])))
    for row in d['observations']:events.append((max(row['left_time_s'],row['right_time_s']),1,pair_packet(row,d)))
    started=False
    for t,kind,p in sorted(events,key=lambda e:(e[0],e[1])):
        clock[0]=t
        if not started and t>=d['observations'][0]['left_time_s']-.5:
            owner.submit('start');assert owner.snapshot()['state']=='COLLECTING';started=True
        if kind==0:owner.observe_gps('drone',p)
        else:owner.observe_pair(p)
        owner.tick();QtWidgets.QApplication.processEvents()


def test_live_stream_automatically_updates_model_and_saves_after_stop(tmp_path):
    owner,d,clock,source,events=make_controller(tmp_path)
    try:
        stream(owner,d,clock)
        wait_until(lambda:bool(owner.snapshot()['training']['model_id']),owner)
        snap=owner.snapshot();assert snap['counts']['accepted']==79
        assert not snap['can_save'] and not any(x[0]=='use' for x in events)
        assert snap['reference']['valid'],snap['reference']
        assert snap['reference']['pair_id']=='79' and snap['reference']['position_error_m']<5.
        owner.submit('stop');assert owner.snapshot()['state']=='STOPPING'
        clock[0]+=2.;owner.tick()
        wait_until(lambda:owner.snapshot()['state']=='STOPPED' and owner._job is None,owner)
        assert owner.snapshot()['can_save']
        output=tmp_path/'calibration.json';owner.submit('save',{'path':str(output)})
        profile=load_profile(output)
        assert profile['validation']['train_count']==47 and profile['validation']['test_count']==32
        import base64,zlib,hashlib
        raw=zlib.decompress(base64.b64decode(profile['live_capture_evidence']['data']))
        assert hashlib.sha256(raw).hexdigest()==profile['live_capture_evidence']['sha256']
        captured=json.loads(raw);assert len(captured['observations'])==79 and captured['live_gnss_records']
        assert profile['cameras']['left']['camera_matrix'][0][0]==pytest.approx(8080,rel=.002)
        assert sum(e[0]=='acquire' for e in events)==1 and sum(e[0]=='release' for e in events)==1
        assert owner.active_profile() is None
        owner.submit('use');assert owner.active_profile()['profile_sha256']==profile['profile_sha256']
        assert sum(e[0]=='use' for e in events)==1
    finally:owner.shutdown();QtWidgets.QApplication.processEvents()


def test_source_loss_and_generation_change_never_publish_foreign_observations(tmp_path):
    owner,d,clock,source,events=make_controller(tmp_path)
    try:
        owner.submit('start');source['ready']=False;source['reason']='기체 수신 중단';owner.tick()
        assert '중단' in owner.snapshot()['status']
        owner.observe_pair(pair_packet(d['observations'][0],d));assert owner.snapshot()['counts']['collected']==0
        source['ready']=True;p=gps_packet(clock[0],[1,2,3],d['origin_gps']);p['source_identity']['generation']=2
        owner.observe_gps('drone',p);owner.tick();assert owner.snapshot()['state']=='ERROR'
        assert any(x[0]=='release' for x in events)
        assert owner.active_profile() is None
    finally:owner.shutdown();QtWidgets.QApplication.processEvents()


def test_start_stop_no_hidden_measurement_and_no_file_input_required(tmp_path):
    owner,d,clock,source,events=make_controller(tmp_path)
    try:
        owner.submit('start');assert owner.snapshot()['state']=='COLLECTING'
        owner.submit('start');assert owner.snapshot()['state']=='COLLECTING'
        owner.observe_gps('drone_GPS2',gps_packet(clock[0],[1,2,3],d['origin_gps']))
        assert not owner._session.gnss
        owner.submit('stop');clock[0]+=2.;owner.tick();assert owner.snapshot()['state']=='STOPPED'
        assert not owner.snapshot()['can_save']
        assert [e[0] for e in events]==['acquire','release']
    finally:owner.shutdown();QtWidgets.QApplication.processEvents()


def test_shutdown_exposes_and_drains_live_resources(tmp_path):
    owner,d,clock,source,events=make_controller(tmp_path)
    owner.submit('start');assert owner.resource_inventory()['live_drone_calibration_timer'].isActive()
    assert owner.shutdown();assert not owner.resource_inventory()['live_drone_calibration_timer'].isActive()
    assert [e[0] for e in events]==['acquire','release']


def test_calibration_waits_for_actual_detector_readiness(tmp_path):
    owner,d,clock,source,events=make_controller(tmp_path);capture={'state':'STARTING'};owner._read_capture=lambda:capture
    try:
        owner.submit('start');assert owner.snapshot()['state']=='STARTING'
        assert owner.snapshot()['counts']['collected']==0
        capture['state']='LIVE';owner.tick();assert owner.snapshot()['state']=='COLLECTING'
    finally:owner.shutdown();QtWidgets.QApplication.processEvents()


def test_shutdown_cancels_pending_fit_without_publishing_late_result(tmp_path,monkeypatch):
    import threading
    from Workstation.controllers import live_drone_calibration_controller as module
    owner,d,clock,source,events=make_controller(tmp_path);entered=threading.Event()
    def pending(dataset,cancel=None):
        entered.set()
        while not cancel():time.sleep(.001)
        raise RuntimeError('cancelled')
    monkeypatch.setattr(module.math_core,'fit_dataset',pending)
    try:
        stream(owner,d,clock);assert entered.wait(1)
        assert owner.shutdown(timeout_ms=1000)
        QtWidgets.QApplication.processEvents()
        assert owner.active_profile() is None
        job=owner.resource_inventory()['live_drone_calibration_fit_worker']
        assert job is None or not job.isRunning()
    finally:owner.shutdown();QtWidgets.QApplication.processEvents()
