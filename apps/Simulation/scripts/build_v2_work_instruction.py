"""Author the v2 instruction package. This program never launches a simulation."""
from __future__ import annotations

import hashlib
import json
import math
import shutil
from pathlib import Path

SIM = Path(__file__).resolve().parents[1]
DEST = SIM / '작업지시서/stereo_calibration_39run_package_v2'
PARENT = SIM / '작업지시서/stereo_calibration_39run_package_v1_2'
PILOTS = ['G0-P0-R01', 'G0-P4-R01', 'G0-V0-R01', 'G1-P4-R01']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, text):
    (DEST / name).write_text(text.strip() + '\n', encoding='utf-8')


def dump(name, value):
    save(name, json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))


def main():
    manifest = json.loads((PARENT/'04_run_manifest.json').read_text(encoding='utf-8-sig'))
    assert manifest['total'] == len(manifest['runs']) == 39
    assert len({r['run_id'] for r in manifest['runs']}) == 39
    assert len({r['seed_requested'] for r in manifest['runs']}) == 39
    DEST.mkdir()
    shutil.copy2(PARENT/'04_run_manifest.json', DEST/'04_run_manifest.json')
    (DEST/'resources').mkdir()
    font_root = SIM/'docs/papers/calibration_path_audit/fonts'
    for name in ['NanumGothic-Regular.ttf','OFL.txt']:
        shutil.copy2(font_root/name, DEST/'resources'/name)
    spec = {
        'schema_version':'gazebo_work_instruction_contract_v2', 'document_version':'2.0',
        'status':'INSTRUCTION_READY_RUNTIME_PREPARATION_REQUIRED',
        'authoring_session_execution':False, 'next_session_user_invocation_required':True,
        'purpose':'Collect 39 NEW Gazebo flights; estimate new MC100 calibration on NEW calibration images; compare with preserved old MC100 baseline.',
        'runtime_protocol':{'family_to_preserve':'stereo_calibration_campaign_v1_2',
                            'document_version_is_not_runtime_protocol_version':True,
                            'do_not_pass_protocol_version_2p0_to_existing_cli':True,
                            'new_campaign_id_proposal':'paper1_gazebo_v2_001', 'new_experiment_revision':'v2.0'},
        'paths':{'simulation_root_from_package':'../..',
                 'proposed_new_campaign_from_simulation_root':'recordings/stereo_v1_1/paper1_gazebo_v2_001',
                 'proposed_development_root_from_simulation_root':'recordings/stereo_v1_1/paper1_gazebo_v2_dev_001',
                 'old_campaign_from_simulation_root':'recordings/stereo_v1_1/paper1_v1_2_001',
                 'old_baseline_from_simulation_root':'outputs/paper_reanalysis_20261106_002/mc100_reuse',
                 'backup_from_simulation_root':'backups/MC100_preservation_20261021_101053',
                 'execution_ledger_proposal_from_simulation_root':'docs/changes/paper1-gazebo-v2/verification.md'},
        'flights':{'planned_slots':39,'new_calibration_flights':31,'new_validation_flights':8,
                   'G0':{'calibration_paths':['P0','P1','P2','P3','P4'],'repetitions':5,'calibration':25,'validation':5},
                   'G1':{'calibration_paths':['P0','P4'],'repetitions':3,'calibration':6,'validation':3},
                   'run_manifest_file':'04_run_manifest.json','run_manifest_sha256':sha(DEST/'04_run_manifest.json'),
                   'preserve_parent_run_ids_sequences_and_requested_seeds':True,'pilot_order':PILOTS,
                   'pilots_are_included_in_39':True,'development_and_technical_attempts_are_additional':True},
        'motion':{'cruise_speed_3d_mps':5.0,'speed_parameterization':'3D arc length',
                  'approach_angle_deg':20.0,'straight_nominal_science_down_component_mps':5*math.sin(math.radians(20)),
                  'requested_MPC_Z_VEL_MAX_DN_mps':2.0,'parameter_scope':'vertical NED Down limit, not total flight speed',
                  'ramp_s':5,'reference_hz':50,'acceleration_limit_mps2':3.0,
                  'tracking_p95_warning_m':1.0,'tracking_warning_is_hard_fail':False,
                  'aircraft_roll_pitch':'flight dynamics; do not clamp to zero'},
        'coordinates':{'world_position':'ENU [east,north,up] metres','controller_position':'PX4 NED [north,east,down]',
                       'camera_rays':'optical RDF [right,down,forward]',
                       'vehicle_reference':'base_link origin; recorded alias vehicle_reference_link; offset [0,0,0]',
                       'quaternion_order':'XYZW; store orientation frame separately',
                       'raw_camera_entity_orientation':'Gazebo camera-link FLU; convert with camera_frame_contract before using optical R_WC',
                       'reported_angles':'phi optical-forward roll, theta correction to nominal elevation, psi clockwise North-to-East heading',
                       'angle_units':'compute radians/covariance radians squared; report degrees'},
        'camera':{'left_center_enu_m':[-12.5,0,.1],'right_center_enu_m':[12.5,0,.1],'baseline_m':25,
                  'resolution_px':[1280,720],'nominal_fx_fy_px':[8241.646774127139,8241.646774127139],
                  'principal_point_px':[640,360],'elevation_deg':20,'clip_far_m':1000,
                  'actual_K_D_and_optical_pose_must_be_recorded':True,
                  'actual_heading_deg':{'G0':{'left':0,'right':0},'G1':{'left':.5,'right':-.5}},
                  'primary_initial_heading_deg':{'G0':{'left':0,'right':0},'G1':{'left':0,'right':0}},
                  'G1_do_not_double_inject_Y6':True,
                  'required_trace':['actual','initial','estimated','initial_error','estimated_error'],
                  'centers_in_estimator':'fixed noisy measured optical centers; not optimized'},
        'capture':{'camera_hz':20,'gt_min_hz':50,'gt_preferred_hz':100,'pair_tolerance_s':.001,'max_gt_gap_s':.04,
                   'clock':'simulation timestamp and epoch; do not subtract offline UTC from simulation time',
                   'compression':'zstd lossless message compression','store_unmatched_and_nondetected':True,
                   'detector_mode':'offline postprocess; no real-time latency claim',
                   'detector':{'weight_sha256':'8a2204bf2ed7c09b9dbabeaa1c1e984ab482c10325e2387150e23d8daa3cb777',
                               'ultralytics':'8.4.127','class':'UAV','confidence':.1,'nms_iou':.7,'imgsz':736,'max_det':1}},
        'parameter_application_contract':{'requested_mps':2.0,'apply_before_mode_and_arm':True,
                                          'sequence':['read identified target','PARAM_SET if needed','consume matching SET echo','independent PARAM_REQUEST_READ'],
                                          'required_status':['CONFIRMED','ALREADY_SET'],
                                          'failure_policy':'stop before mode/arm; persist actual unknown as null, never fallback to prior value',
                                          'persist_each_flight':['requested value','before value','independent actual readback','status','target IDs','events','SHA256 links']},
        'analysis':{'mode':'NEW calibration on NEW images; old MC100 is a separate baseline',
                    'default_imu_actual_sigma_deg':.02,'default_imu_assumed_sigma_deg':.02,
                    'mc_identifiers':list(range(100)),'methods':['A_rtk_independent','B_rtk_joint','C_no_drone_rtk_joint'],
                    'variants':['RPY_IMU','YAW_ONLY'],'G0_primary_yaw_case':'Y0','G1_primary_yaw_case':'G1_PRIMARY_ZERO',
                    'calibration_unique_pairs':200,'selection':'chronological unique time-stratified fixed-bin-center matching',
                    'evaluation_pairs':'ALL original NEW V0 both-detected science pairs; no 200-pair V0 subsampling',
                    'primary_expected_result_slots':18600,'G0_primary_slots':15000,'G1_primary_slots':3600,
                    'group_count':42,'planned_runs_per_group':{'G0':500,'G1':300},
                    'manuscript_MC20_identifiers':list(range(0,100,5)),'manuscript_subset_result_slots':3720,
                    'camera_rtk_sigma_enu_m':[.02,.02,.04],'drone_rtk_sigma_enu_m':[.02,.02,.04],'drone_rtk_hz':10,
                    'paired_draw_policy':'same model and standardized camera draws for matching rig/repetition/MC; new drone RTK uses new GT; do not copy old noisy positions into a new trajectory',
                    'rtk_interpolation':'linear position; retained earlier-endpoint working covariance; ignored temporal covariance explicitly documented',
                    'loss':'Huber image only, standardized scale 1.345; quadratic IMU/RTK terms',
                    'inner_updates':10,'outer_max_nfev':500,'yaw_prior':'none','camera_translation_variables':0,
                    'freeze_before_V0_position_errors':True,'truth_access':'offline sensor producer and post-freeze evaluator only',
                    'insufficient_pairs':'retain run and explicit unavailable/failure result slots; never duplicate frames or silently drop planned cases',
                    'sigma_six_level_extension':{'default_enabled':False,'levels_deg':[.001,.005,.01,.02,.05,.1],
                                                'G0_slots_if_enabled':90000,'with_G1_primary_slots':93600,
                                                'requires_separate_analysis_scope_and_resource_estimate':True},
                    'other_controls':'yaw initial sweeps, shuffle and loss diagnostics are separately planned postprocessing, not extra Gazebo flights'},
        'comparison':{'required':['old calibration / old V0 preserved baseline','new calibration / new V0 primary'],
                      'optional_diagnostic':'old calibration / new V0 only after camera geometry/intrinsics/sensor policy compatibility checks',
                      'no_pooling_old_new':True,'do_not_label_old_calibration_as_new_calibration':True,
                      'scene_controller_changes':'record all differences; do not attribute every old-new change solely to descent limit'},
        'storage':{'measured_old_39_recording_and_top_level_bytes':7747895984,
                    'measured_old_baseline_analysis_approx_gb':11,'recommended_working_free_bytes':50_000_000_000,
                    'must_recheck_actual_preflight_storage_policy':True,'estimate_is_not_a_hard_upper_bound':True},
    }
    parent_spec = json.loads((PARENT/'03_experiment_spec.json').read_text(encoding='utf-8-sig'))
    spec['parent_scientific_contract'] = {
        'path_from_simulation_root':'작업지시서/stereo_calibration_39run_package_v1_2/03_experiment_spec.json',
        'sha256':sha(PARENT/'03_experiment_spec.json'),
        'legacy_trajectory_D_alias':'world North N in metres, not camera optical depth',
    }
    spec['trajectories'] = {name:{'role':row['role'],'shape':row['shape'],
                                  'east_amplitude_m':row['amplitude_m'],
                                  'north_start_m':row['D_start_m'],'north_end_m':row['D_end_m']}
                            for name,row in parent_spec['trajectories'].items()}
    spec['trajectory_equations'] = {'s_domain':[0,1],'N':'N_start+(N_end-N_start)*s',
                                    'U':'N*tan(20deg)','straight_E':'0',
                                    'bow_E':'A*sin(pi*s)^2','single_s_E':'A*sin(2*pi*s)^3',
                                    's_is_spatial_progress_not_uniform_time':True}
    spec['motion'] = {**parent_spec['motion'],**spec['motion']}
    spec['motion'].pop('tracking_p95_warning_m',None)
    spec['vehicle'] = parent_spec['vehicle']
    spec['environment'] = parent_spec['environment']
    dump('03_experiment_spec_v2.json',spec)
    readiness = {
        'schema_version':'v2_execution_readiness_v1','runtime_ready':False,'flight_executed_in_authoring_session':False,
        'gaps':[
            {'id':'R-PARAM','status':'IMPLEMENTATION_REQUIRED','owner':['workbook_campaign.py','campaign_run.py','flight_controller.py'],
             'observed':'--descent-limit-mps currently requires --development; serial formal run/resume do not propagate it',
             'required':'frozen v2-only declared parameter -> single/serial/resume launch -> before-arm independent readback gate; keep legacy readonly behavior'},
            {'id':'R-WORKBOOK','status':'PREPARATION_REQUIRED','owner':['config/campaign','workbook_campaign.py','campaign_preflight.py'],
             'observed':'development comparison workbook only updates six environment hashes and is still v1.2 campaign metadata',
             'required':'new campaign ID/revision and declared 2.0 setting in separate frozen workbook/schema; retain compatible runtime protocol family unless a real migration is implemented'},
            {'id':'R-ANALYSIS','status':'IMPLEMENTATION_REQUIRED','owner':['analysis execution and reporting'],
             'observed':'legacy analyzer runs extra yaw/scopes; current reuse report handles archived G0, not new G0+G1 primary',
             'required':'explicit 18600 primary matrix, G0/G1 5-versus-3 flight counts, 200 calibration/all-V0 evaluation, unavailable-result bookkeeping and stage freeze'},
        ],
        'next_session_proof':['focused unit/negative tests','actual source and installed asset parity','live no-flight preflight','first four formal pilot records','39-slot census','18600-slot analysis census and independent arithmetic','XLSX formulas and visual QA'],
        'preflight_has_side_effects':'campaign_preflight starts SITL and a short capture even though it does not fly',
    }
    dump('05_execution_readiness.json',readiness)
    pages = [
        ('작업지시서 v2',[
            ('p','새 세션에서 교정·검증 전체 39회를 새로 수행하고, 새 영상으로 새 MC100 기준 결과를 작성한다. 이번 세션의 산출물은 이 작업지시서와 인계 패키지다. 현재 패키지를 작성하면서 새 SITL·비행·교정은 실행하지 않았다.'),
            ('h','확정한 범위'),
            ('table',[['구분','v2 기준'],['새 Gazebo 비행','G0 30회 + G1 9회 = 39개 슬롯'],['새 교정 / 새 검증','교정 31회 / V0 검증 8회'],['경로 이동속도','3차원 경로 길이 기준 5 m/s 유지'],['최대 하강속도','MPC_Z_VEL_MAX_DN = 2.0 m/s 요청·확인'],['주 분석','IMU 0.02°, MC100, A/B/C, RPY_IMU·YAW_ONLY'],['기존 MC100','별도 비교 기준으로 보존; 새 교정값으로 이름만 변경하지 않음']]),
            ('p','5 m/s는 경로 이동속도이고 2.0 m/s는 수직 하강 성분의 상한이다. 20° 직선 경로를 3차원 속도 5 m/s로 이동할 때 필요한 기준 하강속도는 약 1.7101 m/s다. 두 값을 혼동해 이동속도를 2 m/s로 낮추지 않는다.'),
            ('h','문서 준비와 실행 준비의 차이'),
            ('p','이 패키지는 다음 세션이 수행할 계약이다. 현재 정식 39회 실행기에 2.0 m/s를 전달하는 기능과 새 primary 분석 범위 선택은 준비가 필요하다. 05_execution_readiness.json의 공백을 구현·검증하기 전에는 v2 정식 비행을 시작하지 않는다.'),
            ('p','문서 버전 2.0과 프로그램의 런타임 protocol_version은 다르다. 현재 지원되는 v1.2 프로토콜 계열을 우선 유지한다. 기존 CLI에 --protocol-version 2.0을 임의로 전달하면 안 된다.'),
        ]),
        ('좌표와 기록 기준',[
            ('table',[['항목','기준'],['기체 위치 정답','base_link 원점. vehicle_reference_link는 영 오프셋 별칭'],['세계 위치 / 오차','ENU [East, North, Up], m'],['PX4 위치 / 속도','NED [North, East, Down]; ENU와 변환을 명시'],['카메라 광선','optical RDF [Right, Down, Forward]'],['카메라 원시 자세','Gazebo camera-link FLU, XYZW quaternion'],['카메라 자세 변환','camera_frame_contract로 optical-to-world R_WC로 변환'],['각도','내부 rad / covariance rad², 보고 °']]),
            ('p','카메라 광학 중심은 ENU (-12.5, 0, 0.1) m와 (+12.5, 0, 0.1) m로 고정한다. baseline은 25 m, 해상도는 1280×720, nominal elevation은 20°다. CameraInfo의 실제 K/D와 실제 광학 중심·회전도 보존하여 분석 입력과 일치하는지 확인한다.'),
            ('table',[['그룹','실제 heading L / R','주 분석 초기 heading L / R'],['G0','0° / 0°','0° / 0°'],['G1','+0.5° / -0.5°','0° / 0°']]),
            ('p','G1은 광학 중심을 유지한 실제 렌더링 설치각 변화다. 추정기의 초기값만 바꾸어 대체하지 않는다. G1의 주 분석에 Y6를 다시 더해 이중 오차를 주입하지 않는다.'),
            ('p','실제 설치각, 실제 최적화 초기값, 추정값, 초기오차, 최종오차를 서로 다른 필드로 저장한다. phi는 optical-forward roll, theta는 nominal elevation에 대한 correction, psi는 North에서 East로 증가하는 heading이다. 설치 elevation 20°와 pitch correction 0°를 구분한다.'),
            ('p','카메라 장착 IMU와 드론 자세를 혼동하지 않는다. 카메라 위치는 noisy RTK 측정값에 고정하고 최적화 변수로 두지 않는다. 안테나 레버암이 확인되지 않았다면 null과 적용범위를 기록한다. 기준점 영 오프셋은 검증된 별칭 계약이다.'),
        ]),
        ('새 세션의 구현 준비',[
            ('h','정식 2.0 m/s 적용 경로'),
            ('p','현재 --descent-limit-mps는 --development 단일 run에서만 허용된다. workbook/schema의 명시적 v2 설정을 frozen plan, effective_config, run manifest, controller 인자에 연결한다. 단일 정식 pilot, 전체 정식 run, resume가 모두 같은 계약을 사용해야 한다. 개발시험 39개를 정식 슬롯으로 재분류하거나 전역 제한을 단순 제거하는 방식으로 우회하지 않는다.'),
            ('p','각 비행에서 mode 변경·arm 전에 식별된 PX4 target의 기존 값을 읽고, 필요한 경우 PARAM_SET을 보낸다. SET echo를 소비한 뒤 별도의 PARAM_REQUEST_READ로 실제 2.0을 확인한다. CONFIRMED 또는 ALREADY_SET 외에는 비행을 시작하지 않는다. 확인 실패 시 현재 값은 null이며 이전 읽기값을 현재 값으로 대체하지 않는다.'),
            ('h','전용 frozen workbook'),
            ('p','새 campaign ID/revision과 2.0 설정을 가진 별도 workbook을 준비한다. 기존 개발 비교 workbook은 여섯 EnvironmentContract hash만 갱신한 파일이며, 이것만 복사해도 정식 2.0 기능이 생기는 것은 아니다. source/installed world·model·publisher의 실제 hash와 좌표 parity를 검증한다. 바뀐 hash는 실제 변경 근거와 함께 버전 관리한다.'),
            ('h','새 primary 분석 선택'),
            ('p','기존 analyze_campaign의 기본 실행은 여러 yaw·scope를 포함한다. 이를 18,600건 전용 명령으로 소개하지 않는다. 기존 public solver와 센서 생성·pair selection·freeze/evaluation 구조를 재사용하되 G0 Y0와 G1 primary-zero, 교정200/전체V0만 선택하는 실행계획과 집계를 구현한다. G0만 받는 현재 재사용 보고기를 G1에 이름만 바꾸어 사용하면 안 된다.'),
            ('p','집중 검증에는 설정 전달·누락, 잘못된 target/echo, timeout/cancel, uncertain write, 기존 main readonly 회귀, 부분 실행·재개, source 변조, 표본·그룹 수를 포함한다. 테스트 통과를 실제 비행 성능이나 정식 실행 준비 완료로 대신하지 않는다.'),
        ]),
        ('39회 수집 순서',[
            ('p','04_run_manifest.json의 기존 39개 ID, sequence, requested seed를 그대로 유지한다. 새 캠페인 루트를 사용하여 기존 기록과 섞지 않는다. 실제 실행 순서는 아래 pilot 네 개를 먼저 수행한 후 나머지 35개다. pilot 네 개도 39개 안에 포함되며 중복 비행을 추가하지 않는다.'),
            ('table',[['순서','정식 pilot'],*[[str(i+1),x] for i,x in enumerate(PILOTS)]]),
            ('table',[['경로','세계 North 범위','East 형태 / amplitude'],
                      ['P0','400 → 300 m','직선 / 0 m'],['P1','400 → 300 m','단측 bow / 3 m'],
                      ['P2','400 → 300 m','단측 bow / 6 m'],['P3','400 → 300 m','양측 single-S / 3 m'],
                      ['P4','400 → 300 m','양측 single-S / 6 m'],['V0','600 → 400 m','직선 / 0 m']]),
            ('p','pilot은 한 개씩 실행하고 raw/QC/실제 파라미터·기하를 확인한 뒤 다음으로 간다. 새 controller·환경을 freeze한 후 정식 수집을 시작한다. 조종 튜닝이 필요하면 별도 development 자료를 사용하고 튜닝 전후 정식 기록을 같은 조건으로 합치지 않는다.'),
            ('p','V0의 최종 위치오차는 방법·hyperparameter·경로 선택을 고정한 뒤 열어본다. 현재 프로그램이 잠가 둔 formal V0 tracking/위치평가를 pilot 검토 편의를 위해 우회하지 않는다. 개발시험의 조종 진단과 정식 최종시험을 분리한다.'),
            ('p','카메라 20 Hz, GT 최소 50 Hz, stereo 허용차 1 ms, GT 보간 최대 gap 40 ms를 확인한다. unique source-frame pair, unmatched 및 미검출 기록을 보존한다. raw는 lossless ZSTD로 저장하고 영상 overlay만 남기는 방식은 사용하지 않는다.'),
            ('p','현재 구조는 headless raw capture 후 YOLO 후처리다. weights SHA, Ultralytics 8.4.127, UAV class, confidence 0.10, NMS 0.70, imgsz 736, max_det 1을 고정한다. offline replay UTC와 simulation exposure 시간을 빼서 실시간 지연으로 보고하지 않는다.'),
            ('p','현재 관측에서 /home 여유는 약 679 GB였다. 기존 같은 설정의 39회 기록·상위 로그는 약 7.75 GB, 기존 MC100 기준 결과는 약 11 GB였다. 작업 공간 여유 50 GB 이상을 계획하되 매 비행 전 실제 preflight의 공간 기준도 통과해야 한다. 이 추산을 하드 상한이나 preflight 우회 근거로 쓰지 않는다.'),
        ]),
        ('QC와 실패 보존',[
            ('h','추종 경고와 위치 정확도'),
            ('p','tracking P95 1 m는 현재 경고 기준이며 자동 비행 실패 기준이 아니다. 고도 추종이 좋아졌다는 사실만으로 North/전체 3D 추종 경고가 해소됐다고 하지 않는다. 기존 개발시험에서는 2.0 적용 후 Up RMSE가 P0 약 0.130 m, V0 약 0.189 m였지만 North 잔차와 P0의 3D 경고가 남았다. 조건당 1회 결과다.'),
            ('p','v2에서도 ENU 축별 tracking, 3D P95, nominal reference 하강 요구량과 실제 readback을 따로 기록한다. 5 m/s 실행이 끝까지 진행됐다는 것, 2.0 readback, 정확한 고도 추종은 서로 다른 검증 항목이다. 기준을 낮추거나 불리한 구간을 잘라 경고를 없애지 않는다.'),
            ('h','재시도 규칙'),
            ('p','스트림 누락·손상·잘못된 고정설정·기록기 실패 등 기술적 원인을 고친 경우에만 같은 run ID/requested seed로 attempt를 증가시켜 재시도한다. 원 attempt는 보존한다. 반복 기술 실패 두 번이면 원인을 정리하고 공통 원인을 해결한 뒤 진행한다.'),
            ('p','정상 기록의 낮은 검출률, 큰 위치오차, 수렴 실패, 동역학/조종 성능 실패는 결과다. 성능이 좋아질 때까지 같은 조건을 반복해 성공한 것만 선택하지 않는다. 기준 모델·경로·제어기·환경을 바꾸면 새 실험 revision/root로 분리한다.'),
            ('h','시드와 상태'),
            ('p','요청 seed와 실제 적용된 stochastic component를 기록한다. 지원하지 않는 RNG는 seed_effective=false 또는 unknown으로 표시하고 39회가 모두 독립 확률 실험이라고 주장하지 않는다. MC100은 고정 영상에 대한 센서오차 반복이며 100회 비행이 아니다.'),
            ('p','중단·재개는 실제 프로세스와 원파일/QC를 다시 확인한다. lock 파일이나 RUNNING 문자열만으로 프로세스가 살아 있다고 판단하지 않는다. 확인된 종료 프로세스의 부분 자료를 보존하고 완료·실패 상태를 근거로 정리한다.'),
        ]),
        ('새 MC100 분석',[
            ('table',[['대상','주 분석 결과 슬롯'],['G0 Y0','25 교정 비행 × 100 MC × 3 방법 × 2 자세 형식 = 15,000'],['G1 primary zero','6 교정 비행 × 100 MC × 3 방법 × 2 자세 형식 = 3,600'],['합계','18,600 결과 슬롯 / 42개 조건 집단'],['그룹별 반복','G0 500 runs, G1 300 runs'],['원고 MC20 부분집합','식별자 0,5,...,95 / 전체 3,720 슬롯']]),
            ('p','이번에는 교정 영상 자체가 새로 생성되므로 새 영상에서 새 교정값을 추정한다. 기존 MC100은 별도 baseline이다. old calibration을 new V0에 적용한 진단을 new calibration 성능으로 부르지 않는다. 주 분석에서 RPY_IMU는 6개 각도, YAW_ONLY는 같은 IMU 측정 roll/pitch를 고정한 2개 yaw를 추정한다.'),
            ('p','IMU actual/assumed sigma는 우선 모두 0.02°다. camera RTK와 drone RTK ENU sigma는 0.02/0.02/0.04 m, drone RTK는 10 Hz다. 동일 rig/반복/MC에서 camera draw를 공유한다. 새 drone RTK 좌표는 새 GT에 오차를 더해 생성하며 과거 noisy 좌표를 새 궤적에 복사하지 않는다.'),
            ('p','기존 working covariance 정책은 명시적으로 유지한다. RTK 위치는 선형 보간하되 이전 endpoint covariance를 사용하는 근사와 시간 상관 미반영을 기록한다. 정확한 보간 covariance를 별도 검증한다면 같은 입력의 paired 분석으로 버전·결과를 분리한다.'),
            ('p','Huber는 영상 residual에만 scale 1.345로, RTK/IMU는 quadratic으로 적용한다. 내부 갱신 10회, outer 최대 500회, yaw prior 없음, 카메라 translation 최적화 없음 등 실제 소스를 freeze한다. solver 입력에는 noisy 측정값과 영상만 전달하고 GT는 센서 생성·freeze 후 평가에 한정한다.'),
            ('p','각 교정에 distinct time-stratified 200쌍을 사용하고, 대응하는 새 V0 science의 전체 양안 검출쌍을 평가한다. 재구성 후 GT를 정렬한다. 200쌍 미달·수렴 실패·유효점 0을 명시하고 planned 분모에서 조용히 제외하지 않는다. MC100/MC20의 표본 선택은 같은 결과에서 수행한다.'),
        ]),
        ('비교 결과와 완료 기준',[
            ('h','비교할 두 결과'),
            ('p','기존 calibration / 기존 V0는 보존된 baseline, 새 calibration / 새 V0는 v2 primary다. G0/G1, 경로, 반복, MC, detector, 실제 카메라 기하와 센서 정책을 맞춰 비교한다. 현재 전달된 기존 기준 보고서는 G0만 포함하므로 G1 비교에는 원동결 G1_PRIMARY_ZERO를 따로 검증한다.'),
            ('p','선택 진단 old calibration / new V0는 기하·intrinsics·센서 실현의 동등성을 확인한 경우만 수행한다. world/조명/visual model/제어기/초기조건이 달라지면 모두 기록하고 모든 개선을 하강 상한 하나의 효과로 돌리지 않는다.'),
            ('h','필수 산출물'),
            ('p','새 39개 슬롯의 실제 원기록·카메라/GT·실제 parameter readback·모델/환경/코드 SHA, 전체 attempt/QC, frozen 분석 계획, 18,600개 주 분석 결과 또는 명시적 실패/미실행 사유, 전체 V0 시점별 추정·GT·오차·validity flag를 보존한다.'),
            ('p','방법/자세/경로/그룹별 finite 수, 평균·비행간 SD·median/q95, zero-valid, 수렴, 검출/재구성 유효율, 1/2/5/10 m run 목표 달성을 보고한다. 개별·공통·차동 yaw와 roll/pitch 오차를 계산한다. 차동 부호는 L−R, North N는 광학 깊이와 구분한다.'),
            ('p','코드 산출값과 연결된 JSON/CSV, 과학그림, 계산근거 XLSX와 Formula Map, 입력수정 전파·빈값/0·오류 scan, 시각 QA를 포함한다. 다른 계산식으로 대표값·극단 실패를 독립 검산한다. 수렴·유효 재구성이 정확도를 보장하지 않는다는 점을 유지한다.'),
            ('h','추가 조건은 별도 단계'),
            ('p','G0 6개 IMU 수준 확장 시 90,000개, G1 primary 포함 93,600개 슬롯이 된다. 기본 18,600개와 혼동하지 말고 실행 범위·자원을 먼저 갱신한다. shuffle은 pool·4성분 공동 이동·seed·실제 permutation·MC 공유 여부를, loss 비교는 MC ID·선택 규칙·inner/outer loss를 사전에 고정한다. 새 설정을 분실된 옛 설정이라고 쓰지 않는다.'),
        ]),
        ('새 세션 시작과 명령 구분',[
            ('p','새 세션은 Simulation 폴더를 작업 폴더로 열고 02_Codex_시작프롬프트.txt를 읽는다. AGENTS.md와 현재 skill을 적용하고, 03 수치 계약·04 39회 목록·05 준비 공백·06 소스 근거를 우선 확인한다. 07_validate_package.py는 문서/파일 검사만 수행하며 SITL을 시작하지 않는다.'),
            ('h','현재 존재하는 정적 계획 문법'),
            ('code','"$PY" campaigns/stereo_v1_1/workbook_campaign.py plan --workbook "$WORKBOOK"'),
            ('p','PY는 ROS/pymavlink/분석 의존성이 검증된 Python, WORKBOOK은 준비한 v2 전용 workbook, NEW_ROOT는 새 루트다. initialize는 파일을 생성한다. campaign_preflight는 SITL과 짧은 capture를 시작하므로 순수 정적 검사가 아니다.'),
            ('code','"$PY" campaigns/stereo_v1_1/workbook_campaign.py initialize \\\n  --workbook "$WORKBOOK" --output-root "$NEW_ROOT"'),
            ('code','"$PY" campaigns/stereo_v1_1/campaign_preflight.py \\\n  --workbook "$WORKBOOK" --output-root "$NEW_ROOT" --action all'),
            ('p','정식 run/resume 문법은 08_명령_참고.txt에 있다. 그 명령 자체가 현재 2.0을 보장하지 않는다. 새 세션에서 R-PARAM/R-WORKBOOK/R-ANALYSIS를 구현·검증한 후 실제 --help/source에 맞는 최종 명령을 기록하고 pilot부터 실행한다.'),
            ('p','새 세션 사용자가 이 지시문으로 실행을 시작하면 preflight → pilot → 나머지 슬롯 → freeze/분석 → 독립 검증 → 보고 순서로 진행한다. 같은 범위의 반복 승인을 매 단계 새로 요구하지 않는다. 과학적 범위를 바꾸거나 설정·기하의 동등성이 깨지면 그 변경만 별도로 정리한다.'),
            ('p','goal은 새 세션의 실제 도구 상태를 확인해 생성·재개한다. 완료되지 않은 기존 goal을 편의상 완료로 표시하거나 상태 파일을 직접 조작하지 않는다. verify-check 기록은 제안된 docs/changes/paper1-gazebo-v2/verification.md를 단일 원장으로 사용한다.'),
            ('p','이 패키지의 정적 검증 통과는 런타임 준비·실제 비행·새 MC100 분석의 통과가 아니다. 현재 실행 상태와 검증 범위는 05_execution_readiness.json 및 package_validation.json에서 구분한다.'),
        ]),
    ]
    dump('09_document_source.json',{'title':'작업지시서 v2','pages':pages})
    text=['작업지시서 v2','교정·검증 전체 39회 신규 수집 및 새 MC100 기준 결과','']
    for i,(title,blocks) in enumerate(pages,1):
        text += [f'{i}. {title}','']
        for kind,body in blocks:
            if kind=='table':text += [' | '.join(row) for row in body]
            else:text.append(body)
            text.append('')
    save('01_작업지시서_v2.txt','\n'.join(text))
    save('02_Codex_시작프롬프트.txt','''
이 패키지의 작업지시서 v2에 따라 새 Gazebo 교정·검증 39회와 새 MC100 기준 결과를 수행하자.
$moontaehyung:verify-check와 goal을 사용하라. 이 프롬프트를 실행 요청으로 받은 새 세션에서 시작한다.

1. 이 패키지가 Simulation/작업지시서/stereo_calibration_39run_package_v2에 있다고 보고 상위 Simulation과 저장소 루트를 실제 경로로 확인하라. 경로가 다르면 첨부 패키지 위치와 AGENTS.md로 소유 경로를 먼저 확정한다. 현재 skill 버전을 읽고 기존 산출물·미커밋 변경을 보존한다.
2. 01_작업지시서_v2.txt,03_experiment_spec_v2.json,04_run_manifest.json,05_execution_readiness.json,06_source_manifest.json을 읽고07_validate_package.py로 패키지를 확인한다. 08_명령_참고.txt의 현재 문법과 구현 필요 기능을 혼동하지 않는다.
3. 전체39회 신규다. 기존 MC100은 비교용 baseline이고 새 교정 영상에는 새 교정을 한다. 새 root를 사용하고 ID/sequence/requested seed39개는 유지한다. G0는25교정+5V0, G1은6교정+3V0다.
4. 경로3D속도5m/s와20°를 유지하고MPC_Z_VEL_MAX_DN=2.0을 각 비행 전 독립 readback으로 확인한다. 현재 이 설정은 development에만 전달되므로 정식 단일/전체/resume 경로를 frozen v2 선언에 한해 구현·검증한다. 개발39개를 정식으로 재분류하거나 저수준 controller로 슬롯 관리를 우회하지 않는다. 문서2.0과runtime protocol v1.2를 구분한다.
5. base_link 원점·world ENU·optical RDF·PX4 NED/FRD·raw camera FLU quaternion을 구분한다. G0실제heading0/0,G1+0.5/-0.5이며주분석초기yaw는둘다0/0이다. G1에Y6를이중주입하지않는다. 실제/초기/추정/오차각을별도저장한다.
6. 새v2 workbook/source-installed/world/model/환경을검증하고고정하라. preflight는SITL과짧은capture를실제로시작한다. 먼저정적검사·집중회귀·기능연결을통과시킨후실제preflight와pilot네개(G0-P0-R01,G0-P4-R01,G0-V0-R01,G1-P4-R01)를한개씩검증하고나머지35개를진행한다.
7. trackingP951m는경고이며2m위치RMSE기준과다르다. 성능이좋아질때까지재시도하지않는다. 기술실패는같은ID/seed의새attempt로보존하고공통원인부터해결한다. controller/환경변경전후기록은같은조건으로합치지않는다. formalV0위치오차는방법freeze후에연다.
8. 기본주분석은새영상의matched200교정/전체새V0평가,IMU0.02°·MC0..99·A/B/C·두자세형식이다. G0Y0 15000,G1primaryzero3600,합18600결과슬롯을명시하고G0/G1반복수5/3을구별한다. 원고MC20은동일결과의0,5,...95부분집합3720이다. legacy analyzer의기본all-yaw/all-scope실행이나oldfit 재사용기를이범위로부르면안된다. 필요한범위선택/집계구현을검증하라.
9. 기존카메라교정값으로새V0를평가하는것은선택진단이며새교정성능이아니다. 기존baseline과새primary를분리하고기하·K·센서·환경차이를모두기록하라. 6개IMU전수확장/셔플/loss는별도분석계획으로다루며없는결과를추정각비례로채우지않는다.
10. 실제프로세스handle·지속증거를확인하며새원장docs/changes/paper1-gazebo-v2/verification.md에slice별PASS/FAIL/NOT_RUN을기록한다. 독립검산·전체분모·누락/중복·실패분포·XLSX수식검증·시각QA를마친뒤에만완료한다. 새세션사용자가이프롬프트로실행을요청한범위의단계마다불필요한재승인을요구하지않는다. 기존goal이멈춰있고도구에resume이없다면그상태를정직하게알리고완료로위장하지않는다.
''')
    save('08_명령_참고.txt','''
현재 코드에서 확인한 문법과 v2 실행 준비 조건
작업 폴더는 Simulation. PY/WORKBOOK/NEW_ROOT/DEV_ROOT는 새 세션에서 실제 경로로 설정한다.

[정적 plan: 현재 존재]
"$PY" campaigns/stereo_v1_1/workbook_campaign.py plan --workbook "$WORKBOOK"

[초기화: 파일 생성, 현재 존재]
"$PY" campaigns/stereo_v1_1/workbook_campaign.py initialize --workbook "$WORKBOOK" --output-root "$NEW_ROOT"

[live preflight: SITL+짧은 capture, 비행 없음]
"$PY" campaigns/stereo_v1_1/campaign_preflight.py --workbook "$WORKBOOK" --output-root "$NEW_ROOT" --action all
--action all은preflight공간정책을고르는인자이며이명령이39회비행을실행하는것은아니다.

[현재 가능한 별도 development 2.0 형식]
"$PY" campaigns/stereo_v1_1/campaign_run.py run --output-root "$DEV_ROOT" --run-id G0-P0-R01 --frozen-workbook --development --descent-limit-mps 2.0
DEV_ROOT도같은workbook으로initialize/preflight가필요하다. 이비행은공식39개에포함되지않는다.

[정식 단일 run: 문법은 존재, v2 2.0 전달 기능은 구현 필요]
"$PY" campaigns/stereo_v1_1/campaign_run.py run --output-root "$NEW_ROOT" --run-id G0-P0-R01 --frozen-workbook
현재그대로실행하면요청2.0의전달을보장하지않는다. frozen v2 field에서전달·readback하는기능을구현한뒤사용한다.

[정식 전체 / 재개: 문법은 존재, v2 기능 검증 후 사용]
"$PY" campaigns/stereo_v1_1/workbook_campaign.py run --workbook "$WORKBOOK" --output-root "$NEW_ROOT"
"$PY" campaigns/stereo_v1_1/workbook_campaign.py resume --output-root "$NEW_ROOT"
pilot4개를먼저단일run으로검증한뒤전체/재개가완료slot을건너뛰는지확인한다.
campaign_run.py의all/resume는legacy source manifest경로이므로새XLSX의설정을자동사용한다고가정하지않는다.

[저장 QC 재검사]
"$PY" campaigns/stereo_v1_1/campaign_run.py qc --output-root "$NEW_ROOT"

[아직 존재하지 않는 v2 전용 기능]
공식39회requested descent setting의schema/freeze/single/serial/resume전달및before-arm독립readbackgate.
새G0+G1 primary18600 matched200/fullV0 선택분석/집계.
새로운CLI이름이나--protocol-version2.0옵션을이파일에서실행가능명령으로제안하지않는다.
''')
    save('README.txt','''
작업지시서 v2  교정·검증 전체39회 신규 수행

사용자 확정: 전체39개 새 Gazebo 비행. 이동속도5m/s와20°경로 유지. 하강 상한2.0m/s를 정식 실행에서도 요청·독립 확인. 새 영상의 새MC100 교정 결과 작성, 기존MC100은 비교 기준으로 보존.
이 패키지 작성 세션에서는 SITL/preflight/비행/새교정을 실행하지 않았다.

읽는 순서
01_작업지시서_v2.pdf 또는 같은 내용의txt
02_Codex_시작프롬프트.txt
03_experiment_spec_v2.json / 04_run_manifest.json
05_execution_readiness.json / 06_source_manifest.json
08_명령_참고.txt

중요: 문서가 준비된 것과 실제 프로그램이 v2를 실행할 준비가 된 것은 다르다. 현재정식2.0전달경로와전용18600분석범위는구현이필요하다. 문서버전2.0을runtimeprotocol인자로자동전달하지않는다.

문서만 검사: Python으로07_validate_package.py 실행. --check-live-sources를추가하면작성당시소스hash와현재파일도대조한다. 이검사기는시뮬레이터를실행하지않는다.
SHA256SUMS는패키지무결성기준이다. 실행근거는새세션의별도검증원장에남기고이패키지의과거상태를성공으로덮어쓰지않는다.
''')
    source_paths = [
        'campaigns/stereo_v1_1/campaign_run.py','campaigns/stereo_v1_1/workbook_campaign.py',
        'campaigns/stereo_v1_1/campaign_preflight.py','campaigns/stereo_v1_1/flight_controller.py',
        'campaigns/stereo_v1_1/descent_limit_override.py','campaigns/stereo_v1_1/descent_limit_readback.py',
        'campaigns/stereo_v1_1/preflight_capture.py','campaigns/stereo_v1_1/capture_streams.py',
        'campaigns/stereo_v1_1/state_recorder.py','campaigns/stereo_v1_1/postprocess_detections.py',
        'campaigns/stereo_v1_1/model_manifest.json',
        'campaigns/stereo_v1_1/qc_attempt.py','campaigns/stereo_v1_1/analyze_campaign.py',
        'campaigns/stereo_v1_1/calibration_solver.py','campaigns/stereo_v1_1/camera_frame_contract.py',
        'campaigns/stereo_v1_1/generate_sensor_observations.py','campaigns/stereo_v1_1/generate_drone_rtk_observations.py',
        'campaigns/stereo_v1_1/reuse_mc100_analysis.py','campaigns/stereo_v1_1/V0_REEVALUATION.md',
        'docs/changes/20261106-descent-limit-2m/verification.md',
        'config/campaign/development/descent_limit_comparison.xlsx',
        'stereo_ground_sim/worlds/stereo_ground_drone.sdf',
        'install/stereo_ground_sim/share/stereo_ground_sim/worlds/stereo_ground_drone.sdf',
        'outputs/descent_limit_comparison_20261106_001/comparison.json',
        'outputs/paper_reanalysis_20261106_002/mc100_reuse/report_completion.json',
        'backups/MC100_preservation_20261021_101053/verification.json',
        '작업지시서/stereo_calibration_39run_package_v1_2/03_experiment_spec.json',
        '작업지시서/stereo_calibration_39run_package_v1_2/04_run_manifest.json',
    ]
    entries=[]
    for rel in source_paths:
        p=SIM/rel
        if not p.is_file():raise FileNotFoundError(p)
        entries.append({'path_from_simulation_root':rel,'sha256':sha(p),'bytes':p.stat().st_size})
    dump('06_source_manifest.json',{'status':'READ_ONLY_SOURCE_SNAPSHOT','scope':'source contract inspection, not a live execution claim',
                                    'sources':entries,'reference_backup_archive_sha256':'0c28232ea26b9b9661a9551f587ae8beed8593c7b4a58d322d4e28717ad0677e',
                                    'baseline_xlsx_sha256':'e45ae88dfdb02bbb07ea134a02f07aed4f412529c193f356d16507b7a872b580'})
    shutil.copy2(SIM/'scripts/v2_package_validator_template.py',DEST/'07_validate_package.py')
    shutil.copy2(SIM/'scripts/v2_instruction_pdf_template.py',DEST/'build_pdf.py')
    print(DEST)


if __name__=='__main__':main()
