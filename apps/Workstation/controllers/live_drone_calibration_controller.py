"""Live calibration session/controller over narrow source and camera lease ports.

One CPU fit runs at a time; later observations coalesce into the next request.
Live preview/inference stays with the existing camera owner. Trial models never
mutate global K,D or the active saved-profile Method. No file/BIN import workflow.
"""
from __future__ import annotations
import copy
import base64
import zlib
import hashlib
import json
import os
from pathlib import Path
import threading
import time
import uuid
from collections import deque
from PyQt5 import QtCore
from Workstation.workstation_core.live_drone_session import LiveDroneSession
from Workstation.workstation_core import drone_gnss_calibration as math_core
from Workstation.workstation_core.run_evidence import canonical_json_bytes

_LIVE_THREADS=set()


class _FitJob(QtCore.QThread):
    result_ready=QtCore.pyqtSignal(str,int,object,str)
    def __init__(self,generation,revision,dataset):
        super().__init__();self.generation=generation;self.revision=revision;self.dataset=dataset;self.cancel=threading.Event()
    def run(self):
        result=None;error=''
        try:
            result=math_core.fit_dataset(self.dataset,cancel=self.cancel.is_set)
            # A live-only session may never have an ordinary Measurement
            # record. Preserve its exact frozen inputs in the same portable
            # file, compressed to keep runtime profile snapshots small.
            evidence=canonical_json_bytes(self.dataset)
            result['live_capture_evidence']={'encoding':'zlib+base64-json','sha256':hashlib.sha256(evidence).hexdigest(),
                'data':base64.b64encode(zlib.compress(evidence)).decode('ascii')}
            result.pop('profile_sha256',None)
            result['profile_sha256']=hashlib.sha256(canonical_json_bytes(result)).hexdigest()
        except Exception as exc:error=str(exc)
        self.result_ready.emit(self.generation,self.revision,result,error)


