"""Live events, same-frame GNSS joining and prequential model checks."""
import math
from copy import deepcopy
from types import SimpleNamespace
import numpy as np
import pytest
from Workstation.tests.test_drone_gnss_calibration import synthetic_dataset
from Workstation.workstation_core.live_drone_session import LiveDroneSession
from Workstation.workstation_core.live_drone_inputs import LiveDroneInputs
from Workstation.workstation_core.drone_gnss_calibration import fit_dataset
from Workstation.workstation_core.rtk_geometry import GpsPositionState
from Workstation.workstation_core.stereo import DetectionObservation

IDENTITY={'source_id':'drone_telemetry','endpoint':'test','generation':1,'system_id':3,'component_id':1,'receiver':'GPS1'}


def initial(d):
    return {'cameras':deepcopy(d['cameras']),'origin_gps':d['origin_gps'],'source_identity':dict(IDENTITY),
            'centers_ned_m':{s:d['observations'][0][s+'_center_ned_m'] for s in ('left','right')}}


def gps_packet(t,point,origin):
    # Independent geodetic formula inverse for constructing a local fixture.
    phi=math.radians(origin['latitude_deg']);e2=6.69437999014e-3;q=1-e2*math.sin(phi)**2
    M=6378137*(1-e2)/q**1.5;N=6378137/math.sqrt(q)
    return dict(source_identity=dict(IDENTITY),source_ready=True,time_s=float(t),fix_type=6,
        latitude_deg=origin['latitude_deg']+math.degrees(point[0]/M),
        longitude_deg=origin['longitude_deg']+math.degrees(point[1]/(N*math.cos(phi))),
        altitude_m=origin['altitude_m']-point[2],sequence=1,gps_utc_us=None)


def pair_packet(row,d):
    p={'id':row['id'],'valid':True}
    for s in ('left','right'):
        for k in ('time_s','uv'):p[s+'_'+k]=deepcopy(row[s+'_'+k])
        p[s+'_frame_id']=s+':'+row['id'];p[s+'_identity']={k:d['cameras'][s][k] for k in ('width_px','height_px','camera_serial','zoom_index')}
        p[s+'_stream_identity']={'stream_generation':1,'rtp_ssrc':2,'clock_epoch_id':'a'}
    return p


def feed(session,d,start=0,end=None):
    events=[]
    for t,x in zip(d['track']['times'],d['track']['points_ned_m']):events.append((t,0,gps_packet(t,x,d['origin_gps'])))
    for row in d['observations'][start:end]:events.append((max(row['left_time_s'],row['right_time_s']),1,pair_packet(row,d)))
    for _,kind,p in sorted(events,key=lambda e:(e[0],e[1])):
        (session.observe_gps if kind==0 else session.observe_pair)(p)


def test_live_collection_is_bounded_duplicate_safe_and_detached():
    d=synthetic_dataset();session=LiveDroneSession();session.start(initial(d));feed(session,d)
    assert len(session.observations)==79
    assert session.can_fit()
    before=session.dataset();before['observations'][0]['left_uv'][0]=-100
    assert session.dataset()['observations'][0]['left_uv'][0]>=0
    before['track']['points_ned_m'][0][0]=-999999
    assert session.dataset()['track']['points_ned_m'][0][0]!=-999999
    p=pair_packet(d['observations'][0],d);session.observe_pair(p)
    assert len(session.observations)==79
    assert session.reference=={}  # No pretend prediction before a completed model.


def test_new_pair_reference_uses_prior_model_and_exact_frame_identity():
    d=synthetic_dataset();session=LiveDroneSession();session.start(initial(d));feed(session,d,end=40)
    assert len(session.observations)==39
    model=fit_dataset(session.dataset());session.publish(model,39)
    assert not session.reference
    # GNSS history already brackets these future observations; none was in fit.
    for row in d['observations'][40:]:session.observe_pair(pair_packet(row,d))
    ref=session.reference
    assert ref['valid'],ref
    assert ref['model_id']==model['profile_id'] and ref['pair_id']=='79'
    assert ref['left_frame_id']=='left:79' and ref['right_frame_id']=='right:79'
    assert ref['reference_before_fit'] is True
    assert np.isfinite(ref['position_error_m']) and ref['position_error_m']<5
    assert '79' not in model['provenance']['train_observation_ids']


