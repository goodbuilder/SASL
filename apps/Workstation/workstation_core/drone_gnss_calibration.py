"""Fixed-center joint drone calibration and portable, hash-checked profiles.

World positions: local NED [North,East,Down], metres, common MSL datum.
R_camera_from_ned maps NED -> optical RDF; exported absolute poses use its
transpose, rotation_ned_from_camera_rdf. Relative stereo follows
X_right_RDF = R_left_to_right X_left_RDF + translation_left_to_right_m.
Calibration-time drone GT is never needed to load or use the exported profile.
"""
from __future__ import annotations
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import time
import uuid
from Workstation.workstation_core.run_evidence import canonical_json_bytes
from Workstation.workstation_core.live_drone_samples import checkpoint, interpolate_track

SCHEMA = 'drone-gnss-calibration-v1'
METHOD_ID = 'drone_gnss_calibrated'
SOLVER_ID = 'fixed_center_joint'
COORDINATE_CONTRACT = 'world NED [North,East,Down] m; camera RDF [Right,Down,Forward] m; X_right=R_left_to_right X_left+t'
MAX_PROFILE_BYTES = 16 * 1024 * 1024
MIN_TRAIN = 12
MIN_TEST = 8


def _array(value, shape, name):
    import numpy as np
    try:
        result = np.asarray(value, dtype=float)
    except (ValueError, TypeError) as exc:
        raise ValueError(f'{name}: numeric values required') from exc
    if result.shape != shape or not np.isfinite(result).all():
        raise ValueError(f'{name}: finite shape {shape} required')
    return result


