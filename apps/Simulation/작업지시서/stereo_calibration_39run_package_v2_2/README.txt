작업지시서 v2.2: 39회 신규 원시자료 수집
기존 v2는 보존된다. sweep_manifest_v3와 raw_only/all_three/2.0을 사용한다.
2.0 m/s는 target PX4 하강 상한이며 3D 경로 속력 5 m/s와 다르다.
pilot 네 개는 39개 안에 포함된다. YOLO·교정·MC100은 별도 후속 분석이다.
정적 검사·unit 테스트는 실제 수집 검증이 아니다. 실제 campaign 상태는 미검증이다.
읽기: 01 PDF/text, 02 시작프롬프트, 03 계약, 04 manifest, 05 readiness, 06 source hashes, 08 명령.
07_validate_package.py는 문서/파일 검사만 한다. --check-live-sources는 source hash를 대조한다.
build_pdf.py는 09_document_source.json과 동봉 글꼴로 PDF만 만든다.
workbook: config/campaign/raw39_v2_2/collection_manifest_v3.xlsx (Simulation 상대 경로).
원장: docs/changes/raw39-collection-v2_2/verification.md.

문서 도구 의존성 (비행 Python과 분리)
PDF 생성은 reportlab, 패키지 검증은 pypdf가 필요하다. DOC_PY는 두 패키지가 설치된 문서용 Python을 선택한다.
Codex bundled 문서 Python을 사용할 수도 있다. 그 로컬 절대경로는 이 패키지에 고정하지 않는다.
별도 환경이 필요하면 Simulation cwd에서 다음과 같이 재생성한다. 기존 비행 .venv에는 설치하지 않는다.
python3 -m venv .venv-docs
.venv-docs/bin/python -m pip install reportlab pypdf
DOC_PY=.venv-docs/bin/python
PACKAGE=작업지시서/stereo_calibration_39run_package_v2_2
"$DOC_PY" "$PACKAGE/07_validate_package.py" --check-live-sources
PDF 재생성이 필요한 경우 "$DOC_PY" "$PACKAGE/build_pdf.py" --replace를 사용한다.
시각 검토에는 Poppler pdftoppm이 필요하다. 재생성 PDF를 렌더링·확인한 뒤에만 --seal --record로 새 해시를 기록한다.
workbook 생성 스크립트는 scripts/build_raw39_v2_2_collection_workbook.mjs이며 Codex bundled @oai/artifact-tool을 사용한다.

계약 1.1은 runtime_request.json/runtime_evidence.json/runtime_admission.json/runtime_assets를 요구한다. 기존 1.0/legacy 판정은 유지한다.
10은 후속 분석, 11은 논문 작성 요구사항이며 수집 통과 조건이 아니다. 심사 결과는 기존 자료의 명세·재집계 우선을 권고하며 신규39수집만으로 심사 지적을 닫지 않는다.

재생성 순서 (Simulation cwd; 기존 v2.1은 입력이며 변경하지 않음)
node scripts/build_raw39_v2_2_collection_workbook.mjs INPUT_V2_1.xlsx NEW_OUTPUT.xlsx QA_DIRECTORY
위 builder는 빈 새 출력 경로만 허용한다. 표준 출력 위치는 config/campaign/raw39_v2_2/collection_manifest_v3.xlsx다.
"$DOC_PY" scripts/build_v2_2_work_instruction.py --replace
"$DOC_PY" "$PACKAGE/build_pdf.py" --replace
PDF 렌더/시각검토 뒤에만 "$DOC_PY" "$PACKAGE/07_validate_package.py" --seal --record --check-live-sources
실제 실행 전에 08의 ROS overlay 재빌드/source/설치 launch 일치 확인을 수행한다.