def test_source_and_camera_epoch_changes_end_admission():
    d=synthetic_dataset();s=LiveDroneSession();s.start(initial(d));feed(s,d,end=4)
    p=pair_packet(d['observations'][4],d);p['left_stream_identity']['stream_generation']=2;s.observe_pair(p)
    assert not s.running and '세대' in s.invalid_reason
    s=LiveDroneSession();s.start(initial(d));p=gps_packet(d['track']['times'][0],d['track']['points_ned_m'][0],d['origin_gps']);p['source_identity']['generation']=9;s.observe_gps(p)
    assert not s.running and '식별' in s.invalid_reason


def test_stale_gap_and_frozen_utc_are_not_invented_positions():
    d=synthetic_dataset();s=LiveDroneSession();s.start(initial(d));p=gps_packet(1.,[0,0,0],d['origin_gps']);p['utc_frozen']=True;s.observe_gps(p);assert not s.gnss
    s.observe_gps(gps_packet(1.,[0,0,0],d['origin_gps']));s.observe_gps(gps_packet(10.,[10,0,0],d['origin_gps']))
    row=deepcopy(d['observations'][0]);row['left_time_s']=row['right_time_s']=5.;s.observe_pair(pair_packet(row,d))
    assert not s.observations and s.rejected==1


def make_inputs(now=100.):
    gps=GpsPositionState(camera='drone',namespace='radio',timestamp_s=99.9,topic='mavlink/GPS_RAW_INT',latitude_deg=36.,longitude_deg=128.,altitude_m=70.,fix_type=6,mavlink_source_system=3,mavlink_source_component=1)
    state={'gps':gps,'health':SimpleNamespace(endpoint='radio',connection_generation=1,identity_verified=True,listener_open=True,listener_opened_monotonic_s=90.,observed_system_id=3,observed_component_id=1),
           'status':{'position':{'frozen':None}}}
    inputs=LiveDroneInputs(read_intrinsics=lambda:{},read_camera_gps=lambda:(None,None),read_drone_gps=lambda:state['gps'],read_health=lambda:state['health'],read_status=lambda:state['status'],now=lambda:now)
    return inputs,state


def test_live_source_is_operator_drone_link_and_old_generation_is_rejected():
    inputs,state=make_inputs();source=inputs.source();assert source['ready'] and source['system_id']==3 and source['receiver']=='GPS1'
    state['health'].listener_opened_monotonic_s=100.
    assert not inputs.source()['ready']
    state['health'].listener_opened_monotonic_s=90.;state['health'].observed_system_id=1
    assert not inputs.source()['ready']


def test_actual_detection_dto_keeps_native_pixel_times_and_source_frames():
    a=DetectionObservation(camera='left',timestamp_s=100.,width=1280,height=720,x1=630,y1=350,x2=650,y2=370,confidence=.9,class_id=1,
        timestamp_metadata={'app_receive_monotonic_ns':100000000000,'source_native_frame_id':'left:1:2','native_width':1280,'native_height':720,'stream_generation':1})
    b=deepcopy(a)
    from dataclasses import replace
    b=replace(b,camera='right',timestamp_metadata={**b.timestamp_metadata,'source_native_frame_id':'right:1:3'})
    p=LiveDroneInputs.pair_packet(SimpleNamespace(pair=SimpleNamespace(left=a,right=b),policy_revision=7))
    assert p['left_uv']==[640,360] and p['left_time_s']==100.
    assert p['left_identity']['width_px']==1280 and p['id']=='left:1:2|right:1:3'


def test_hover_does_not_consume_fitting_observation_budget():
    d=synthetic_dataset();s=LiveDroneSession();s.start(initial(d));base=d['track']['times'][0]
    for dt in range(13):s.observe_gps(gps_packet(base+dt,[300,0,1],d['origin_gps']))
    for i in range(5):
        row=deepcopy(d['observations'][i]);row['left_time_s']=row['right_time_s']=base+3+i
        s.observe_pair(pair_packet(row,d))
    assert len(s.observations)==1 and s.rejected==4 and not s.can_fit()


def test_live_source_rejects_invalid_coordinates_and_frozen_measurement_time():
    from dataclasses import replace
    inputs,state=make_inputs();state['gps']=replace(state['gps'],latitude_deg=999.)
    assert not inputs.source()['ready']
    inputs,state=make_inputs();state['status']={'position':{'frozen':{'utc_frozen':True}}}
    assert not inputs.source()['ready']
