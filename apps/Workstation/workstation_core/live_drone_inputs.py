"""Detached adapters for the explicitly selected flying Drone Telemetry link.

Host monotonic RECEIVE times are used consistently. GNSS UTC and camera NTP
are retained as evidence but never relabelled verified exposure synchronization.
"""
from __future__ import annotations
import copy
import math
import time
from collections.abc import Mapping
from Workstation.workstation_core.live_drone_samples import local_ned
from Workstation.workstation_core.stereo import detection_timestamp_for_basis


def value(obj,key,default=None):
    return obj.get(key,default) if isinstance(obj,Mapping) else getattr(obj,key,default)


class LiveDroneInputs:
    def __init__(self,*,read_intrinsics,read_camera_gps,read_drone_gps,read_health,read_status,now=time.monotonic):
        self.read_intrinsics=read_intrinsics;self.read_camera_gps=read_camera_gps
        self.read_drone_gps=read_drone_gps;self.read_health=read_health;self.read_status=read_status;self.now=now

    def source(self):
        try:
            health=self.read_health();status=self.read_status() or {};gps=self.read_drone_gps();frozen=(status.get('position') or {}).get('frozen') or {}
            # Some older status producers expose drone GNSS under gps.
            if not frozen:frozen=(status.get('gps') or {}).get('frozen') or {}
            stamp=value(gps,'timestamp_s');age=None if stamp is None else max(0.,self.now()-float(stamp))
            ident={'source_id':'drone_telemetry','endpoint':str(value(health,'endpoint','') or value(gps,'namespace','')),
                   'generation':value(health,'connection_generation'), 'system_id':value(gps,'mavlink_source_system'),
                   'component_id':value(gps,'mavlink_source_component'),'receiver':'GPS1'}
            verified=bool(value(health,'identity_verified',False) and value(health,'listener_open',False) and isinstance(ident['generation'],int) and ident['generation']>0 and ident['endpoint'] and ident['system_id'] is not None and ident['component_id'] is not None)
            if ident['system_id']!=value(health,'observed_system_id') or ident['component_id']!=value(health,'observed_component_id'):
                verified=False
            opened=value(health,'listener_opened_monotonic_s')
            if opened is not None and stamp is not None and float(stamp)<float(opened):verified=False
            fix=value(gps,'fix_type',0) or 0
            lat,lon,alt=(float(value(gps,k)) for k in ('latitude_deg','longitude_deg','altitude_m'))
            valid_position=math.isfinite(alt) and -90<=lat<=90 and -180<=lon<=180
            ready=bool(verified and age is not None and age<=2. and stamp<=self.now()+.1 and fix>=3 and valid_position and value(gps,'has_position',False) and not frozen.get('utc_frozen'))
            return {'ready':ready,'endpoint':ident['endpoint'],'system_id':ident['system_id'],'component_id':ident['component_id'],
                    'receiver':'GPS1','fix':fix,'age_s':age,'frozen':copy.deepcopy(frozen),'time_basis':'app_receive_monotonic',
                    'identity':ident,'identity_verified':verified,'reason':'' if ready else '비행 드론 GNSS 연결·기체 식별·위치·수신 경과시간을 확인하세요.'}
        except (AttributeError,KeyError,TypeError,ValueError,RuntimeError) as exc:
            return {'ready':False,'reason':'비행 드론 Telemetry의 유효한 위치와 연결을 기다립니다.','diagnostic':str(exc),'time_basis':'app_receive_monotonic'}

    def gps_packet(self,gps):
        source=self.source()
        identity=copy.deepcopy(source.get('identity',{}))
        actual=(value(gps,'mavlink_source_system'),value(gps,'mavlink_source_component'))
        matches=actual==(identity.get('system_id'),identity.get('component_id'))
        identity.update(system_id=actual[0],component_id=actual[1])
        return {'source_identity':identity,'time_s':value(gps,'timestamp_s'),
                'latitude_deg':value(gps,'latitude_deg'),'longitude_deg':value(gps,'longitude_deg'),
                'altitude_m':value(gps,'altitude_m'),'fix_type':value(gps,'fix_type',0),'eph_m':value(gps,'eph_m'),
                'sequence':value(gps,'mavlink_sequence'),'gps_utc_us':value(gps,'gps_utc_us'),
                'utc_frozen':bool((source.get('frozen') or {}).get('utc_frozen')),'source_ready':bool(source.get('ready') and matches and value(gps,'mavlink_message_id',24) in (None,24))}

    def conditions(self):
        snapshot=self.read_intrinsics();profile=snapshot.get('profile') or {};evidence=snapshot.get('camera_evidence') or {}
        cameras={}
        for side in ('left','right'):
            c=profile.get(side) or {};ev=evidence.get(side) or {}
            cameras[side]={'width_px':ev.get('frame_width_px'),'height_px':ev.get('frame_height_px'),
                'camera_matrix':copy.deepcopy(c.get('camera_matrix')),'distortion_coefficients':copy.deepcopy(c.get('distortion_coefficients')),
                'camera_serial':str(ev.get('camera_serial') or c.get('camera_serial') or ''),'zoom_index':ev.get('zoom_index')}
        return cameras

    def initial(self):
        source=self.source()
        if not source.get('ready'):raise ValueError(source.get('reason') or '비행 드론 GNSS를 기다립니다.')
        snapshot=self.read_intrinsics();profile=snapshot.get('profile') or {};evidence=snapshot.get('camera_evidence') or {}
        left,right=self.read_camera_gps()
        if left is None or right is None:raise ValueError('좌우 카메라 GNSS 기준 위치가 필요합니다.')
        for gps in (left,right):
            if not value(gps,'has_position',False) or (value(gps,'fix_type',0) or 0)<3 or self.now()-float(value(gps,'timestamp_s',-1e9))>2.:
                raise ValueError('좌우 카메라 GNSS 위치가 없거나 오래됐습니다.')
        origin={k:float(value(left,k)) for k in ('latitude_deg','longitude_deg','altitude_m')}
        cameras={};centers={}
        for side,gps in (('left',left),('right',right)):
            c=profile.get(side);ev=evidence.get(side,{})
            if not isinstance(c,Mapping):raise ValueError('현재 영상의 K,D/줌/해상도를 준비하세요.')
            width=c.get('width_px');height=c.get('height_px')
            if ev.get('frame_width_px')!=width or ev.get('frame_height_px')!=height:
                raise ValueError('K,D와 현재 원본 영상 해상도가 다릅니다.')
            zoom=ev.get('zoom_index')
            if zoom is None:raise ValueError('현재 광학 줌 읽기값을 기다립니다.')
            cameras[side]={'camera_matrix':copy.deepcopy(c['camera_matrix']),'distortion_coefficients':copy.deepcopy(c['distortion_coefficients']),
                           'width_px':int(width),'height_px':int(height),'zoom_index':int(zoom),'camera_serial':str(ev.get('camera_serial') or c.get('camera_serial') or '')}
            centers[side]=list(local_ned(value(gps,'latitude_deg'),value(gps,'longitude_deg'),value(gps,'altitude_m'),origin))
        return {'cameras':cameras,'origin_gps':origin,'centers_ned_m':centers,'source_identity':copy.deepcopy(source['identity'])}

    @staticmethod
    def pair_packet(result):
        pair=value(result,'pair')
        if pair is None:return {'valid':False,'reason':str(value(result,'rejection_reason','좌우 드론 검출 대기'))}
        packet={'valid':True};ids=[]
        for side in ('left','right'):
            obs=value(pair,side);meta=dict(value(obs,'timestamp_metadata',{}) or {})
            stamp=detection_timestamp_for_basis(obs,'app_receive_monotonic')
            frame_id=meta.get('source_native_frame_id') or meta.get('frame_key')
            if not frame_id:return {'valid':False,'reason':'원본 프레임 식별 근거가 없는 검출은 수집하지 않습니다.'}
            ids.append(str(frame_id));packet[side+'_frame_id']=str(frame_id);packet[side+'_uv']=list(value(obs,'center'))
            packet[side+'_time_s']=stamp
            packet[side+'_identity']={'width_px':int(value(obs,'width',value(obs,'width_px',meta.get('native_width',0)))),
                                      'height_px':int(value(obs,'height',value(obs,'height_px',meta.get('native_height',0)))),
                                      'zoom_index':meta.get('capture_zoom_index',meta.get('zoom_index')),
                                      'camera_serial':meta.get('camera_serial') or meta.get('device_serial') or ''}
            packet[side+'_stream_identity']={k:meta.get(k) for k in ('stream_generation','rtp_ssrc','clock_epoch_id')}
        packet['id']='|'.join(ids);packet['policy_revision']=value(result,'policy_revision')
        return packet
