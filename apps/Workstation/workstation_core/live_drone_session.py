"""Live-only observation owner; receive-proxy clocks, NED reference positions.

No widgets, devices, files or worker threads. Each pair is admitted once,
joined to a bracketing live GNSS history, and evaluated BEFORE it is used by
any later fit. Reference errors therefore carry exact pair/model identities.
"""
from __future__ import annotations
import copy
import math
import uuid
from collections import deque
from Workstation.workstation_core.live_drone_samples import local_ned,interpolate_track

MAX_OBSERVATIONS=512
MAX_GNSS=16384
MAX_PENDING=128
MIN_KEYFRAME_DISTANCE_M=.05
LAG_MARGIN_S=1.5
MAX_GNSS_AGE_S=2.0


def finite(values):
    return all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in values)


class LiveDroneSession:
    def __init__(self):
        self.running=False;self.ending=False;self.invalid_reason=''
        self.generation='';self.revision=0;self.rejected=0;self.seen=set();self.pending=deque()
        self.observations=[];self.gnss=[];self.cameras={};self.origin={};self.identity={}
        self.model=None;self.model_revision=-1;self.model_id='';self.reference={};self.last_pair=None
        self.status='실시간 보정 시작을 기다립니다.'

    def start(self,initial):
        self.__init__()
        self.generation=uuid.uuid4().hex;self.running=True
        self.cameras=copy.deepcopy(initial['cameras']);self.origin=copy.deepcopy(initial['origin_gps'])
        self.identity=copy.deepcopy(initial['source_identity']);self.status='드론을 여러 위치로 움직여 주세요.'
        self.centers=copy.deepcopy(initial['centers_ned_m'])
        self.stream_identity=None

    def invalidate(self,reason):
        self.invalid_reason=str(reason);self.running=False;self.ending=False
        self.rejected+=len(self.pending);self.pending.clear()
        self.reference={'valid':False,'reason':self.invalid_reason};self.status=self.invalid_reason

    def check_conditions(self,current):
        for side in ('left','right'):
            expected=self.cameras.get(side,{});actual=current.get(side,{})
            for key in ('width_px','height_px','camera_matrix','distortion_coefficients'):
                if expected.get(key)!=actual.get(key):
                    self.invalidate('카메라 해상도 또는 K,D 입력이 바뀌었습니다. 보정을 다시 시작하세요.');return False
            for key in ('zoom_index','camera_serial'):
                if expected.get(key) not in (None,'') and actual.get(key)!=expected[key]:
                    self.invalidate('카메라 식별 또는 광학 줌이 바뀌었습니다. 보정을 다시 시작하세요.');return False
        return True

    def observe_gps(self,packet):
        if not (self.running or self.ending) or self.invalid_reason:return
        if packet.get('source_identity')!=self.identity:
            self.invalidate('비행 드론 연결/기체 식별이 바뀌었습니다. 보정을 다시 시작하세요.');return
        t=packet.get('time_s');values=[packet.get(k) for k in ('latitude_deg','longitude_deg','altitude_m')]
        if not finite([t,*values]) or packet.get('fix_type',0)<3:
            self.status='유효한 비행 드론 GNSS 위치를 기다립니다.';return
        if packet.get('utc_frozen'):
            self.status='GNSS 측정 시각이 반복됩니다. 새 위치 수신을 기다립니다.';return
        if self.gnss and t<=self.gnss[-1]['time_s']:return
        if len(self.gnss)>=MAX_GNSS:
            self.invalidate('보정 GNSS 보관 한도에 도달했습니다. 종료 후 새 세션을 시작하세요.');return
        p=local_ned(*values,self.origin)
        self.gnss.append({'time_s':float(t),'point_ned_m':list(p),'fix_type':int(packet['fix_type']),
                          'source_sequence':packet.get('sequence'),'gps_utc_us':packet.get('gps_utc_us')})
        self._drain()

    def observe_pair(self,packet):
        if not self.running or self.invalid_reason:return
        if not packet.get('valid',True):self.rejected+=1;self.status=str(packet.get('reason') or '유효하지 않은 영상 쌍');return
        identifier=packet.get('id')
        if not isinstance(identifier,str) or not identifier or identifier in self.seen:return
        for side in ('left','right'):
            cam=self.cameras[side];uv=packet.get(side+'_uv',[]);t=packet.get(side+'_time_s')
            actual=packet.get(side+'_identity',{})
            if not finite([t,*uv]) or len(uv)!=2 or not (0<=uv[0]<cam['width_px'] and 0<=uv[1]<cam['height_px']):
                self.rejected+=1;self.status='유효한 원본 영상 드론 검출점을 기다립니다.';return
            if actual.get('width_px')!=cam['width_px'] or actual.get('height_px')!=cam['height_px']:
                self.invalidate('영상 해상도가 바뀌었습니다. 보정을 다시 시작하세요.');return
            for key in ('zoom_index','camera_serial'):
                if cam.get(key) not in (None,'') and actual.get(key) not in (None,'') and cam[key]!=actual[key]:
                    self.invalidate('카메라/줌 조건이 바뀌었습니다. 보정을 다시 시작하세요.');return
        stream={side:packet.get(side+'_stream_identity',{}) for side in ('left','right')}
        if self.stream_identity is None:self.stream_identity=copy.deepcopy(stream)
        elif stream!=self.stream_identity:
            self.invalidate('영상 스트림/시계 세대가 바뀌었습니다. 보정을 다시 시작하세요.');return
        if self.gnss and min(packet['left_time_s'],packet['right_time_s'])-LAG_MARGIN_S < self.gnss[0]['time_s']:
            self.status='시각 보정을 위한 GNSS 이력을 확보하는 중입니다.';return
        if len(self.seen)>=MAX_OBSERVATIONS+MAX_PENDING:
            self.seen=set(row['id'] for row in self.observations)|{row['id'] for row in self.pending}
        self.seen.add(identifier)
        if len(self.observations)>=MAX_OBSERVATIONS:
            packet={**packet,'reference_only':True}
        if len(self.pending)>=MAX_PENDING:
            self.pending.popleft();self.rejected+=1
        self.pending.append(copy.deepcopy(packet));self._drain()

    def _track(self):
        return {'times':[g['time_s'] for g in self.gnss], 'points_ned_m':[g['point_ned_m'] for g in self.gnss], 'sources':[]}

    def _drain(self):
        if len(self.gnss)<2:return
        while self.pending:
            p=self.pending[0];times=[p['left_time_s'],p['right_time_s']]
            if self.gnss[-1]['time_s'] < max(times)+LAG_MARGIN_S:break
            self.pending.popleft();reference_points,valid=interpolate_track(self._track(),times)
            if not bool(valid.all()):self.rejected+=1;self.status='영상 시각의 GNSS 이웃 샘플이 없거나 공백이 큽니다.';continue
            row={'id':p['id'],'included':True,'reason':'','admission_errors':[]}
            for side in ('left','right'):
                for suffix in ('uv','time_s','frame_id','stream_identity'):
                    row[side+'_'+suffix]=copy.deepcopy(p.get(side+'_'+suffix))
                row[side+'_center_ned_m']=list(self.centers[side]);row[side+'_image_sha256']=p.get(side+'_image_sha256','')
            # Last completed model was fitted at an older revision. This row is
            # evaluated before append, never reported as an independent error
            # of a model which already consumed it.
            if self.model is not None and self.revision>=self.model_revision:
                self.reference=self.evaluate(row,self.model,self.model_id)
            # Keep live error updates during hover/saturation, without filling
            # the fitting budget with one repeated GNSS pose.
            import numpy as np
            target=np.mean(reference_points,axis=0)
            previous=self.observations[-1].get('keyframe_target_ned_m') if self.observations else None
            if p.get('reference_only') or len(self.observations)>=MAX_OBSERVATIONS:
                self.rejected+=1;self.status='보정 관측 상한 도달 · 새 영상의 GNSS 기준 오차는 계속 갱신합니다.';continue
            if previous is not None and np.linalg.norm(target-np.asarray(previous))<MIN_KEYFRAME_DISTANCE_M:
                self.rejected+=1;self.status='같은 위치의 반복 관측 · 드론을 다른 위치로 움직여 주세요.';continue
            row['keyframe_target_ned_m']=target.tolist()
            self.observations.append(row);self.revision+=1;self.last_pair=row
            self.status=f'실시간 관측 {len(self.observations)}쌍 누적 · 같은 시각 GNSS 정렬은 수신 시각 기반 추정입니다.'

    def dataset(self):
        return {'schema':'live-drone-observation-set-v1','session_id':self.generation,'origin_gps':copy.deepcopy(self.origin),
                'height_contract':'local WGS84-curvature NED; Down=negative MSL-height difference; no ellipsoid substitution',
                'cameras':copy.deepcopy(self.cameras),'observations':copy.deepcopy(self.observations),'track':copy.deepcopy(self._track()),
                'sources':[{'source':'live_drone_telemetry','identity':copy.deepcopy(self.identity)}],
                'live_gnss_records':copy.deepcopy(self.gnss),'capture_counts':{'accepted':len(self.observations),'rejected':self.rejected}}

    def can_fit(self):
        if len(self.observations)<20 or len(self.gnss)<2:return False
        import numpy as np
        x,_=interpolate_track(self._track(),[(r['left_time_s']+r['right_time_s'])/2 for r in self.observations])
        # Engineering excitation budget, not an accuracy acceptance threshold.
        return float(np.linalg.norm(x.max(axis=0)-x.min(axis=0)))>=1.0

    def publish(self,profile,revision):
        self.model=copy.deepcopy(profile);self.model_revision=int(revision);self.model_id=profile['profile_id']
        if self.last_pair is not None and self.revision>revision:
            self.reference=self.evaluate(self.last_pair,self.model,self.model_id)

    def end(self):
        self.running=False;self.ending=True;self.status='보정 종료 정리 중 · 마지막 GNSS 이웃 샘플을 기다립니다.'

    def finish(self):
        self.rejected+=len(self.pending);self.pending.clear();self.ending=False
        self.status='실시간 보정 종료 · 마지막 보정 결과를 확인하고 저장하세요.'

    def evaluate(self,row,model,model_id):
        import numpy as np
        import cv2
        Ps=[];uvs=[];centers=[];times=[]
        for side in ('left','right'):
            cam=model['cameras'][side];R=np.asarray(cam['rotation_ned_from_camera_rdf']).T;C=np.asarray(cam['center_ned_m']);K=np.asarray(cam['camera_matrix']);D=np.asarray(cam['distortion_coefficients'])
            Ps.append(np.column_stack([R,-R@C]));uvs.append(cv2.undistortPoints(np.asarray(row[side+'_uv'],float).reshape(1,1,2),K,D).reshape(2,1));centers.append(C)
            times.append(row[side+'_time_s']+model['timing'][side+'_offset_s'])
        base={'valid':False,'pair_id':row['id'],'left_frame_id':row.get('left_frame_id'),'right_frame_id':row.get('right_frame_id'),
              'model_id':model_id,'time_s':sum(times)/2,'time_basis':'host_receive_proxy','reason':''}
        gt,valid=interpolate_track(self._track(),[base['time_s']])
        if not bool(valid.all()):return {**base,'reason':'해당 관측 시각의 GNSS가 없습니다.'}
        h=cv2.triangulatePoints(*Ps,*uvs)
        if not np.isfinite(h).all() or abs(h[3,0])<1e-12:return {**base,'reason':'삼각측량이 유한한 점을 만들지 못했습니다.'}
        point=(h[:3,0]/h[3,0]);mid=(centers[0]+centers[1])/2
        for side,C in zip(('left','right'),centers):
            R=np.asarray(model['cameras'][side]['rotation_ned_from_camera_rdf']).T
            if float((R@(point-C))[2])<=0:return {**base,'reason':'검출점이 카메라 뒤에 복원됩니다.'}
        rg=float(np.linalg.norm(gt[0]-mid));rv=float(np.linalg.norm(point-mid))
        return {**base,'valid':True,'gnss_ned_m':gt[0].tolist(),'vision_ned_m':point.tolist(),
                'gnss_range_m':rg,'vision_range_m':rv,'range_error_m':rv-rg,'position_error_m':float(np.linalg.norm(point-gt[0])),
                'reference_before_fit':True}
