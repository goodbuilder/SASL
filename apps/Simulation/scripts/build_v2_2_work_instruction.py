"""Reproduce the separate v2.2 collection package; never import flight modules.

Run from Simulation after creating config/campaign/raw39_v2_2/collection_manifest_v3.xlsx.
--source-overlay is an authoring-only directory of staged source changes. It never
appears in the delivered source manifest. Rebuild without it after publication.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
import shutil
from pathlib import Path

WORKBOOK='config/campaign/raw39_v2_2/collection_manifest_v3.xlsx'
PACKAGE='작업지시서/stereo_calibration_39run_package_v2_2'
CONTRACT={'contract_id':'raw_stereo_collection','schema_version':'1.1','pipeline_mode':'raw_only','px4_scope':'all_three','required_descent_limit_mps':2.0}
PILOTS=['G0-P0-R01','G0-P4-R01','G0-V0-R01','G1-P4-R01']

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--simulation-root',type=Path,default=Path(__file__).resolve().parents[1])
    ap.add_argument('--source-overlay',type=Path)
    ap.add_argument('--output-dir',type=Path)
    ap.add_argument('--replace',action='store_true')
    args=ap.parse_args();sim=args.simulation_root.resolve()
    def source(name):
        staged=args.source_overlay/name if args.source_overlay else None
        return staged if staged is not None and staged.is_file() else sim/name
    parent=sim/'작업지시서/stereo_calibration_39run_package_v2_1'
    dest=args.output_dir or sim/PACKAGE
    if dest.exists() and not args.replace: raise FileExistsError(dest)
    if dest.resolve()==parent.resolve(): raise ValueError('v2.1 must remain immutable')
    dest.mkdir(parents=True,exist_ok=True);(dest/'resources').mkdir(exist_ok=True)
    def save(name,value): (dest/name).write_text(value.strip()+'\n',encoding='utf-8')
    def dump(name,value): save(name,json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False))
    for name in ['04_run_manifest.json','resources/NanumGothic-Regular.ttf','resources/OFL.txt']:
        shutil.copy2(parent/name,dest/name)
    spec=json.loads((parent/'03_experiment_spec_v2_1.json').read_text())
    spec.update(schema_version='gazebo_raw_collection_instruction_v2_2',document_version='2.2',
                collection_contract=CONTRACT,workbook_path_from_simulation_root=WORKBOOK,
                workbook_sha256=sha(source(WORKBOOK)))
    spec['runtime_protocol'].update(new_campaign_id_proposal='paper1_raw39_v2_2',new_experiment_revision='1')
    for key,value in spec['paths'].items():
        if isinstance(value,str): spec['paths'][key]=value.replace('raw39_v2_1','raw39_v2_2').replace('raw39-collection-v2_1','raw39-collection-v2_2')
    spec['runtime_evidence']={
        'contract_version':'1.1','legacy_1p0_unchanged':True,
        'required_files':['runtime_request.json','runtime_evidence.json','runtime_admission.json'],
        'required_asset_inventory':'runtime_assets/**/*',
        'schemas':{'request':'stereo_raw_runtime_request_v1','evidence':'stereo_raw_runtime_evidence_v1','admission':'stereo_raw_runtime_admission_v1'},
        'identities':['campaign_id','revision','run_id','attempt_id','execution_id','workbook_sha256','collection_contract_sha256'],
        'owners':{'runtime_request.json':'runner before launch','runtime_evidence.json':'launch before Gazebo','runtime_admission.json':'runner before controller'},
        'new_launch_argument':'raw_evidence_dir',
        'asset_policy':'Pass the preserved final SDF to Gazebo; resolve required local model/mesh/texture URIs from the preserved model root; hash original URI/resolved source/preserved file; no external download.',
        'seed_levels':['requested','CLI forwarded','stochastic source verified','independence verified'],
        'before_gazebo':['writable evidence directory','request identity','preserved required assets and hashes','resolved settings match workbook'],
        'before_controller':['request/evidence identity and hashes','camera diagnostic validity/provenance','existing readback/pre snapshot/capture readiness'],
        'after_capture':['post snapshots COMPLETE','finalized original bags','dynamic GT/image/clock coverage','SHA256 inventory and same-execution checks'],
        'missing_evidence':'RAW_DATA_INCOMPLETE; never downgrade the frozen 1.1 contract to 1.0 or legacy',
        'camera_pose':'Validate schema/side/entity/source timestamp/epoch/frame/order/finite position/unit quaternion/SDF hash. Preserve nonzero pose error; no accuracy gate or image-rate requirement for static pose.',
    }
    spec['collection_qc']['required'] += ['same-execution runtime request/evidence/admission','preserved runtime asset inventory and hashes','valid camera pose diagnostic provenance']
    spec['inherited_analysis_reference_paths']=['camera.required_trace','comparison','capture.detector','deferred_analysis_reference']
    spec['camera']['required_trace_scope']='deferred_analysis; collection retains actual pose and frozen nominal settings, not estimated calibration/error results'
    spec['manual_recovery']={
        'automatic_recovery':False,'status_promotion':False,
        'prerequisite':'original bags AND contemporaneous settings/evidence/pre/post snapshots intact',
        'steps':['confirm processes stopped','preserve original attempt','compare original/copy SHA256','rebuild only derived indexes/QC in copy','link command/tool version/original attempt/output paths in ledger'],
        'forbidden':'Never fill absent contemporaneous evidence using current settings; never count the recovery copy as a new flight.',
        'result':'supplementary verification only; original status/counts unchanged; no automatic resume',
    }
    spec['handoff_counts']=['raw-ready slots','science-completed flights','failed science prefixes','not-run slots']
    spec['review_response_boundary']={'source':'2026-11-06 three-reviewer consolidated report','collection_does_not_close':['M1','M2','M3','M4','M5','M6'],'analysis_requirements_file':'10_후속_분석_요구사항.txt','manuscript_requirements_file':'11_논문_작성_요구사항.txt'}
    dump('03_experiment_spec_v2_2.json',spec)
    ready=json.loads((parent/'05_execution_readiness.json').read_text());ready['document_version']='2.2'
    ready['implementation_verification']='SEE_V2_2_CHANGE_LEDGER; static authoring is not runtime qualification'
    ready['installed_ros_overlay']='NOT_REBUILT_OR_QUALIFIED_BY_AUTHORING_SESSION'
    ready['note']='Current campaign state has not been audited. All live phases remain NOT_RUN. No flight, detector, calibration or MC100 is authorized by package authoring.'
    dump('05_execution_readiness.json',ready)
    def replace(value):
        if isinstance(value,str): return value.replace('v2_1','v2_2').replace('v2.1','v2.2').replace('raw_only / all_three','raw_only / all_three')
        if isinstance(value,list): return [replace(v) for v in value]
        if isinstance(value,dict): return {k:replace(v) for k,v in value.items()}
        return value
    doc=replace(json.loads((parent/'09_document_source.json').read_text()))
    pages=doc['pages']
    pages[0][1][1][1][3][1]='raw_stereo_collection / 1.1 / raw_only / all_three'
    pages[0][1][0][1]='이 패키지는 새 39개 비행의 원시자료와 당시 실행 증거를 보존한다. 기존 v2.1 패키지·workbook·과거 결과는 보존한다. 새 수집만으로 심사 M1–M6의 분석·원고 지적을 해결했다고 판정하지 않는다. 후속 요구사항은 별도 10·11 문서에 둔다.'
    pages[1][1][0][1]='기존 v2.1 workbook의 13개 시트를 유지한다. campaign 식별·지시서 연결·Guide·ArtifactContract·CollectionContract만 개정한다. 39개 run ID·sequence·requested seed와 경로·기하·기체 조건·기존 수식은 보존한다. 새 계약 1.1과 기존 1.0/legacy 판정은 구분한다.'
    pages[1][1][1][1]='source/installed world SHA의 동결 계약을 유지한다. 실행 전 world/model/publisher와 workbook hash를 다시 확인한다. 실제 생성 SDF와 선택된 모델·자산은 attempt 내부에 보존하고 그 보존본을 사용한다. 문서 2.2, workbook v3, CollectionContract 1.1, runtime protocol 1.2를 구별한다.'
    pages[1][1].append(['p','새 launch 소스 반영 뒤 실제 실행 세션에서 기존 colcon 절차로 stereo_ground_sim ROS overlay를 재빌드하고 install/setup.bash를 적용한다. source/installed launch 파일과 world의 일치를 확인한 뒤 live preflight로 진행한다. 이번 작성 세션에서는 설치본 재빌드·실제 실행을 검증하지 않았다.'])
    runtime_page=['실행 증거와 동일 실행 귀속',[
        ['p','파일이 온전하다는 것과 이번 실행의 파일이라는 것은 별개다. campaign/revision·run/attempt·실행 UUID·동결 workbook·CollectionContract를 request/evidence/admission과 dataset manifest에 연결하고 QC가 대조한다.'],
        ['table',[['산출물 / owner','필수 연결과 의미'],['runtime_request.json / runner','launch 전 요청·식별자·설정/수집코드 해시·요청 seed 확정'],['runtime_evidence.json / launch','Gazebo 전 request 해시·실제 해석 설정·전달 seed·자산 목록 확정'],['runtime_assets/ / launch','최종 world SDF·사용 모델 SDF·필수 로컬 mesh/texture·생성 입력/코드 보존'],['runtime_admission.json / runner','controller 전 request/evidence 해시·사전 검사·카메라 진단 식별/시간 확인'],['dataset_manifest.json / QC','종료 후 실행 증거·원자료 해시·coverage·종료 검사 연결']]],
        ['p','raw_evidence_dir은 선택 launch 인자지만 계약 1.1 runner에는 필수다. 동결 계약이 1.1이면 증거 누락을 1.0/legacy로 우회하지 않는다. 새 증거는 완료 후 원자적으로 확정하고 덮어쓰지 않는다. 경로는 attempt 상대 경로다.'],
        ['p','최종 SDF 보존본을 Gazebo 인자로 전달한다. 자산 목록에 원래 URI→실제 선택 파일→해시→보존 위치를 기록하고 필수 model:// 참조를 보존 모델 루트에서 해결한다. 필수 로컬 자산 미해결은 실행 차단이다. 시스템 plugin/라이브러리는 판본과 출처를 기록하며 전체 환경 복제는 범위 밖이다.'],
        ['p','seed 요청·CLI 전달·난수원 적용 검증·반복 독립성 검증을 구분한다. 전달만으로 독립 비행 반복이라 주장하지 않는다. 기존 raw 중복 확인과 실제 적용 한계를 기록한다.'],
        ['p','시스템 제공 legacy file://media/materials/scripts/gazebo.material의 실제 선택은 미검증으로 기록한다. 설치 후보 파일의 해시는 참고이며 선택된 파일의 증거로 대체하지 않는다. 필수 프로젝트 모델·mesh·DAE texture의 보존/해시 요건과 구별한다.'],
    ]]
    gates_page=['수집 전 차단과 종료 판정',[
        ['table',[['시점','통과 조건 / 실패 동작'],['Gazebo 시작 전','증거 경로 쓰기·request 귀속·필수 자산/해시·설정 일치. 실패하면 Gazebo를 시작하지 않고 실패 attempt 보존.'],['controller 시작 전','실행 증거 확정·기존 readback/pre snapshot/capture 준비·좌우 진단 확인. 실패하면 controller를 시작하지 않아 mode/arm 진입 차단; 시작된 stack은 종료 절차로 정리.'],['종료 후','post snapshot COMPLETE·bag finalized·coverage·무결성·동일 실행 QC. 실패는 RAW_DATA_INCOMPLETE; 실제 flight_status와 결손 보존.']]],
        ['p','카메라 진단은 schema·side/entity·source timestamp/epoch·frame/order·유한 위치·단위 quaternion·보존 SDF 해시를 확인한다. 정적 pose에는 동일 실행에 귀속되는 유효 진단을 요구하되 영상 주파수나 동적 GT bracket을 요구하지 않는다. 실제 pose 오차는 보존하며 정확도 성능 gate로 바꾸지 않는다.'],
        ['p','기존 영상20Hz·동적GT최소50Hz·bracket40ms·stereo1ms, unmatched 프레임, PX4 전체 필드·native timestamp/sample/reset·수신 시각·message 정의·DB 원본 참조를 그대로 유지한다. 새 정적 camera QC는 이 계약을 대체하지 않는다.'],
        ['p','실패 정리 중 post snapshot이나 bag finalized가 불완전하면 해당 사실을 보존한다. 사전 검사 실패를 사후 QC로 미루거나 당시 미확인 값을 과거값·현재값으로 채우지 않는다.'],
    ]]
    recovery_page=['실패 분류와 수동 재처리',[
        ['p','원기록 결손, 설정·계약 오류, 색인·QC 처리 실패를 구분한다. bag만 온전하고 당시 실행 설정·snapshot이 없는 경우는 단순 색인 실패가 아니다.'],
        ['table',[['순서','작업과 인수 기준'],['1','관련 프로세스 종료 확인; 원 attempt 보존.'],['2','bag와 당시 설정·실행 증거·pre/post snapshot 등 재생성 불가능한 필수 증거의 존재/무결성 확인.'],['3','원본과 해시가 같은 검증용 복사본 생성. 복사본에서 파생 색인·QC만 재생성.'],['4','명령·도구 판본·원본 해시·원 attempt·결과 경로를 검증 원장에 연결.'],['5','당시 없던 증거를 현재 설정으로 채우지 않음. 복구본을 새 비행으로 집계하지 않음.']]],
        ['p','복구 자동화와 캠페인 상태 승격 기능은 추가하지 않는다. 복구 결과는 원 attempt의 보조 검증 증거이며 기존 상태·집계를 유지하고 자동 resume하지 않는다. 기술 실패 재시도는 기존 동일 ID/seed·새 attempt·원 attempt 보존 정책을 따른다.'],
        ['p','인수 목록은 run/attempt별 원자료·해시·science 구간·실행 조건·QC·flight status·결손 사유를 포함한다. 원자료 준비 슬롯 수, science 완료 비행 수, 실패 prefix 수, 미실행 수를 구분한다. raw-ready prefix를 39회 정상 비행 완료로 표현하지 않는다.'],
    ]]
    pages.insert(4,runtime_page);pages.insert(5,gates_page);pages.insert(7,recovery_page)
    dump('09_document_source.json',doc)
    lines=['작업지시서 v2.2','39회 신규 원시자료 수집; 실행 증거·분석 단계 분리','']
    for i,(title,blocks) in enumerate(pages,1):
        lines.extend([f'{i}. {title}',''])
        for kind,body in blocks:
            lines.extend([' | '.join(row) for row in body] if kind=='table' else [body]);lines.append('')
    save('01_작업지시서_v2_2.txt','\n'.join(lines))
    prompt=replace((parent/'02_Codex_시작프롬프트.txt').read_text()).replace('raw_stereo_collection/1.0/','raw_stereo_collection/1.1/')
    prompt += '\n11. 계약 1.1의 runtime_request/evidence/admission과 runtime_assets를 동일 실행 식별자·해시로 연결한다. Gazebo 전/ controller 전/ 종료 후 차단 시점을 지키고, 증거 누락을 1.0/legacy로 우회하지 않는다.\n12. 실제 보존 SDF·모델 루트를 사용하고 URI 선택 경로를 검증한다. 수동 재처리는 01의 체크리스트를 따른다. 복구본은 보조 증거이며 자동 상태 승격·집계·resume을 하지 않는다.\n'
    prompt += '13. 실행 세션에서 ROS overlay를 재빌드·source하고 source/installed launch·world 일치를 확인한다. 소스 수정/정적 PASS를 설치본 반영 또는 runtime qualification으로 읽지 않는다.\n'
    save('02_Codex_시작프롬프트.txt',prompt)
    save('08_명령_참고.txt',replace((parent/'08_명령_참고.txt').read_text())+'\n계약 1.1의 실행 증거·사전 차단은 runner가 처리한다. raw_evidence_dir을 수동 우회하거나 계약 JSON을 1.0으로 수정하지 않는다. 수동 복구는 01 체크리스트이며 자동 복구·상태 승격 명령은 없다.\n\n[다음 실행 세션: 설치 ROS overlay 반영, 비행 아님]\n프로젝트 기존 colcon 환경/절차로 stereo_ground_sim을 재빌드하고 overlay를 적용한다.\ncolcon build --packages-select stereo_ground_sim --symlink-install\nsource install/setup.bash\nsha256sum stereo_ground_sim/launch/stereo_ground_sim.launch.py install/stereo_ground_sim/share/stereo_ground_sim/launch/stereo_ground_sim.launch.py\nsource/installed launch 및 workbook에 동결한 world의 일치를 확인한 뒤에만 live preflight로 진행한다. 이 authoring 세션에서는 재빌드/설치본 qualification을 수행하지 않았다.\n')
    readme=replace((parent/'README.txt').read_text()).replace('build_raw39_collection_workbook.mjs','build_raw39_v2_2_collection_workbook.mjs')
    readme += '\n계약 1.1은 runtime_request.json/runtime_evidence.json/runtime_admission.json/runtime_assets를 요구한다. 기존 1.0/legacy 판정은 유지한다.\n10은 후속 분석, 11은 논문 작성 요구사항이며 수집 통과 조건이 아니다. 심사 결과는 기존 자료의 명세·재집계 우선을 권고하며 신규39수집만으로 심사 지적을 닫지 않는다.\n'
    readme += '\n재생성 순서 (Simulation cwd; 기존 v2.1은 입력이며 변경하지 않음)\nnode scripts/build_raw39_v2_2_collection_workbook.mjs INPUT_V2_1.xlsx NEW_OUTPUT.xlsx QA_DIRECTORY\n위 builder는 빈 새 출력 경로만 허용한다. 표준 출력 위치는 config/campaign/raw39_v2_2/collection_manifest_v3.xlsx다.\n"$DOC_PY" scripts/build_v2_2_work_instruction.py --replace\n"$DOC_PY" "$PACKAGE/build_pdf.py" --replace\nPDF 렌더/시각검토 뒤에만 "$DOC_PY" "$PACKAGE/07_validate_package.py" --seal --record --check-live-sources\n실제 실행 전에 08의 ROS overlay 재빌드/source/설치 launch 일치 확인을 수행한다.\n'
    save('README.txt',readme)
    save('10_후속_분석_요구사항.txt','''
후속 분석 요구사항 — 수집 완료 gate가 아님
근거: 2026-11-06 3인 통합 심사 M1–M6 및 m1–m5. 기존 결과 보존·명세/재집계를 우선한다.
M1: 실제 목적함수·whitening·Huber 적용 단위/계수·A/B/C residual·inner/outer 절차·damping·step 수락·종료·rank cutoff·bounds를 코드와 맞춰 고정한다. 대표 입력→출력 재현 예를 인수한다.
M2: 센서 원표본 생성식·평균/분포·축간/센서간/시간 독립성·공유 draw·RTK 보간식·실제 covariance·시간상관 근사를 실행 입력/seed/오차 실현값에 연결한다. 실제 불일치가 확인될 때만 동일 입력 대조 재계산한다.
M4: 동일 주 분석 모집단에서 개별/공통/차동 yaw와 가능한 roll/pitch 오차를 집계한다. 최소 A/B P0, C P0/P2/P4; 200쌍·5비행×20MC, 각도 wrapping·실패 분모·유효 수를 명시한다.
M5: 재배열 모집단·200점 선택 전후 순서·좌우4성분 묶음·MC 결합·permutation 식별자/벡터·seed·반복 수를 고정한다. 단일 실현 진단으로 제한하면 복수 permutation은 필수가 아니다. 일반적인 순위반전을 주장할 때만 차이 분포를 평가한다.
M6: 명목 초기 yaw 범위로 결론을 제한하거나, 현장 포획 범위 주장을 유지할 경우 동일 영상·센서 실현의 A/B P0·대표 횡경로에서 비영 공통/차동 초기 yaw를 평가한다. 수렴률·각오차·유효율·RMSE·목표 달성률을 함께 제시한다.
m2/m4: S2 네 MC ID·선정 규칙과 기준 C/P0의 finite 수·median/q95 등 동일 모집단 실패 분포를 연결한다.
m3: detector 학습 출처·규모·분할·weights 접근성과 저장 image-point부터의 재현/영상부터 재생성 범위를 고정한다. raw 수집 중 YOLO를 요구하지 않는다.
기존/신규 입력·결과를 혼합하지 않는다. 신규 결과를 주 결과로 교체할지는 분석계획 동결 시 결정하고 영향 표/그림/원고 범위를 기록한다. 실행코드·설정·입력·산출물 해시와 분석 ID를 연결한다.
''')
    save('11_논문_작성_요구사항.txt','''
논문 작성 요구사항 — 수집 완료 gate가 아님
M1/M2: 실제 확인된 계산·센서 모형과 보간 covariance 명세를 방법절/보충자료에 반영한다. 계획값과 실행값을 구분한다.
M3: 초록·표14·결론의 2m 결과에 고정 YOLO·기하·센서 조건과 구간3D RMSE 기준을 명시한다. 독립1px 조건의 약2.075m 미달과 작은 경로차를 구분하며 순간오차 보장으로 확대하지 않는다.
M4: 실제 추정 자세오차 표와 방법절 예고를 일치시킨다. local SD를 실제 비선형 오차분포로 대체하지 않는다.
M5: 재배열 단위/식별자를 명시하고 단일 실현 진단과 permutation에 독립적인 주장을 구별한다.
M6: 명목 초기 yaw 평가 범위를 직접 명시하고 추가 평가가 있을 때만 그 검증 범위로 주장을 넓힌다.
m1: N은 North position/error로 표시하고 optical depth D와 구별한다.
m2/m4: MC ID·선정 규칙·동일 모집단 finite/실패 분포를 본문·표·그림·보충자료와 일치시킨다.
m3/m5: 학습자료/weights 접근성·공개 범위, 실행 Ultralytics 버전과 모델 계열 최초 인용의 역할을 구분한다.
변경 표/그림/수식/초록/결론/보충자료/심사 답변의 수치·표본·조건을 대조한다. 기존/신규 결과를 혼합하거나 신규39수집을 모든 심사 지적의 해결 증거로 표시하지 않는다. 최종 PDF 전체 페이지를 시각 검증한다.
''')
    paths=[WORKBOOK,'scripts/build_v2_2_work_instruction.py','scripts/build_raw39_v2_2_collection_workbook.mjs','scripts/v2_2_instruction_pdf_template.py','scripts/v2_2_package_validator_template.py',
           'campaigns/stereo_v1_1/runtime_evidence.py','stereo_ground_sim/launch/stereo_ground_sim.launch.py','run_operator_view.sh']
    old_sources=json.loads((parent/'06_source_manifest.json').read_text())['sources']
    paths += [item['path_from_simulation_root'] for item in old_sources if not item['path_from_simulation_root'].startswith(('config/','scripts/build_','scripts/v2_1_'))]
    paths=list(dict.fromkeys(paths))
    missing=[name for name in paths if not source(name).is_file()]
    dump('06_source_manifest.json',{'status':'STATIC_SOURCE_SNAPSHOT_NOT_RUNTIME_EVIDENCE','missing_sources':missing,
        'sources':[{'path_from_simulation_root':name,'sha256':sha(source(name)),'bytes':source(name).stat().st_size} for name in paths if source(name).is_file()]})
    if missing: raise FileNotFoundError(f'Cannot seal incomplete package source inventory: {missing}')
    shutil.copy2(source('scripts/v2_2_package_validator_template.py'),dest/'07_validate_package.py')
    shutil.copy2(source('scripts/v2_2_instruction_pdf_template.py'),dest/'build_pdf.py')
    print(dest)

if __name__=='__main__':main()
