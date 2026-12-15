"""Full live-window software workflow using timed GNSS/YOLO producer events.

External receivers/cameras are simulated. No BIN or saved Measurement is read.
Production UI, source adapter, observer forwarding, session, worker, export and
profile runtime read port run unchanged.
"""
from copy import deepcopy
from types import SimpleNamespace
from pathlib import Path
import time,os,json,sys
from PyQt5 import QtCore,QtGui,QtWidgets
from Workstation.tests.test_drone_gnss_calibration import synthetic_dataset
from Workstation.tests.test_live_drone_session import gps_packet
from Workstation.tests.workstation_test_support import _FakeBackend
from Workstation.application.main_window import WorkstationMainWindow
from Workstation.application.standalone_gui import WirisStereoDistancePanel
from Workstation.controllers.live_drone_calibration_controller import LiveDroneCalibrationController
from Workstation.workstation_core.live_drone_inputs import LiveDroneInputs
from Workstation.workstation_core.rtk_geometry import GpsPositionState
from Workstation.workstation_core.stereo import DetectionObservation
from Workstation.workstation_core.drone_gnss_calibration import load_profile


class Producer(QtCore.QObject):
    frame_changed=QtCore.pyqtSignal(str,QtGui.QImage,object)
    detection_changed=QtCore.pyqtSignal(str,object)
    stats_changed=QtCore.pyqtSignal(str,object)


class Host(QtWidgets.QWidget):
    observe_live_drone_calibration_gps=WirisStereoDistancePanel.observe_live_drone_calibration_gps
    observe_live_drone_calibration_pair=WirisStereoDistancePanel.observe_live_drone_calibration_pair
    workstation_drone_gnss_calibration_profile=WirisStereoDistancePanel.workstation_drone_gnss_calibration_profile
    def _live_drone_calibration_controller(self):return self._live_drone_calibration_controller_owner