def validate_profile(payload) -> dict:
    """Strict, detached, no mutation; a hash proves integrity, not field accuracy."""
    import numpy as np
    if not isinstance(payload, dict):
        # Frozen mappings are admitted through a JSON-safe detached projection.
        from collections.abc import Mapping
        if not isinstance(payload, Mapping):
            raise ValueError('보정 파일은 JSON 객체여야 합니다.')
    data = json.loads(canonical_json_bytes(payload))
    if data.get('schema') != SCHEMA or data.get('method_id') != METHOD_ID:
        raise ValueError('지원하지 않는 드론 GNSS 보정 파일 형식입니다.')
    claimed = data.pop('profile_sha256', '')
    digest = hashlib.sha256(canonical_json_bytes(data)).hexdigest()
    if claimed != digest:
        raise ValueError('보정 파일의 내용과 SHA-256 해시가 일치하지 않습니다.')
    data['profile_sha256'] = digest
    if data.get('solver_id') != SOLVER_ID or data.get('coordinate_contract') != COORDINATE_CONTRACT:
        raise ValueError('보정 파일의 solver 또는 NED/RDF 좌표 계약이 일치하지 않습니다.')
    origin = data.get('origin_gps', {})
    try:
        lat, lon, alt = (float(origin[key]) for key in ('latitude_deg','longitude_deg','altitude_m'))
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError('유효한 GNSS 원점이 필요합니다.') from exc
    if not (-90 <= lat <= 90 and -180 <= lon <= 180 and math.isfinite(alt)):
        raise ValueError('GNSS 원점의 위도·경도·높이 범위가 잘못됐습니다.')
    for key in ('profile_id', 'solver_config_id', 'solver_run_id', 'observation_set_id'):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f'{key} is required')
    for side in ('left', 'right'):
        camera = data.get('cameras', {}).get(side)
        if not isinstance(camera, dict):
            raise ValueError(f'{side}: camera profile missing')
        K = _array(camera.get('camera_matrix'), (3, 3), f'{side}.K')
        if K[0,0] <= 0 or K[1,1] <= 0 or not np.allclose(K[2], [0,0,1]):
            raise ValueError(f'{side}: invalid pixel camera matrix')
        for key in ('width_px', 'height_px'):
            if type(camera.get(key)) is not int or not 0 < camera[key] <= 100000:
                raise ValueError(f'{side}: positive raster dimensions required')
        distortion = np.asarray(camera.get('distortion_coefficients'), dtype=float)
        if distortion.shape not in [(4,), (5,), (8,), (12,), (14,)] or not np.isfinite(distortion).all():
            raise ValueError(f'{side}: unsupported distortion coefficient vector')
        rotation = _array(camera.get('rotation_ned_from_camera_rdf'), (3,3), f'{side}.rotation')
        if not np.allclose(rotation.T@rotation, np.eye(3), atol=1e-7) or abs(np.linalg.det(rotation)-1) > 1e-7:
            raise ValueError(f'{side}: proper rotation matrix required')
        _array(camera.get('center_ned_m'), (3,), f'{side}.center_ned_m')
        zoom = camera.get('zoom_index')
        if zoom is not None and (type(zoom) is not int or zoom < 0):
            raise ValueError(f'{side}: invalid zoom index')
    left, right = data['cameras']['left'], data['cameras']['right']
    Rl, Rr = np.asarray(left['rotation_ned_from_camera_rdf']), np.asarray(right['rotation_ned_from_camera_rdf'])
    baseline = np.asarray(right['center_ned_m']) - np.asarray(left['center_ned_m'])
    if np.linalg.norm(baseline) <= 1e-6:
        raise ValueError('좌우 GNSS 기준선이 0입니다.')
    stereo = data.get('stereo', {})
    R = _array(stereo.get('rotation_left_to_right'), (3,3), 'stereo.R')
    T = _array(stereo.get('translation_left_to_right_m'), (3,), 'stereo.T')
    if not np.allclose(R, Rr.T@Rl, atol=1e-6) or not np.allclose(T, -Rr.T@baseline, atol=1e-6):
        raise ValueError('상대 R,t가 저장된 카메라 절대 자세와 일치하지 않습니다.')
    timing = data.get('timing', {})
    if timing.get('basis') != 'app_receive_monotonic' or timing.get('state') != 'SESSION_ESTIMATED':
        raise ValueError('추정 시각 오프셋을 검증된 노출 동기화로 읽을 수 없습니다.')
    for side in ('left', 'right'):
        dt = timing.get(side + '_offset_s')
        if not isinstance(dt, (int,float)) or not math.isfinite(dt) or abs(dt) > 1.5 + 1e-9:
            raise ValueError('시각 보정 범위가 유효하지 않습니다.')
    validation = data.get('validation', {})
    if validation.get('state') != 'ESTIMATED':
        raise ValueError('검증 상태는 ESTIMATED여야 합니다. 현장 정확도 보증으로 승격하지 않습니다.')
    if validation.get('train_count', 0) < MIN_TRAIN or validation.get('test_count', 0) < MIN_TEST:
        raise ValueError('보정용·독립 시간 구간 검증 관측이 부족합니다.')
    for key in ('range_mae_m','position_rmse_m','left_reprojection_px','right_reprojection_px'):
        value = validation.get(key)
        if not isinstance(value, (int,float)) or not math.isfinite(value) or value < 0:
            raise ValueError(f'검증 지표 {key}가 유효하지 않습니다.')
    return data


def load_profile(path_value) -> dict:
    path = Path(path_value).expanduser().resolve(strict=True)
    if not path.is_file() or path.stat().st_size > MAX_PROFILE_BYTES:
        raise ValueError('보정 파일은 16 MiB 이하인 일반 JSON 파일이어야 합니다.')
    return validate_profile(json.loads(path.read_text(encoding='utf-8')))


