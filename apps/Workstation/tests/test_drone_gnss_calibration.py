"""Numerical and persistence contracts for the actual fixed-center solver."""
from copy import deepcopy
import hashlib
import json
import numpy as np
import pytest
import cv2
from Workstation.workstation_core.drone_gnss_calibration import (
    fit_dataset, validate_profile, save_profile, load_profile,
)
from Workstation.workstation_core.live_drone_samples import (
    local_ned, interpolate_track, CalibrationCancelled,
)
from Workstation.workstation_core.run_evidence import canonical_json_bytes


def synthetic_dataset(count=80):
    times=np.linspace(0,24,1201)
    points=np.column_stack([250+3*times+18*np.sin(times/3), 2.2*np.sin(times/4)+.003*times*times, 1+.8*np.cos(times/2.5)])
    base=np.array([[0.,1,0],[0,0,1],[1,0,0]])  # NED -> RDF, look north
    dataset={'schema':'drone-gnss-observation-set-v1','session_id':'synthetic-only',
             'origin_gps':{'latitude_deg':36.,'longitude_deg':128.,'altitude_m':70.},
             'cameras':{},'track':{'times':(times+1791350000.).tolist(),'points_ned_m':points.tolist(),'sources':[]},
             'observations':[],'sources':[]}
    K=np.array([[8000.,0,639.5],[0,8000.,359.5],[0,0,1.]])
    models={}
    for side,C,scale,lag,rot in [('left',[0,-12.5,0],1.01,-.2,[.002,.001,-.003]),('right',[0,12.5,0],1.08,-.3,[-.002,.003,.002])]:
        R=cv2.Rodrigues(np.array(rot))[0]@base
        KK=K.copy();KK[0,0]*=scale;KK[1,1]*=scale
        models[side]=(np.array(C,float),KK,lag,R)
        dataset['cameras'][side]={'camera_matrix':K.tolist(),'distortion_coefficients':[0.]*5,'width_px':1280,'height_px':720,'camera_serial':side+'-fixture','zoom_index':8}
    for i,t in enumerate(np.linspace(3,20,count)):
        row={'id':str(i),'included':True,'reason':''}
        for side,(C,KK,lag,R) in models.items():
            X=np.array([np.interp(t+lag,times,points[:,j]) for j in range(3)])
            uv=cv2.projectPoints(X.reshape(1,3),cv2.Rodrigues(R)[0],-R@C,KK,np.zeros(5))[0].ravel()
            row.update({side+'_uv':uv.tolist(),side+'_time_s':1791350000.+t,side+'_center_ned_m':C.tolist(),side+'_image_path':''})
        dataset['observations'].append(row)
    return dataset


@pytest.fixture(scope='module')
def solved():
    return fit_dataset(synthetic_dataset())


def test_actual_solver_recovers_focal_time_and_fixed_centers(solved):
    assert solved['cameras']['left']['camera_matrix'][0][0]==pytest.approx(8080,rel=1e-5)
    assert solved['cameras']['right']['camera_matrix'][0][0]==pytest.approx(8640,rel=1e-5)
    assert solved['timing']['left_offset_s']==pytest.approx(-.2,abs=1e-5)
    assert solved['timing']['right_offset_s']==pytest.approx(-.3,abs=1e-5)
    assert solved['cameras']['left']['center_ned_m']==[0.,-12.5,0.]
    assert solved['validation']['left_reprojection_px']<1e-4
    assert solved['validation']['right_reprojection_px']<1e-4
    assert solved['validation']['train_count']==48
    assert solved['validation']['test_count']==32
    assert set(solved['provenance']['train_observation_ids']).isdisjoint(solved['provenance']['test_observation_ids'])
    assert solved['timing']['state']=='SESSION_ESTIMATED'


def test_profile_roundtrip_and_tamper_preserve_original(tmp_path,solved):
    path=tmp_path/'profile.json';save_profile(path,solved)
    loaded=load_profile(path);assert loaded==solved
    loaded['cameras']['left']['camera_matrix'][0][0]+=1
    with pytest.raises(ValueError,match='SHA-256'):
        validate_profile(loaded)
    assert load_profile(path)==solved


def rehash(p):
    p.pop('profile_sha256',None);p['profile_sha256']=hashlib.sha256(canonical_json_bytes(p)).hexdigest();return p


@pytest.mark.parametrize('field,value',[('rotation_left_to_right',np.eye(3).tolist()),('translation_left_to_right_m',[0,0,0])])
def test_self_consistent_hash_does_not_allow_wrong_geometry(solved,field,value):
    p=deepcopy(solved);p['stereo'][field]=value
    with pytest.raises(ValueError,match='일치'):
        validate_profile(rehash(p))


def test_ned_axes_use_msl_differences_without_ellipsoid_substitution():
    origin={'latitude_deg':36.,'longitude_deg':128.,'altitude_m':70.}
    assert local_ned(36,128,75,origin)==pytest.approx([0,0,-5])
    assert local_ned(36.0001,128.0001,70,origin)[0]>0
    assert local_ned(36.0001,128.0001,70,origin)[1]>0


def test_gnss_interpolation_rejects_extrapolation_and_gaps():
    t={'times':[10.,10.2,12.],'points_ned_m':[[0,0,0],[2,0,0],[20,0,0]]}
    points,valid=interpolate_track(t,[9,10,10.1,11,12,13])
    assert valid.tolist()==[False,True,True,False,True,False]
    assert points[2].tolist()==pytest.approx([1,0,0])


def test_insufficient_data_and_cancel_are_explicit():
    with pytest.raises(ValueError,match='12쌍'):
        fit_dataset(synthetic_dataset(10))
    with pytest.raises(CalibrationCancelled):
        fit_dataset(synthetic_dataset(),cancel=lambda:True)


def test_profile_loader_rejects_missing_or_unverified_claims(tmp_path,solved):
    p=deepcopy(solved);p['timing']['state']='VERIFIED'
    with pytest.raises(ValueError,match='노출'):
        validate_profile(rehash(p))
    path=tmp_path/'wrong.json';path.write_text('{"schema":"another"}')
    with pytest.raises(ValueError,match='형식'):
        load_profile(path)


def test_structural_ineligibility_cannot_be_overridden_by_include():
    d=synthetic_dataset();d['observations'][0]['admission_errors']=['camera identity changed']
    with pytest.raises(ValueError,match='부적합'):
        fit_dataset(d)
    d=synthetic_dataset();d['observations'][0]['left_uv']=[-1,30]
    with pytest.raises(ValueError,match='영상 밖'):
        fit_dataset(d)


@pytest.mark.parametrize('field,value',[('solver_id','unrelated_solver'),('coordinate_contract','world ENU'),('origin_gps',{'latitude_deg':999,'longitude_deg':999,'altitude_m':0})])
def test_hash_does_not_override_semantic_frame_and_origin_contract(solved,field,value):
    p=deepcopy(solved);p[field]=value
    with pytest.raises(ValueError):
        validate_profile(rehash(p))
