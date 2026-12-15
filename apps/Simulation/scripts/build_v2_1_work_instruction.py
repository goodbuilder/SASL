"""Build the separate v2.1 raw-collection package. Never import flight modules.
Derived from build_v2_work_instruction.py; keep the v2 generator/package unchanged.
Build this, build_pdf.py, then 07_validate_package.py --seal --record.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
import shutil
from pathlib import Path

SIM = Path(__file__).resolve().parents[1]
PARENT = SIM / '작업지시서/stereo_calibration_39run_package_v2'
DEST = SIM / '작업지시서/stereo_calibration_39run_package_v2_1'
WORKBOOK = 'config/campaign/raw39_v2_1/collection_manifest_v3.xlsx'
PILOTS = ['G0-P0-R01', 'G0-P4-R01', 'G0-V0-R01', 'G1-P4-R01']
CONTRACT = {'contract_id':'raw_stereo_collection','schema_version':'1.0',
            'pipeline_mode':'raw_only','px4_scope':'all_three','required_descent_limit_mps':2.0}

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,text): (DEST/name).write_text(text.strip()+'\n',encoding='utf-8')
def dump(name,value): save(name,json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replace',action='store_true',help='rebuild new v2.1 only')
    args=parser.parse_args()
    if DEST.exists() and not args.replace: raise FileExistsError(DEST)
    assert DEST != PARENT and DEST.name == 'stereo_calibration_39run_package_v2_1'
    assert (SIM/WORKBOOK).is_file()
    original=json.loads((PARENT/'03_experiment_spec_v2.json').read_text())
    manifest=json.loads((PARENT/'04_run_manifest.json').read_text(encoding='utf-8-sig'))
    assert manifest['total']==len(manifest['runs'])==39
    DEST.mkdir(exist_ok=True); (DEST/'resources').mkdir(exist_ok=True)
    shutil.copy2(PARENT/'04_run_manifest.json',DEST/'04_run_manifest.json')
    for name in ['NanumGothic-Regular.ttf','OFL.txt']:
        shutil.copy2(PARENT/'resources'/name,DEST/'resources'/name)
    spec=copy.deepcopy(original)
    spec.update({'schema_version':'gazebo_raw_collection_instruction_v2_1','document_version':'2.1',
                 'status':'STATIC_INSTRUCTION_RUNTIME_UNVERIFIED','authoring_session_execution':False,
                 'purpose':'Collect and preserve 39 NEW raw flights. Detection/calibration are separate later work.',
                 'collection_contract':CONTRACT,'workbook_path_from_simulation_root':WORKBOOK,
                 'workbook_sha256':sha(SIM/WORKBOOK)})
    spec['runtime_protocol'].update({'new_campaign_id_proposal':'paper1_raw39_v2_1',
                                     'new_experiment_revision':'1','workbook_schema':'sweep_manifest_v3'})
    spec['paths'].update({'proposed_new_campaign_from_simulation_root':'recordings/stereo_v1_1/paper1_raw39_v2_1',
                          'proposed_development_root_from_simulation_root':'recordings/stereo_v1_1/paper1_raw39_v2_1_dev',
                          'execution_ledger_proposal_from_simulation_root':'docs/changes/raw39-collection-v2_1/verification.md'})
    spec['flights']['pilot_order']=PILOTS
    spec['flights']['run_manifest_sha256']=sha(DEST/'04_run_manifest.json')
    spec['deferred_analysis_reference']=spec.pop('analysis')
    spec['deferred_analysis_reference'].update({'enabled_in_collection':False,'requires_separate_frozen_analysis_plan':True,
                                               'status':'NOT_EXECUTED_BY_THIS_PACKAGE'})
    spec['analysis']={'enabled':False,'automatic_yolo':False,'automatic_calibration':False,
                      'automatic_mc100':False,'collection_completion_requires_analysis':False}
    spec['capture']['detector_mode']='not executed in raw_only; settings retained only as later-analysis reference'
    spec['capture']['raw_px4_scope']='all_three'
    spec['coordinates']['quaternion_order']='ROS/Gazebo serialized XYZW; native PX4 VehicleAttitude.q WXYZ; keep native ordering'
    spec['parameter_snapshots']={
        'files':['px4_parameters_pre.json','px4_parameters_post.json'],'schema_version':'px4_parameter_snapshot_v1',
        'scope':'all_three','roles':['target','left','right'],'required_status':'COMPLETE',
        'pre_timing':'after target descent readback, before bag start',
        'post_timing':'after controller/recorders stop, before SITL shutdown',
        'listing':'native show -a complete unique names; same identified MAVLink target by-name reads',
        'retained_parameter_fields':['value','mav_param_type','type_name','raw_value_hex','raw_payload_hex'],
        'read_only':True,'diff_basis':'type plus raw four value bytes','descent_limit_gate_role':'target',
        'all_three_is_snapshot_scope_not_three_writes':True,
        'failure_policy':'retain PARTIAL/FAILED/CANCELLED evidence; never mark complete'}
    spec['collection_qc']={
        'ready_status':'RAW_DATA_READY','incomplete_status':'RAW_DATA_INCOMPLETE',
        'dataset_manifest_file':'dataset_manifest.json','flight_status_is_separate':True,
        'failed_flight_prefix_may_be_raw_ready':True,'science_not_started_is_incomplete':True,
        'required_streams':['left','right','state','px4_target','px4_camera_left','px4_camera_right'],
        'required':['finalized capture/state summaries','image/pair/raw_state indices','CameraInfo/workbook agreement',
                    'original bags SHA256/bytes/checksums','actual science interval or failed-prefix rate/gap/bracket/clock coverage',
                    'three PX4 topic evidence','COMPLETE same-identity pre/post full snapshots','target readback 2.0'],
        'not_required':['YOLO','analytical GT alignment table','tracking metrics','calibration','MC100']}
    spec['capture']['px4_time_contract']={
        'simulation_timestamp_ns':None,'latest_clock_timestamp_ns':'reception context only; not clock conversion',
        'preserve':['native timestamps','timestamp_sample when present','reset fields','monotonic reception','message definitions']}
    dump('03_experiment_spec_v2_1.json',spec)
    dump('05_execution_readiness.json',{
        'document_version':'2.1','status':'STATIC_PACKAGE_ONLY','implementation_verification':'SEE_CURRENT_CHANGE_LEDGER',
        'runtime_ready':False,'campaign_actual_status':'UNVERIFIED','collected_run_count':None,
        'authoring_session_flight_execution':False,'live_preflight':'NOT_RUN','live_three_px4_readback':'NOT_RUN',
        'formal_pilot':'NOT_RUN','formal_39_collection':'NOT_RUN_BY_AUTHORING_SESSION',
        'detection':'SEPARATE_STAGE_NOT_RUN','calibration_mc100':'SEPARATE_STAGE_NOT_RUN',
        'runtime_prerequisite':'PX4_DIR must be explicitly resolved and supplied; no PX4 checkout was found under Simulation',
        'note':'Current processes/historical capture state were not audited. Static/tests are not live evidence.'})
    pages=[
      ('신규 원시자료 수집 v2.1',[
        ('p','이 패키지는 교정·검증용 39개 새 비행의 원시자료를 수집하고 보존하기 위한 지시서다. 기존 v2 패키지와 과거 MC100 결과는 보존한다. YOLO 검출, 카메라 교정, MC100과 기존 결과 비교는 후속 분석 단계로 분리한다.'),
        ('table',[['고정 계약','값'],['campaign / revision','paper1_raw39_v2_1 / 1'],['workbook schema','sweep_manifest_v3'],
                  ['CollectionContract','raw_stereo_collection / 1.0 / raw_only / all_three'],
                  ['총 계획','G0 30회 + G1 9회 = 39회 (교정용 31, 검증용 8)'],
                  ['속력 구분','3D 경로 속력 5 m/s; target PX4 하강 상한 2.0 m/s'],
                  ['분석 자동 실행','없음. 수집 중 YOLO·교정·MC100을 실행하지 않음']]),
        ('h','현재 검증 범위'),
        ('p','작성 세션에서는 SITL, live preflight, arm, 비행을 실행하지 않는다. 실제 campaign 진행 상태와 수집 완료 수는 미검증이다. 정적 검사나 fixture 테스트의 PASS를 39회 수집 완료로 읽지 않는다. 실제 상태는 실행 세션에서 원기록·프로세스·QC를 대조하여 확정한다.'),
        ('p','실제 실행에는 PX4_DIR를 명시적으로 확정·공급해야 한다. 현재 Simulation 안에서 PX4 checkout을 확인하지 못했다. 이 문서와 단위 테스트가 해당 런타임 전제조건을 충족했다는 뜻은 아니다.'),
        ('h','수집과 분석의 연결'),
        ('p','수집 완료는 RAW_DATA_READY와 dataset manifest로 판정한다. 비행 성공·추종 정확도·검출 성공·교정 정확도는 각각 별도 결과다. 실패 비행의 science prefix도 수집 요건을 충족하면 raw-ready일 수 있으나 flight_status는 실패 그대로 유지한다.')]),
      ('동결할 조건과 좌표',[
        ('p','새 workbook은 기존 12개 시트 뒤에 CollectionContract 한 시트를 추가한다. campaign 식별·schema·지시서 연결, Guide 우선규칙과 ArtifactContract를 수집 범위에 맞게 갱신한다. 39개 run ID, sequence, requested seed, parameter catalog와 수치 경로·기체 조건은 보존한다. 기존 OfflinePlan은 후속 분석 참고이며 raw_only 수집에서 실행하지 않는다.'),
        ('p','환경은 현재 source/installed world SHA와 일치하는 개발 비교 workbook을 기준으로 한다. 기존 원본과 다른 값은 여섯 EnvironmentContract world SHA뿐임을 확인했다. 실행 전 world/model/publisher와 workbook hash를 다시 확인한다. 문서 2.1, workbook v3, runtime protocol stereo_calibration_campaign_v1_2를 구별한다.'),
        ('table',[['계약','순서·단위·의미'],['world position','ENU [East, North, Up], m; base_link 원점'],
                  ['controller','NED [North, East, Down]; body attitude FRD'],
                  ['camera','optical RDF [Right, Down, Forward]; raw camera-link FLU orientation은 별도 변환'],
                  ['orientation','ROS/Gazebo XYZW; native PX4 VehicleAttitude.q WXYZ. 위치와 orientation frame 별도 기록'],
                  ['heading','북에서 동으로 양의 방향. G0 0/0°, G1 +0.5/-0.5°'],
                  ['하강 상한','양의 하강 속력 크기 2.0 m/s. ENU Up/NED Down 좌표 변환이 아님']]),
        ('p','5 m/s, 20° 직선의 science 하강 요구량은 약 1.7101 m/s다. 2.0은 target 비행 PX4의 MPC_Z_VEL_MAX_DN 제한이다. all_three는 target·left·right PX4 전체 파라미터와 topic 증거의 수집 범위이며 세 PX4에 모두 같은 값을 쓰라는 뜻이 아니다.'),
        ('p','영상 20 Hz, GT 최소 50 Hz(선호 100 Hz), stereo tolerance 1 ms, GT bracket gap 40 ms를 유지한다. simulation timestamp와 epoch를 보존한다. PX4 native clock을 Gazebo clock과 같다고 가정하지 않는다.')]),
      ('39회 순서와 원자료 보존',[
        ('p','04_run_manifest.json은 기존 v2 39행을 바이트 단위로 보존한다. 아래 pilot을 먼저 한 개씩 확인하고 나머지 35개를 진행한다. pilot은 39개 안에 포함된다. 별도 개발·기술 재시도를 정식 슬롯 추가로 세지 않는다.'),
        ('table',[['pilot 순서','run ID'],*[[str(i+1),v] for i,v in enumerate(PILOTS)]]),
        ('table',[['경로','North 범위','East 형태 / amplitude'],['P0','400 → 300 m','직선 / 0 m'],['P1 / P2','400 → 300 m','단측 bow / 3 m, 6 m'],
                  ['P3 / P4','400 → 300 m','양측 single-S / 3 m, 6 m'],['V0','600 → 400 m','직선 / 0 m']]),
        ('p','기존 left/right/state와 px4_target/px4_camera_left/px4_camera_right의 lossless MESSAGE ZSTD bag을 보존한다. 양안 이미지·CameraInfo·world GT와 세 PX4의 VehicleLocalPosition, VehicleAttitude, TimesyncStatus를 수집한다. unmatched 프레임도 버리지 않는다.'),
        ('p','역할별 native PX4 메시지는 전체 필드, timestamp_sample/reset 값, 수신 monotonic과 최근 clock 수신 context를 유지한다. px4_message_definitions/에는 message 정의를 보존한다. raw_state_index.jsonl에는 state/PX4 메시지와 DB#messageid 원본 참조를 남긴다.'),
        ('p','PX4 simulation_timestamp_ns는 null이다. latest_clock_timestamp_ns는 수신 context이며 clock 변환값이 아니다. 수집 후에는 raw index·hash·coverage·QC만 생성한다. YOLO replay, 200쌍 교정 선택과 전체 V0 분석은 별도 단계다.')]),
      ('세 PX4 파라미터의 전후 증거',[
        ('p','각 비행은 식별된 target system/component의 MPC_Z_VEL_MAX_DN 요청 2.0을 확인한다. 필요하면 PARAM_SET 후 matching echo를 소비하고 별도 PARAM_REQUEST_READ로 실제 값을 확인한다. CONFIRMED 또는 ALREADY_SET 외에는 mode/arm으로 진행하지 않는다. 확인 실패를 과거값으로 대체하지 않는다.'),
        ('table',[['증거','시점·필수 조건'],['px4_parameters_pre.json','target readback 확인 뒤, bag 시작 전; target/left/right 모두 COMPLETE'],
                  ['px4_parameters_post.json','controller·bag/state 종료 뒤, SITL 종료 전; 세 역할 모두 COMPLETE'],
                  ['snapshot schema','px4_parameter_snapshot_v1; phase pre/post; scope all_three'],
                  ['값 보존','name, value, MAV type, type_name, raw value 4 bytes, raw payload'],
                  ['identity','역할별 instance, target_system, target_component; 전후 동일성 확인']]),
        ('p','snapshot은 read-only다. native show -a의 전체 unique parameter names를 확보하고 동일하게 식별된 MAVLink target에 이름별 조회한다. COMPLETE는 모든 이름을 실제 조회한 경우다. MAVLink param_count는 used 항목 수일 수 있어 native 전체 count와 단순 동등 비교하지 않는다.'),
        ('p','누락·timeout·cancel·불완전 목록은 PARTIAL/FAILED/CANCELLED로 보존하고 완료로 바꾸지 않는다. type과 raw four bytes로 전후 차이를 기록한다. snapshot JSON 및 원자료의 SHA·크기·시간 범위를 dataset_manifest.json에 연결한다.'),
        ('p','fixture가 검증하는 메시지 해석·timeout 경로와 실제 세 PX4의 전체 파라미터 수집은 별개다. live pre/post readback 및 39회 증거 연결은 이 작성 세션에서 미실행이다.')]),
      ('수집 QC·실패·재개',[
        ('p','planned_source.collection_contract.pipeline_mode가 raw_only일 때 collection QC를 사용한다. legacy 분석 QC를 완화하지 않는다. dataset_manifest.json은 새로 만들고 원본 bag/CSV/요약을 변경하지 않는다.'),
        ('table',[['수집 확인','필요한 증거'],['원기록','finalized capture/state, image/pair/raw_state index, 여섯 raw bag stream의 SHA·크기·checksums'],
                  ['실제 science','양안 rate/gap, GT bracket/rate, clock/epoch coverage; science 미시작은 INCOMPLETE'],
                  ['카메라·PX4','CameraInfo/workbook 일치, 세 PX4 topic 수신, pre/post COMPLETE·identity 일치'],
                  ['target 제한','MPC_Z_VEL_MAX_DN 독립 readback 2.0'],['수집 상태','RAW_DATA_READY / RAW_DATA_INCOMPLETE; flight_status 별도']]),
        ('p','YOLO 검출, 분석용 GT alignment 표, tracking metric, calibration과 MC100은 수집 QC의 필수 입력이 아니다. raw-ready는 2 m 위치 RMSE나 비행 성능 성공을 뜻하지 않는다. 추종 P95 1 m 경고와 위치 정확도 목표도 구별한다.'),
        ('p','기록 누락·손상·설정 오류·recorder 실패처럼 기술 원인을 확인한 경우에만 같은 ID/seed의 새 attempt로 재시도한다. 원 attempt는 보존한다. 정상 기록의 낮은 성능을 성공할 때까지 반복해 선별하지 않는다. 기술 실패 두 번이면 공통 원인을 수정한다.'),
        ('p','재개 시 실제 process handle·종료 상태·원파일·QC를 확인한다. lock/RUNNING 문자열만으로 살아 있다고 판단하지 않는다. 완료된 raw 슬롯은 중복 수집하지 않고 INCOMPLETE를 완료로 건너뛰지 않는다. controller/환경 변경은 별도 development 또는 새 revision/root로 분리한다.')]),
      ('실행 명령과 후속 분석 경계',[
        ('p','명령은 Simulation cwd 기준이다. PY는 의존성이 검증된 Python, WORKBOOK은 새 v3, NEW_ROOT는 새 campaign 루트다. PACKAGE는 이 패키지 경로이며 DOC_PY는 pypdf가 설치된 문서 검증용 Python이다. 이 작성 세션에서는 live 명령을 실행하지 않는다. 사용 전 현재 --help와 검증 원장을 확인한다.'),
        ('h','정적 문서·계획 검사'),
        ('code','"$DOC_PY" "$PACKAGE/07_validate_package.py"'),
        ('code','"$PY" campaigns/stereo_v1_1/workbook_campaign.py plan \\\n  --workbook "$WORKBOOK"'),
        ('h','다음 실행 세션의 실제 수집'),
        ('p','initialize는 파일을 생성한다. campaign_preflight --action all은 SITL과 짧은 capture를 시작하므로 순수 정적 검사가 아니다. preflight 뒤 pilot 네 개를 순서대로 확인하고 workbook run/resume로 남은 슬롯을 진행한다.'),
        ('code','"$PY" campaigns/stereo_v1_1/workbook_campaign.py initialize \\\n  --workbook "$WORKBOOK" --output-root "$NEW_ROOT"'),
        ('code','"$PY" campaigns/stereo_v1_1/campaign_preflight.py \\\n  --workbook "$WORKBOOK" --output-root "$NEW_ROOT" --action all'),
        ('p','단일 pilot·전체 run/resume·저장 QC 문법은 08_명령_참고.txt에 있다. 별도 raw-only CLI flag는 없다. frozen CollectionContract가 runner의 분기를 결정한다.'),
        ('h','후속 분석은 별도 동결'),
        ('p','39슬롯·전체 attempt의 원자료·실패·미실행 사유를 확정한 뒤 detector·센서 생성·200쌍 교정/전체V0·solver·MC 범위를 별도 고정한다. 기존 v2의 18,600 MC100/3,720 MC20 슬롯은 후속 계획 참고이며 수집 완료 기준이 아니다. 기존 MC100은 baseline으로 보존한다.'),
        ('p','정적·unit/fixture·live preflight·pilot·39수집·분석 상태를 docs/changes/raw39-collection-v2_1/verification.md에 나누어 기록한다. 실제 미확인은 null/UNVERIFIED/NOT_RUN으로 남긴다.')])]
    dump('09_document_source.json',{'title':'작업지시서 v2.1 신규 원시자료 수집','pages':pages})
    lines=['작업지시서 v2.1','39회 신규 원시자료 수집; 분석 단계 분리','']
    for i,(title,blocks) in enumerate(pages,1):
        lines += [f'{i}. {title}','']
        for kind,body in blocks:
            lines += [' | '.join(row) for row in body] if kind=='table' else [body]
            lines += ['']
    save('01_작업지시서_v2_1.txt','\n'.join(lines))
    save('02_Codex_시작프롬프트.txt','''
이 패키지 v2.1에 따라 새 39개 비행의 원시자료를 수집하자. YOLO·교정·MC100은 별도 후속 단계다.
1. 현재 프로젝트 지시와 verify-check를 적용하고 실제 상태를 조사한다. 작성 당시 campaign 진행 상태는 미검증이었다. PLANNED/테스트 PASS를 실제 수집 완료로 읽지 않는다.
2. 01 지시서, 03 계약, 04 39회 목록, 05 readiness, 06 source manifest를 읽고 07 정적 검사와 현재 workbook plan을 확인한다. 기존 v2·원본 workbook·과거 결과를 보존한다.
3. config/campaign/raw39_v2_1/collection_manifest_v3.xlsx의 schema sweep_manifest_v3, campaign paper1_raw39_v2_1 revision 1, CollectionContract raw_stereo_collection/1.0/raw_only/all_three/2.0을 확인한다.
4. 39개 ID/sequence/requested seed를 유지한다. G0-P0-R01, G0-P4-R01, G0-V0-R01, G1-P4-R01 pilot을 한 개씩 검증한 뒤 나머지 35개를 수집한다.
5. 3D 경로 속력 5 m/s와 20°를 유지한다. target PX4 MPC_Z_VEL_MAX_DN=2.0을 mode/arm 전 독립 readback으로 확인한다. all_three는 snapshot/topic 수집 범위이며 세 PX4에 동일 값을 쓰라는 뜻이 아니다. PX4_DIR를 실제 경로로 명시적으로 공급하고 current runtime prerequisites를 확인한다.
6. raw_only는 lossless 이미지·CameraInfo·world GT·target/left/right PX4 streams를 보존한다. pre/post full parameter COMPLETE, identity·type·raw bytes, SHA·크기·시간 coverage를 dataset_manifest.json에 연결한다.
7. ENU [E,N,U], controller NED, optical RDF, raw camera FLU, body FRD를 구별한다. ROS/Gazebo quaternion XYZW와 native PX4 VehicleAttitude.q WXYZ를 각각 보존한다. PX4 simulation_timestamp_ns는 null이며 latest_clock_timestamp_ns는 수신 context다. G1 heading을 후속 분석에 이중 주입하지 않는다.
8. RAW_DATA_READY와 flight_status를 따로 기록한다. 실패 비행 science prefix도 raw-ready일 수 있으나 비행 실패를 성공으로 바꾸지 않는다. science 미시작은 INCOMPLETE다. YOLO·tracking·calibration·MC100을 수집 gate로 요구하지 않는다.
9. 기술 실패만 수정 뒤 같은 ID/seed의 새 attempt로 재시도한다. 성능 선별 재시도를 하지 않는다. resume은 실제 증거를 다시 확인하고 완료 raw 슬롯을 중복 실행하지 않는다.
10. 수집 후 별도 분석계획·detector·sensor draws·solver·MC 범위를 동결한다. 원장 docs/changes/raw39-collection-v2_1/verification.md에 정적·unit/fixture·live·수집·분석을 구분해 기록하고 미실행을 성공으로 표시하지 않는다.
''')
    save('08_명령_참고.txt','''
v2.1 명령 참고. Simulation cwd. 작성 세션은 SITL/live preflight/비행 미실행.
WORKBOOK=config/campaign/raw39_v2_1/collection_manifest_v3.xlsx
NEW_ROOT=recordings/stereo_v1_1/paper1_raw39_v2_1
PY는 검증된 환경 Python. PX4_DIR는 실행 세션에서 실제 checkout으로 명시 공급한다.

[정적 계획]
"$PY" campaigns/stereo_v1_1/workbook_campaign.py plan --workbook "$WORKBOOK"
[파일 초기화: 다음 실행 세션]
"$PY" campaigns/stereo_v1_1/workbook_campaign.py initialize --workbook "$WORKBOOK" --output-root "$NEW_ROOT"
[live preflight: SITL+짧은 capture, 순수 정적 검사 아님]
"$PY" campaigns/stereo_v1_1/campaign_preflight.py --workbook "$WORKBOOK" --output-root "$NEW_ROOT" --action all
[pilot 단일 실행: 다음 세션, 네 개 순서 유지]
"$PY" campaigns/stereo_v1_1/campaign_run.py run --output-root "$NEW_ROOT" --run-id G0-P0-R01 --frozen-workbook
같은 문법으로 G0-P4-R01, G0-V0-R01, G1-P4-R01을 순차 검증한다.
[나머지 전체 / 재개]
"$PY" campaigns/stereo_v1_1/workbook_campaign.py run --workbook "$WORKBOOK" --output-root "$NEW_ROOT"
"$PY" campaigns/stereo_v1_1/workbook_campaign.py resume --output-root "$NEW_ROOT"
[저장 원자료 QC: 비행 아님]
"$PY" campaigns/stereo_v1_1/campaign_run.py qc --output-root "$NEW_ROOT"

별도 --raw-only 옵션은 없다. frozen planned_source.collection_contract가 raw_only 경로를 결정한다.
--descent-limit-mps development override를 새 formal 계약 대신 사용하지 않는다.
campaign_run all/resume의 legacy source-manifest 경로를 새 workbook 전체 실행과 혼동하지 않는다.
YOLO replay/analyze_campaign/MC100 명령은 이 수집 지시서의 범위가 아니다.
사용 전 현 --help와 구현 검증 원장을 확인한다. 이 파일만으로 live readiness를 보장하지 않는다.
''')
    save('README.txt','''
작업지시서 v2.1: 39회 신규 원시자료 수집
기존 v2는 보존된다. sweep_manifest_v3와 raw_only/all_three/2.0을 사용한다.
2.0 m/s는 target PX4 하강 상한이며 3D 경로 속력 5 m/s와 다르다.
pilot 네 개는 39개 안에 포함된다. YOLO·교정·MC100은 별도 후속 분석이다.
정적 검사·unit 테스트는 실제 수집 검증이 아니다. 실제 campaign 상태는 미검증이다.
읽기: 01 PDF/text, 02 시작프롬프트, 03 계약, 04 manifest, 05 readiness, 06 source hashes, 08 명령.
07_validate_package.py는 문서/파일 검사만 한다. --check-live-sources는 source hash를 대조한다.
build_pdf.py는 09_document_source.json과 동봉 글꼴로 PDF만 만든다.
workbook: config/campaign/raw39_v2_1/collection_manifest_v3.xlsx (Simulation 상대 경로).
원장: docs/changes/raw39-collection-v2_1/verification.md.

문서 도구 의존성 (비행 Python과 분리)
PDF 생성은 reportlab, 패키지 검증은 pypdf가 필요하다. DOC_PY는 두 패키지가 설치된 문서용 Python을 선택한다.
Codex bundled 문서 Python을 사용할 수도 있다. 그 로컬 절대경로는 이 패키지에 고정하지 않는다.
별도 환경이 필요하면 Simulation cwd에서 다음과 같이 재생성한다. 기존 비행 .venv에는 설치하지 않는다.
python3 -m venv .venv-docs
.venv-docs/bin/python -m pip install reportlab pypdf
DOC_PY=.venv-docs/bin/python
PACKAGE=작업지시서/stereo_calibration_39run_package_v2_1
"$DOC_PY" "$PACKAGE/07_validate_package.py" --check-live-sources
PDF 재생성이 필요한 경우 "$DOC_PY" "$PACKAGE/build_pdf.py" --replace를 사용한다.
시각 검토에는 Poppler pdftoppm이 필요하다. 재생성 PDF를 렌더링·확인한 뒤에만 --seal --record로 새 해시를 기록한다.
workbook 생성 스크립트는 scripts/build_raw39_collection_workbook.mjs이며 Codex bundled @oai/artifact-tool을 사용한다.
''')
    paths=[WORKBOOK,'scripts/build_v2_1_work_instruction.py','scripts/build_raw39_collection_workbook.mjs',
           'scripts/v2_1_instruction_pdf_template.py','scripts/v2_1_package_validator_template.py',
           'campaigns/stereo_v1_1/workbook_campaign.py','campaigns/stereo_v1_1/campaign_run.py',
           'campaigns/stereo_v1_1/campaign_preflight.py','campaigns/stereo_v1_1/campaign_status.py',
           'campaigns/stereo_v1_1/capture_streams.py','campaigns/stereo_v1_1/state_recorder.py',
           'campaigns/stereo_v1_1/qc_attempt.py','campaigns/stereo_v1_1/descent_limit_override.py',
           'campaigns/stereo_v1_1/descent_limit_readback.py',
           'stereo_ground_sim/worlds/stereo_ground_drone.sdf','install/stereo_ground_sim/share/stereo_ground_sim/worlds/stereo_ground_drone.sdf']
    for p in ['campaigns/stereo_v1_1/collection_qc.py','campaigns/stereo_v1_1/px4_parameter_snapshot.py',
              'campaigns/stereo_v1_1/collection_contract.py','campaigns/stereo_v1_1/raw_px4.py',
              'campaigns/stereo_v1_1/bag_index.py','campaigns/stereo_v1_1/flight_controller.py']:
        if (SIM/p).is_file(): paths.append(p)
    dump('06_source_manifest.json',{'status':'STATIC_SOURCE_SNAPSHOT_NOT_RUNTIME_EVIDENCE',
        'sources':[{'path_from_simulation_root':p,'sha256':sha(SIM/p),'bytes':(SIM/p).stat().st_size} for p in paths]})
    shutil.copy2(SIM/'scripts/v2_1_package_validator_template.py',DEST/'07_validate_package.py')
    shutil.copy2(SIM/'scripts/v2_1_instruction_pdf_template.py',DEST/'build_pdf.py')
    print(DEST)

if __name__=='__main__': main()