def save_profile(path_value, payload) -> Path:
    profile = validate_profile(payload)
    path = Path(path_value).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name('.' + path.name + '.' + uuid.uuid4().hex + '.tmp')
    try:
        with temporary.open('xb') as stream:
            stream.write(canonical_json_bytes(profile) + b'\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
    return path


def _initial_rotation(points, uv, K, D, center):
    import numpy as np
    import cv2
    direction = points-center
    direction /= np.linalg.norm(direction, axis=1)[:,None]
    normalized = cv2.undistortPoints(uv.reshape(-1,1,2), K, D).reshape(-1,2)
    rays = np.column_stack([normalized, np.ones(len(uv))])
    rays /= np.linalg.norm(rays, axis=1)[:,None]
    u, _s, vt = np.linalg.svd(rays.T@direction)
    R = u@np.diag([1,1,np.linalg.det(u@vt)])@vt
    return cv2.Rodrigues(R)[0].ravel()


def _fit_camera(track, times, uv, K, D, center, *, cancel=None):
    import numpy as np
    import cv2
    from scipy.optimize import least_squares
    zero = float(track['times'][0])
    source_t = np.asarray(track['times'])-zero
    source_x = np.asarray(track['points_ned_m'])
    relative_t = times-zero
    # Use relative seconds BEFORE adding a small parameter; Unix floats can hide finite differences.
    def position(lag):
        return np.column_stack([np.interp(relative_t+lag, source_t, source_x[:,j]) for j in range(3)])
    lower = max(-1.5, float(source_t[0]-relative_t.min()))
    upper = min(1.5, float(source_t[-1]-relative_t.max()))
    if lower >= upper:
        raise ValueError('보정 시각 범위에 필요한 GNSS 기록이 부족합니다.')
    best = None
    def residual(p):
        checkpoint(cancel)
        kk = K.copy();kk[0,0] *= np.exp(p[4]);kk[1,1] *= np.exp(p[4])
        R = cv2.Rodrigues(p[:3])[0]
        predicted = cv2.projectPoints(position(p[3]), p[:3], -R@center, kk, D)[0].reshape(-1,2)
        return (predicted-uv).ravel()
    for initial_lag in (-.5, 0., .5):
        checkpoint(cancel)
        lag = float(np.clip(initial_lag, lower+1e-8, upper-1e-8))
        rotation = _initial_rotation(position(lag), uv, K, D, center)
        result = least_squares(residual, np.r_[rotation,lag,0.],
                               bounds=([-np.inf]*3+[lower,math.log(.7)],[np.inf]*3+[upper,math.log(1.3)]),
                               loss='soft_l1', f_scale=3., max_nfev=150,
                               xtol=1e-9, ftol=1e-9, gtol=1e-8)
        if best is None or result.cost < best.cost:
            best = result
    if not best.success:
        raise ValueError('보정 계산이 수렴하지 않았습니다. 더 다양한 위치의 관측을 사용하세요.')
    singular = np.linalg.svd(best.jac, compute_uv=False)
    if singular[-1] <= singular[0]*1e-8:
        raise ValueError('회전·초점거리·시각을 구분하기에 관측 기하가 부족합니다.')
    _, valid = interpolate_track(track, times + best.x[3])
    if not bool(np.all(valid)):
        raise ValueError('시각 보정 후 GNSS 공백 또는 기록 범위 밖 관측이 있습니다.')
    Kfit = K.copy();Kfit[0,0] *= np.exp(best.x[4]);Kfit[1,1] *= np.exp(best.x[4])
    return {'R': cv2.Rodrigues(best.x[:3])[0], 'K': Kfit, 'lag': float(best.x[3]),
            'train_median_px': float(np.median(np.linalg.norm(residual(best.x).reshape(-1,2),axis=1))),
            'jacobian_singular_values': singular.tolist()}


def fit_dataset(dataset: dict, *, cancel=None, progress=None) -> dict:
    """Live captured observations, temporal 60/40 split, fixed GNSS camera centers.

    The minimum 12 train + 8 test rows is an engineering admission budget,
    not a statistical accuracy guarantee. No GT-error threshold was invented.
    """
    import numpy as np
    import cv2
    observations = [copy.deepcopy(row) for row in dataset['observations'] if row.get('included')]
    if any(row.get('admission_errors') for row in observations):
        raise ValueError('시각·카메라 조건이 부적합한 관측은 다시 포함할 수 없습니다. 별도 측정 자료를 선택하세요.')
    if len({row['id'] for row in observations}) != len(observations):
        raise ValueError('관측 ID가 중복됩니다. 한 측정 자료를 중복 선택하지 마세요.')
    for row in observations:
        for side in ('left','right'):
            camera = dataset['cameras'][side]
            uv = row[side+'_uv']
            if len(uv) != 2 or not all(math.isfinite(float(v)) for v in uv) or not (0 <= uv[0] < camera['width_px'] and 0 <= uv[1] < camera['height_px']):
                raise ValueError('보정에 포함된 검출점이 원본 영상 밖입니다. 점을 수정하거나 제외하세요.')
    observations.sort(key=lambda row: (row['left_time_s']+row['right_time_s'])/2)
    cut = int(len(observations)*.6)
    if cut < MIN_TRAIN or len(observations)-cut < MIN_TEST:
        raise ValueError('보정에 최소 12쌍, 뒤쪽 시간 구간 검증에 최소 8쌍이 필요합니다. 총 20쌍 이상을 준비하세요.')
    train, test = observations[:cut], observations[cut:]
    track = dataset['track']
    fitted = {};cameras = {};metrics = {}
    for side in ('left', 'right'):
        checkpoint(cancel)
        if progress:
            progress(f'{side}: 위치 고정·회전·초점거리·시각 보정 중')
        camera = copy.deepcopy(dataset['cameras'][side])
        K = _array(camera['camera_matrix'], (3,3), f'{side}.K')
        D = np.asarray(camera['distortion_coefficients'], dtype=float)
        C = np.median([row[f'{side}_center_ned_m'] for row in observations],axis=0)
        times = np.array([row[f'{side}_time_s'] for row in train])
        uv = np.array([row[f'{side}_uv'] for row in train])
        fit = _fit_camera(track,times,uv,K,D,C,cancel=cancel)
        fitted[side] = {**fit,'C':C,'D':D}
        camera.update(camera_matrix=fit['K'].tolist(), rotation_ned_from_camera_rdf=fit['R'].T.tolist(), center_ned_m=C.tolist())
        cameras[side] = camera
        test_t = np.array([row[f'{side}_time_s'] for row in test])+fit['lag']
        X, valid = interpolate_track(track,test_t)
        if not bool(np.all(valid)):
            raise ValueError('검증 구간이 GNSS 기록 밖이거나 GNSS 공백을 포함합니다.')
        predicted = cv2.projectPoints(X,cv2.Rodrigues(fit['R'])[0],-fit['R']@C,fit['K'],D)[0].reshape(-1,2)
        error = np.linalg.norm(predicted-np.array([row[f'{side}_uv'] for row in test]),axis=1)
        metrics[side+'_reprojection_px'] = float(np.median(error))
    checkpoint(cancel)
    Ps=[];uvs=[]
    for side in ('left','right'):
        f=fitted[side]
        Ps.append(np.column_stack([f['R'],-f['R']@f['C']]))
        uv=np.array([row[f'{side}_uv'] for row in test])
        uvs.append(cv2.undistortPoints(uv.reshape(-1,1,2),f['K'],f['D']).reshape(-1,2).T)
    h=cv2.triangulatePoints(*Ps,*uvs)
    if not np.isfinite(h).all() or np.any(abs(h[3]) < 1e-12):
        raise ValueError('검증 구간 삼각측량이 유한한 위치를 만들지 못했습니다.')
    Y=(h[:3]/h[3]).T
    mid_t=np.array([(row['left_time_s']+fitted['left']['lag']+row['right_time_s']+fitted['right']['lag'])/2 for row in test])
    GT,valid=interpolate_track(track,mid_t)
    if not bool(np.all(valid)):
        raise ValueError('검증 기준 시각의 GNSS가 없습니다.')
    midpoint=(fitted['left']['C']+fitted['right']['C'])/2
    errors=np.linalg.norm(Y-midpoint,axis=1)-np.linalg.norm(GT-midpoint,axis=1)
    positive=np.logical_and(*[((Y-fitted[side]['C'])@fitted[side]['R'].T)[:,2]>0 for side in ('left','right')])
    if int(positive.sum()) < MIN_TEST:
        raise ValueError('카메라 앞에 복원되는 검증 관측이 8쌍보다 적습니다. 검출과 촬영 시각을 확인하세요.')
    metrics.update(state='ESTIMATED', train_count=len(train),test_count=len(test),
                   excluded_count=len(dataset['observations'])-len(observations), rejected_depth_count=int((~positive).sum()),
                   range_mae_m=float(np.mean(abs(errors))), position_rmse_m=float(np.sqrt(np.mean(np.sum((Y-GT)**2,axis=1)))),
                   accepted_range_mae_m=float(np.mean(abs(errors[positive]))),
                   accepted_position_rmse_m=float(np.sqrt(np.mean(np.sum((Y[positive]-GT[positive])**2,axis=1)))),
                   positive_depth_fraction=float(positive.mean()))
    identity_rows=[{key:row.get(key) for key in ('id','left_time_s','right_time_s','left_uv','right_uv','included','left_image_sha256','right_image_sha256')} for row in observations]
    observation_hash=hashlib.sha256(canonical_json_bytes({'observations':identity_rows})).hexdigest()
    Rl,Rr=fitted['left']['R'],fitted['right']['R']
    profile={'schema':SCHEMA,'method_id':METHOD_ID,'solver_id':SOLVER_ID,
             'profile_id':'drone-gnss-'+uuid.uuid4().hex,'solver_config_id':'fixed-center-joint-soft-l1-v1',
             'solver_run_id':uuid.uuid4().hex,'observation_set_id':observation_hash,
             'created_utc_ns':time.time_ns(),'coordinate_contract':COORDINATE_CONTRACT,
             'height_contract':dataset.get('height_contract','local NED common MSL differences'),
             'origin_gps':copy.deepcopy(dataset['origin_gps']),'cameras':cameras,
             'stereo':{'rotation_left_to_right':(Rr@Rl.T).tolist(),
                       'translation_left_to_right_m':(Rr@(fitted['left']['C']-fitted['right']['C'])).tolist()},
             'timing':{'basis':'app_receive_monotonic','state':'SESSION_ESTIMATED',
                       'left_offset_s':fitted['left']['lag'],'right_offset_s':fitted['right']['lag'],
                       'source_stream_identity':{side:copy.deepcopy(observations[0].get(side+'_stream_identity',{})) for side in ('left','right')}},
             'validation':metrics,'provenance':{'session_id':dataset.get('session_id',''),
                       'measurement_sources':copy.deepcopy(dataset.get('sources',[])),
                       'gnss_sources':copy.deepcopy(track.get('sources',[])),
                       'train_observation_ids':[row['id'] for row in train],'test_observation_ids':[row['id'] for row in test]},
             'assumptions':['GNSS antenna centers proxy optical centers; lever arms unmeasured',
                            'receive-time fitted offsets are session estimates, not verified exposure synchronization',
                            'same camera/raster/zoom and physical installation required',
                            'same-session temporal validation does not certify new-day accuracy'],
             'optimizer':{'starts_s':[-.5,0,.5],'offset_bounds_s':[-1.5,1.5],'focal_scale_bounds':[.7,1.3],
                          'loss':'soft_l1','f_scale_px':3,'max_nfev_per_start':150}}
    profile['profile_sha256']=hashlib.sha256(canonical_json_bytes(profile)).hexdigest()
    return validate_profile(profile)
