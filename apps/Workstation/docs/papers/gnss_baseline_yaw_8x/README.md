# Workstation 8배줌 논문 — 현재 작업본

사용자 지시에 따라 **GPS Yaw 90°를 주 방법**, **8배줌을 필수 주 자료**로 사용한다. 1배줌은 필요할 때만 보조 분석으로 추가한다. 현재 한국어 원고의 수치에는 1배줌을 섞지 않았다.

- [한국어 원고](manuscript_ko.md) · [Word](manuscript_ko.docx) · [PDF](manuscript_ko.pdf)
- [주장·분기·위험 계획](blueprint_ko.md) · [분기 그림](portfolio.svg) · [새 원고 심사 기록](review_ko.md)
- [분석 동반 자료](analysis_summary_ko.md) · [기계 판독 결과](analysis_results.json) · [전체 후보 목록·해시](inventory.json)
- [읽기 전용 분석기](analyze_8x.py) · [표와 한국어 원고 생성기](write_manuscript_ko.py) · [Word 생성기](build_manuscript.py)

## 자료 범위와 원본 보호

8배줌 폴더의 재계산 워크북 22개를 조사했다. 16개 세션은 설정 줌·내부 파라미터 출처 줌이 모두 8로 기록되어 있고, 동일 검출쌍의 두 방법 출력과 평가 로그가 있어 본문에 포함했다. 파라미터 조건별로 A군 13개와 B군 3개를 나누었다. 주 분석의 기록 수는 1,381개, 워크북의 유한 거리 수치쌍은 1,380개, 두 방법 공통 전방 깊이쌍은 1,108개이다.

나머지 6개도 목록에서 지우지 않았다. 3개는 설정8/출처1 조건 불일치, 2개는 두 방법 비교 열 부재, 1개는 평가 로그 부재와 반복된 pair sequence 때문에 별도 취급한다. 발견한 파일 수와 기록 수를 독립적인 물리 설치 횟수로 해석하지 않는다.

보호 폴더의 파일은 읽기만 하며 수정·삭제·이동하지 않는다. 경로와 해시는 저장소 상대 또는 실행 시 제공한 archive root 상대 경로이다. 원본 수치를 수정해 방법의 결과를 유리하게 만들지 않는다.

## 재현

저장소 루트에서 다음 명령을 사용한다. 출력 위치는 반드시 보호 폴더 밖으로 지정한다.

```sh
python3 apps/Workstation/docs/papers/gnss_baseline_yaw_8x/analyze_8x.py --data-root ARCHIVE_ROOT > analysis_results.json
```

분석기 자체는 파일을 쓰지 않는다. 기본 inventory.json에 고정된 22개 워크북·19개 로그만 읽으며 해시가 달라지면 중단한다. 현 원고 생성기는 이 폴더의 analysis_results.json을 읽으므로, 위 결과를 원고 폴더의 해당 파일로 저장한 뒤 아래 순서로 재생성한다. 분석기는 인접한 과거 1배줌 분석 폴더의 표준 라이브러리 XLSX/JSONL helper를 재사용한다. helper까지 함께 저장소에 보존해야 한다.

```sh
python3 write_manuscript_ko.py
python3 build_manuscript.py manuscript_ko.md manuscript_ko.docx
```

Word 생성에는 python-docx 및 Noto Sans CJK KR 글꼴을 사용한다. PDF 렌더링은 LibreOffice, 페이지 검사는 Poppler를 사용한다. 분석에 앱 실행이나 원본 데이터 재계산은 필요하지 않다.

## 반복 시험에 관한 정정

이전 답변은 전체 기록을 조사하기 전에 시스템 신뢰성 후보에 반복 현장 시험을 요구했다. 이는 현재 자료에 대한 부족 판정을 뒷받침하지 못하므로 정정한다. 기존 자료의 독립 세션과 조건별 반복을 먼저 확인하고, 주장에 필요한 빈칸이 있을 때만 추가 수집한다. 현재의 8배줌 기하 출력 특성화에는 새 현장 반복이 필수 조건이 아니다.

정확도 검증에는 별도 독립 GT가 필요하다. 이는 프레임 수 부족과 다른 문제이며 사용자가 계획한 측량 실험으로 보완한다.

## 검토 상태

기존 1배줌 원고의 3명 Accept 판정은 과거 원고에만 적용된다. 이 8배줌 한국어 원고는 같은 reviewer.toml 기준으로 독립 리뷰어 3명에게 새로 배정했다. 새 8배줌 원고의 최종 내부 판정은 세 리뷰어 모두 잠정 Accept이다. 지적 사항과 대응은 review_ko.md에 기록했다. 외부 투고처의 채택이나 정확도 입증을 뜻하지 않는다.

Coordinate contract checked: WGS84/MSL → NED [N,E,D], body FRD/WXYZ → NED, optical RDF [R,D,F], baseline-center FRD [F,R,D]와 scalar Range. 입력 age·수신 간격·광선 gap은 정확도 정답이 아니다.

## 논문 그래프

- [그림 2: 세션별 전방 깊이 비율](figures/fig1_forward_depth.png)
- [그림 3: 동일 검출쌍의 거리 산점도](figures/fig2_paired_ranges.png)
- [그림 4: 입력 age와 광선 간격 진단](figures/fig3_input_and_gap.png)

각 그림은 PNG(300 dpi), PDF, SVG로 보존한다. 원고에는 PNG를 삽입한다. 산점도에 사용한 1,108쌍은 figures/paired_ranges.csv, 입력 결과·manifest 해시는 figures/provenance.json에 있다. 기존 정량 결과는 변경하지 않았다.

그림 재생성에는 Python 3.10+, matplotlib, NumPy, fontconfig 및 Noto Sans CJK 글꼴이 필요하다. 저장소 루트에서 다음 명령을 실행한 뒤 원고 폴더에서 write_manuscript_ko.py와 build_manuscript.py를 순서대로 실행한다.

```sh
python3 apps/Workstation/docs/papers/gnss_baseline_yaw_8x/build_figures.py --data-root ARCHIVE_ROOT
```

그림 생성기는 manifest에 고정된 분석 대상 워크북 16개를 읽기 전용으로 열고 해시를 전후 대조한다. 이미지와 파생 CSV만 이 원고 폴더에 저장한다.

## 방법 설명과 오프라인 진단 보강

- [그림 1: 기준선 기반 공통 yaw 구성과 계산 경로](figures/fig4_method_geometry.png)
- [그림 5: A11·B02 측정 시도 시계열](figures/fig5_attempt_timeseries.png)
- [그림 6: 공통/오른쪽 yaw offset 민감도](figures/fig6_yaw_sensitivity.png)
- [프로토콜·좌표 계약·재현 명령](method_analysis_ko.md)

원고의 그림 번호와 파일명 숫자는 이전 생성 이력 때문에 다를 수 있다. 현재 본문은 그림 1–6 순서로 구성했다. 시계열은 표적 궤적을 주장하지 않고, 민감도는 GT 오차가 아니다. 1,381개 무변경 replay는 기록된 선택 yaw를 고정한 주 방법의 후속 기하만 검증한다.

## 논문 중심의 정리

사용자와 합의하여 후보 선택의 성공 여부를 주요 기여에서 제외했다. 현재 제목·초록·연구 질문·결론은 기준선 기반 공통 yaw가 스테레오 기하에 주는 영향에 초점을 둔다. 방향 결정은 방법절의 짧은 설명과 동반 자료로 유지한다. 데이터 선정·수치·민감도 계산은 변경하지 않았다.