class LiveDroneCalibrationController(QtCore.QObject):
    changed=QtCore.pyqtSignal()
    def __init__(self,*,read_initial,read_source,make_gps_packet,make_pair_packet,acquire_detection,release_detection,
                 profile_root,on_use,read_conditions=None,read_capture=lambda: {"state":"LIVE"},now=time.monotonic,parent=None):
        super().__init__(parent)
        self._read_initial=read_initial;self._read_source=read_source;self._gps_packet=make_gps_packet;self._pair_packet=make_pair_packet
        self._read_conditions=read_conditions;self._read_capture=read_capture;self._capture={};self._acquire=acquire_detection;self._release=release_detection;self._profile_root=Path(profile_root);self._on_use=on_use;self._now=now
        self._session=LiveDroneSession();self._pre_gps=deque(maxlen=64);self._source={};self._state='IDLE';self._status='좌우 카메라와 Drone Telemetry를 준비하고 보정 시작을 누르세요.'
        self._token=None;self._job=None;self._outcomes={};self._candidate=None;self._active=None;self._closed=False
        self._last_fit_s=float('-inf');self._last_fit_revision=-1;self._start_deadline=None;self._end_deadline=None;self._final_fit=False
        self._timer=QtCore.QTimer(self);self._timer.setInterval(100);self._timer.timeout.connect(self.tick);self._timer.start()
        self._restore_active()

    def _emit(self):self.changed.emit()

    def submit(self,action,payload=None):
        payload=dict(payload or {})
        if self._closed:return
        try:
            if action=='start':self._start()
            elif action=='stop':self._stop()
            elif action=='save':
                if self._state not in {'STOPPED','ERROR'} or self._job is not None or self._candidate is None:
                    raise ValueError('보정 종료 후 마지막 성공 모델을 저장할 수 있습니다.')
                path=str(payload.get('path') or '').strip()
                if not path:raise ValueError('저장할 보정 파일 이름이 필요합니다.')
                math_core.save_profile(path,self._candidate);math_core.load_profile(path)
                self._status='실시간 보정 파일을 저장했습니다.'
            elif action=='load':
                if self._state not in {'IDLE','STOPPED','ERROR'} or self._token is not None or self._job is not None:raise ValueError('실시간 보정 종료 후 파일을 불러오세요.')
                self._candidate=math_core.load_profile(payload.get('path',''));self._state='STOPPED';self._status='보정 파일을 불러왔습니다. 사용 선택은 별도입니다.'
            elif action=='use':self._use()
            else:raise ValueError('알 수 없는 실시간 보정 명령입니다.')
        except Exception as exc:
            self._status=str(exc)
            if self._token is None and self._state not in {'STOPPING','COLLECTING','STARTING'}:self._state='ERROR'
        self._emit()

    def _start(self):
        if self._state not in {'IDLE','STOPPED','ERROR'} or self._token is not None or self._job is not None:raise ValueError('현재 보정 종료를 기다리세요.')
        source=self._read_source()
        if not source.get('ready'):raise ValueError(source.get('reason') or '비행 드론 GNSS를 기다립니다.')
        token=uuid.uuid4().hex;self._acquire(token);self._token=token
        self._candidate=None;self._state='STARTING';self._start_deadline=self._now()+10.;self._last_fit_revision=-1;self._last_fit_s=float('-inf')
        self._status='기존 카메라에서 실시간 검출 입력을 준비합니다.'
        self._prepare_session()

    def _prepare_session(self):
        if self._state!='STARTING':return
        try:
            if (self._read_capture() or {}).get('state')!='LIVE':
                raise ValueError('좌우 객체 인식 영상이 준비될 때까지 기다립니다.')
            initial=self._read_initial()
        except (ValueError,RuntimeError,KeyError,AttributeError) as exc:
            self._status=str(exc)
            if self._now()>self._start_deadline:
                self._release_lease();self._state='ERROR';self._status='실시간 입력 준비 시간 초과: '+str(exc)
            return
        self._session.start(initial)
        for packet in tuple(self._pre_gps):
            if packet.get('source_identity')==initial['source_identity'] and packet.get('source_ready'):
                self._session.observe_gps(packet)
        self._state='COLLECTING';self._status='화면을 보며 드론을 좌우·상하·거리 방향으로 움직여 주세요.'

    def observe_gps(self,camera,gps):
        if camera!='drone' or self._closed:return
        try:packet=copy.deepcopy(self._gps_packet(gps))
        except (AttributeError,TypeError,ValueError,RuntimeError):return
        self._pre_gps.append(packet)
        if packet.get('source_ready') and self._state in {'COLLECTING','STOPPING'}:
            try:self._session.observe_gps(packet)
            except (TypeError,ValueError,RuntimeError) as exc:self._status='GNSS 관측 거절: '+str(exc)

    def observe_pair(self,result):
        if self._state!='COLLECTING' or self._closed:return
        try:
            source=self._read_source()
            if not source.get('ready'):
                self._status=source.get('reason') or '새 비행 드론 GNSS를 기다립니다.';return
            if self._read_conditions is not None and not self._session.check_conditions(self._read_conditions()):return
            self._session.observe_pair(self._pair_packet(result))
        except (AttributeError,TypeError,ValueError,RuntimeError) as exc:self._status='관측 거절: '+str(exc)

    def tick(self):
        if self._closed:return
        try:self._source=copy.deepcopy(self._read_source())
        except Exception as exc:self._source={'ready':False,'reason':str(exc)}
        try:self._capture=dict(self._read_capture() or {})
        except Exception as exc:self._capture={'state':'INPUT_UNAVAILABLE','reason':str(exc)}
        if self._state=='STARTING':self._prepare_session()
        if self._state=='COLLECTING' and self._read_conditions is not None and self._capture.get('state')=='LIVE':
            try:self._session.check_conditions(self._read_conditions())
            except (ValueError,TypeError,RuntimeError) as exc:self._session.invalidate('카메라 조건 확인 실패: '+str(exc))
        if self._state in {'COLLECTING','STOPPING'} and self._session.invalid_reason:
            self._state='ERROR';self._final_fit=False;self._status=self._session.invalid_reason;self._release_lease()
            if self._job is not None:self._job.cancel.set()
        if self._state=='COLLECTING':
            if self._capture.get('state')!='LIVE':
                self._status='좌우 실시간 객체 인식 입력을 기다립니다.'
                self._session.reference={'valid':False,'reason':self._status}
            elif not self._source.get('ready'):
                self._status=self._source.get('reason') or 'GNSS 수신 대기'
                self._session.reference={'valid':False,'reason':self._status}
            else:
                self._status=self._session.status
                if self._now()-self._last_fit_s>=2. and self._session.revision>=self._last_fit_revision+4:self._schedule_fit()
        if self._state=='STOPPING' and self._now()>=self._end_deadline:
            self._session.finish();self._final_fit=True
            if self._job is None:self._schedule_fit(final=True)
        self._emit()

    def _schedule_fit(self,final=False):
        if self._job is not None:return
        if not self._session.can_fit():
            if final:
                self._state='STOPPED';self._final_fit=False
                self._status='보정 종료 · 모델을 만들 충분한 관측/기체 이동이 없습니다.'
            return
        generation=self._session.generation;revision=self._session.revision
        if final and revision==self._last_fit_revision and self._candidate is not None:
            self._state='STOPPED';self._final_fit=False;self._status='보정 종료 · 결과를 확인하고 저장하세요.';return
        job=_FitJob(generation,revision,self._session.dataset());self._job=job;self._last_fit_s=self._now();self._last_fit_revision=revision
        job.result_ready.connect(self._receive,QtCore.Qt.QueuedConnection)
        job.finished.connect(lambda j=job:self._retire(j),QtCore.Qt.QueuedConnection)
        _LIVE_THREADS.add(job);job.start()

    @QtCore.pyqtSlot(str,int,object,str)
    def _receive(self,generation,revision,result,error):
        self._outcomes[(generation,revision)]=(result,error)

    def _retire(self,job):
        _LIVE_THREADS.discard(job)
        outcome=self._outcomes.pop((job.generation,job.revision),(None,'계산 결과가 없습니다.'))
        if self._job is job:self._job=None
        if not self._closed and job.generation==self._session.generation and not self._session.invalid_reason and not job.cancel.is_set():
            result,error=outcome
            if error:self._status='관측을 더 확보하세요: '+error
            else:
                self._candidate=math_core.validate_profile(result);self._session.publish(self._candidate,job.revision)
                self._status='실시간 보정 모델 갱신 · 다음 새 관측에서 GNSS 기준 오차를 확인합니다.'
            if self._final_fit:
                if self._session.revision>job.revision:self._schedule_fit(final=True)
                else:
                    self._final_fit=False;self._state='STOPPED';self._status='보정 종료 · 마지막 성공 모델을 확인하고 저장하세요.' if self._candidate else self._status
        job.deleteLater();self._emit()

    def _stop(self):
        if self._token is None:return
        if self._state=='STARTING':
            self._release_lease();self._state='STOPPED';self._status='보정 시작을 취소했습니다.';return
        self._session.end();self._state='STOPPING';self._end_deadline=self._now()+1.7;self._status=self._session.status
        # GNSS telemetry remains connected; only this consumer's detector mode is released.
        self._release_lease()

    def _release_lease(self):
        if self._token is not None:
            token=self._token;self._token=None;self._release(token)

    def snapshot(self):
        candidate=self._candidate or {};active=self._active or {};validation=candidate.get('validation',{})
        reference=copy.deepcopy(self._session.reference)
        if reference.get('time_s') is not None:reference['age_s']=max(0.,self._now()-reference['time_s'])
        if self._state=='COLLECTING' and reference.get('valid') and (not self._source.get('ready') or self._capture.get('state')!='LIVE' or reference.get('age_s',0)>5.):
            reference={'valid':False,'reason':'현재 비행 드론 GNSS 수신 상태를 확인하세요.'}
        return {'state':self._state,'status':self._status,'source':copy.deepcopy(self._source),
                'can_start':self._state in {'IDLE','STOPPED','ERROR'} and self._job is None and self._token is None,
                'can_stop':self._state in {'STARTING','COLLECTING'},
                'can_save':self._state in {'STOPPED','ERROR'} and self._candidate is not None and self._job is None,
                'can_use':self._state in {'STOPPED','IDLE','ERROR'} and self._candidate is not None and self._job is None,
                'counts':{'collected':len(self._session.observations)+len(self._session.pending)+self._session.rejected,'accepted':len(self._session.observations),'rejected':self._session.rejected,'pending':len(self._session.pending)},
                'training':{'model_id':candidate.get('profile_id'),'sample_count':validation.get('train_count'),'heldout_count':validation.get('test_count'),
                            'reprojection_px':max(validation.get('left_reprojection_px',0.),validation.get('right_reprojection_px',0.)) if validation else None,
                            'range_mae_m':validation.get('range_mae_m'),'position_rmse_m':validation.get('position_rmse_m')},
                'reference':reference,'selected_profile':{'id':candidate.get('profile_id'),'timing_state':'수신 시각 기반 추정'},
                'active_profile':{'id':active.get('profile_id'),'timing_state':'재연결 시 재확인 필요'}}

    def _use(self):
        if self._state not in {'IDLE','STOPPED','ERROR'} or self._token is not None or self._job is not None or self._candidate is None:raise ValueError('보정 종료 후 성공한 파일을 사용하세요.')
        profile=math_core.validate_profile(self._candidate);self._on_use(profile)
        self._profile_root.mkdir(parents=True,exist_ok=True);name=profile['profile_sha256']+'.json';dest=self._profile_root/name
        math_core.save_profile(dest,profile);math_core.load_profile(dest)
        pointer=self._profile_root/'active.json';temp=pointer.with_name('.active.'+uuid.uuid4().hex+'.tmp')
        try:
            with temp.open('xb') as h:
                h.write(canonical_json_bytes({'profile_file':name,'profile_sha256':profile['profile_sha256']}));h.flush();os.fsync(h.fileno())
            os.replace(temp,pointer)
        finally:temp.unlink(missing_ok=True)
        self._active=copy.deepcopy(profile);self._status='저장된 실시간 보정값을 Drone GNSS Calibrated Method에 연결했습니다.'

    def _restore_active(self):
        pointer=self._profile_root/'active.json'
        if not pointer.exists():return
        try:
            if pointer.is_symlink() or pointer.stat().st_size>4096:raise ValueError('활성 보정 포인터 형식 오류')
            row=json.loads(pointer.read_text());name=row['profile_file']
            if Path(name).name!=name:raise ValueError('소유 파일명만 허용합니다.')
            path=self._profile_root/name
            if path.is_symlink() or path.resolve().parent!=self._profile_root.resolve():raise ValueError('소유 폴더 밖의 파일')
            profile=math_core.load_profile(path)
            if profile['profile_sha256']!=row['profile_sha256']:raise ValueError('보정 포인터 해시 오류')
            self._active=profile;self._candidate=copy.deepcopy(profile);self._state='STOPPED';self._status='이전에 선택한 보정 파일 복원 · 현재 카메라 조건과 시각을 재확인하세요.'
        except Exception as exc:self._state='ERROR';self._status=str(exc)

    def active_profile(self):return copy.deepcopy(self._active)
    def resource_inventory(self):return {'live_drone_calibration_fit_worker':self._job,'live_drone_calibration_timer':self._timer}
    def request_shutdown(self):return self.shutdown(timeout_ms=0)
    def shutdown(self,timeout_ms=5000):
        self._closed=True;self._timer.stop()
        try:self._release_lease()
        except Exception:pass
        if self._job is not None:self._job.cancel.set();return bool(self._job.wait(max(0,int(timeout_ms))))
        return True