def test_watch_live_move_drone_update_then_stop_save_and_use(tmp_path,monkeypatch):
    qt_errors=[]
    monkeypatch.setattr(sys,'excepthook',lambda typ,value,tb:qt_errors.append(str(value)))
    d=synthetic_dataset();clock=[d['track']['times'][0]];events=[];state={}
    health=SimpleNamespace(identity_verified=True,listener_open=True,listener_opened_monotonic_s=clock[0]-1,
        endpoint='synthetic-drone-link',connection_generation=1,observed_system_id=3,observed_component_id=1)
    def gps_state(t,point,camera='drone'):
        geo=gps_packet(t,point,d['origin_gps'])
        return GpsPositionState(camera=camera,namespace='synthetic-drone-link',timestamp_s=t,topic='mavlink/GPS_RAW_INT',
            latitude_deg=geo['latitude_deg'],longitude_deg=geo['longitude_deg'],altitude_m=geo['altitude_m'],fix_type=6,
            mavlink_source_system=3 if camera=='drone' else 1,mavlink_source_component=1,mavlink_message_id=24)
    state['gps']=gps_state(clock[0],d['track']['points_ned_m'][0])
    def cameras():return tuple(gps_state(clock[0],d['observations'][0][s+'_center_ned_m'],s) for s in ('left','right'))
    k_snapshot={'profile':deepcopy(d['cameras']), 'camera_evidence':{s:{'frame_width_px':1280,'frame_height_px':720,'zoom_index':8,'camera_serial':s+'-fixture'} for s in ('left','right')}}
    inputs=LiveDroneInputs(read_intrinsics=lambda:deepcopy(k_snapshot),read_camera_gps=cameras,
        read_drone_gps=lambda:state['gps'],read_health=lambda:health,read_status=lambda:{'position':{'frozen':None}},now=lambda:clock[0])
    host=Host();owner=LiveDroneCalibrationController(read_initial=inputs.initial,read_source=inputs.source,
        make_gps_packet=inputs.gps_packet,make_pair_packet=inputs.pair_packet,
        acquire_detection=lambda token:events.append(('acquire',token)),release_detection=lambda token:events.append(('release',token)),
        profile_root=tmp_path/'owned',on_use=lambda p:events.append(('use',p['profile_id'])),now=lambda:clock[0],parent=host)
    host._live_drone_calibration_controller_owner=owner
    backend=_FakeBackend();backend.owner_widget=host
    producers={s:Producer() for s in ('left','right')}
    for s,p in producers.items():setattr(backend.panel,s+'_pane',p)
    window=WorkstationMainWindow(backend=backend)
    def wait(predicate):
        deadline=time.monotonic()+5
        while not predicate() and time.monotonic()<deadline:
            owner.tick();QtWidgets.QApplication.processEvents();QtCore.QThread.msleep(2)
        assert predicate(),owner.snapshot()['status']
    try:
        pane=window.calibration.live_drone_pane
        assert not hasattr(pane,'measurement_edit') and not hasattr(pane,'gnss_edit')
        window.navigation.select_context('tasks.calibration');window.calibration.simple_calibration_tabs.setCurrentWidget(pane)
        window.resize(1366,768);window.show();QtWidgets.QApplication.processEvents()
        timeline=[]
        for t,x in zip(d['track']['times'][::10],d['track']['points_ned_m'][::10]):timeline.append((t,0,x))
        for row in d['observations']:timeline.append((row['left_time_s'],1,row))
        started=False
        for t,kind,payload in sorted(timeline,key=lambda x:(x[0],x[1])):
            clock[0]=t
            if not started and t>=d['observations'][0]['left_time_s']-.5:
                pane.start_button.click();assert owner.snapshot()['state']=='COLLECTING',owner.snapshot()['status'];started=True
            if kind==0:
                state['gps']=gps_state(t,payload);host.observe_live_drone_calibration_gps('drone',state['gps'])
            else:
                detections={}
                for side in ('left','right'):
                    u,v=payload[side+'_uv'];meta={'app_receive_monotonic_ns':int(round(t*1e9)),
                        'source_native_frame_id':side+':1:'+payload['id'],'native_width':1280,'native_height':720,
                        'stream_generation':1,'rtp_ssrc':2,'clock_epoch_id':'fixture','capture_zoom_index':8,'camera_serial':side+'-fixture'}
                    det=DetectionObservation(camera=side,timestamp_s=t,width=1280,height=720,x1=u-3,y1=v-3,x2=u+3,y2=v+3,confidence=.9,class_id=1,timestamp_metadata=meta)
                    detections[side]=det
                    image=QtGui.QImage(1280,720,QtGui.QImage.Format_RGB888);image.fill(QtGui.QColor('#304550'))
                    paint=QtGui.QPainter(image);paint.setPen(QtGui.QPen(QtGui.QColor('white'),2));paint.drawEllipse(QtCore.QPointF(u,v),5,3);paint.end()
                    producers[side].frame_changed.emit(side,image,meta)
                    producers[side].detection_changed.emit(side,det)
                host.observe_live_drone_calibration_pair(SimpleNamespace(pair=SimpleNamespace(**detections),policy_revision=1))
            owner.tick();QtWidgets.QApplication.processEvents()
        wait(lambda:owner.snapshot()['training']['model_id'] is not None)
        pane.refresh();assert owner.snapshot()['reference']['valid'],owner.snapshot()['reference']
        assert pane.previews['left']._image is not None
        assert host.workstation_drone_gnss_calibration_profile() is None
        assert not any(e[0]=='use' for e in events)
        pane.stop_button.click();clock[0]+=2.;owner.tick();wait(lambda:owner.snapshot()['state']=='STOPPED' and owner._job is None)
        pane.refresh();assert pane.save_button.isEnabled()
        QtWidgets.QApplication.processEvents()
        viewport=window.workspace_scrolls['calibration'].viewport()
        bottom=pane.reference_table.mapTo(viewport,QtCore.QPoint(0,pane.reference_table.height())).y()
        assert bottom<=viewport.height(),(bottom,viewport.height())
        output=tmp_path/'live-calibration.json'
        monkeypatch.setattr(QtWidgets.QFileDialog,'getSaveFileName',lambda *a,**kw:(str(output),'JSON'))
        pane.save_button.click();profile=load_profile(output)
        assert profile['validation']['test_count']>=8
        assert not hasattr(host,'active_intrinsics')
        assert not qt_errors,qt_errors
        pane.details_toggle.setChecked(True);pane.reuse_group.setChecked(True)
        QtWidgets.QApplication.processEvents();assert pane.use_button.isVisible()
        pane.use_button.click()
        assert host.workstation_drone_gnss_calibration_profile()['profile_sha256']==profile['profile_sha256']
        # Stop changes calibration ownership, not the view's live subscription.
        blue=QtGui.QImage(1280,720,QtGui.QImage.Format_RGB888);blue.fill(QtGui.QColor('blue'))
        producers['left'].frame_changed.emit('left',blue,{});assert pane.previews['left']._image.pixelColor(0,0)==QtGui.QColor('blue')
        evidence=os.environ.get('WORKSTATION_LIVE_DRONE_UI_EVIDENCE')
        if evidence:
            folder=Path(evidence);folder.mkdir(parents=True,exist_ok=True);pane.reuse_group.setChecked(False);pane.details_toggle.setChecked(False)
            window.setWindowTitle('합성 실시간 입력 검증 · 실제 기체 연결 아님');QtWidgets.QApplication.processEvents()
            pane._text(pane.status_label,'합성 실시간 입력 검증 · 실제 기체/카메라 연결 아님')
            window.grab().save(str(folder/'live-window.png'))
            (folder/'live-workflow.json').write_text(json.dumps({'state':owner.snapshot()['state'],'counts':owner.snapshot()['counts'],'validation':profile['validation'],'reference':owner.snapshot()['reference'],'source':owner.snapshot()['source'],'events':[e[0] for e in events]},indent=2,ensure_ascii=False))
    finally:
        owner.shutdown();window.close();window.deleteLater();QtWidgets.QApplication.processEvents()
