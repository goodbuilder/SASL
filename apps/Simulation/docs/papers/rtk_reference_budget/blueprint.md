# RTK 기준 위치 예산 논문의 실험·구현 Risk-plan

2026-10-28. 현재 상태는 **원고 작성 및 방법 명세**이며 새로운 보정·평가·현장 실험은 수행하지 않았다. 책임자: 연구자. 구현 담당: 후속 작업자. [ADR-0006](../../../../../docs/adr/ADR-0006-rtk-reference-budget-manuscript.md).

## 목적과 선택

질문은 “얼마나 많은 RTK 기준 위치를 방문해야, 선언된 조건에서 보정 결과를 사용할 수 있는가?”이다. 이미지 수 n, spatial anchor 수 q, 방문 수, 수집 시간과 이동 길이를 분리한다. 이번 원고는 방법과 조건부 기하 해석을 제시한다. 실험 결과의 빈칸을 기존의 다른 결과로 대체하지 않는다.

| 후보 | 이익 | 비용·위험 | 현재 선택 |
| --- | --- | --- | --- |
| 기존 경로 순위 사례 연구 유지 | 이미 재집계된 결과로 한정된 주장 가능 | 방법론적 신규성 제한 | 별도 기존 원고로 보존 |
| 고정 중심 A + 기준 위치 선택·보류 wrapper | 기존 solver를 유지하며 작업량과 기하를 함께 검토 | gate 효과 미검증, 정보 기반 선택 선행연구와 중복 | 새 원고의 제안 방법 |
| full R,t·lever arm·bias 공동 추정 | 고정 중심 모델 오류까지 다룸 | 더 큰 변수 집합·식별성·코드 변경 | 실패 시 별도 연구 분기, 현재 미선택 |

## 결정 그래프

```mermaid
flowchart TD
 A[현재: 방법·검증 프로토콜 초안] --> B{G-001 입력 및 비교 계약}
 B -->|PASS| C[기존 자세 결과의 고정 평가 2×2]
 B -->|HOLD| D[epoch·좌표·K/D·lever arm 정리]
 D --> B
 C --> E{D-002 기존 자료에 q·방문 ID 존재?}
 E -->|YES| F[기존 기록의 subset replay]
 E -->|NO| G[새 anchor 방문 기록 계획]
 F --> H[G-002 wrapper 및 정보·상관 검사]
 G --> H
 H -->|PASS| I[G-003 개발 threshold와 mask 동결]
 H -->|PIVOT| J[기하-only 선택 또는 기존 A]
 I --> K[G-004 unseen Simulation 비교]
 K -->|PASS| L[선택한 위치만 방문하는 현장 검증]
 K -->|효과 없음| J
 K -->|중심·기준점 bias 지배| M[full R,t 또는 참조점 모델 별도 연구]
 L -->|GT·시간계약 충족| N[성능 결과를 원고에 추가]
 L -->|미충족| O[HOLD 정확도 주장; 정지 표적/출력 특성화]
```

[렌더링된 결정 그래프](decision_graph.svg). PASS는 통과 증거가 생긴 뒤만 표기한다. HOLD는 자료 계약 보완, PIVOT은 기존 방법이나 별도 모델로 전환, STOP은 GT leakage·동결 원본 손상 시 작업 격리이다. 현재는 모든 새 실험 gate가 미실행이다.

## 결정 노드

### D-001 추정기 범위

- 질문: 기존 고정 중심 자세 보정을 사용할 것인가, full R,t까지 바꿀 것인가?
- 대안: A wrapper / B joint comparator / full R,t 확장. 기본은 A wrapper이며 B는 선택 효과와 분리한 comparator.
- 근거: `calibration_solver.py`의 A/RPY_IMU 및 `_prior_observability`; Workstation multi-view는 full R,t로 다른 계약.
- 가정: 센서 중심과 reference point 모델의 오류가 자세 보정으로 평가할 수 있는 범위에 있다. 미확인.
- 이익: solver 변경을 최소화하고 선택·보류의 효과를 분리. 비용: 별도 diagnostics/replay runner.
- 실패: 중심/lever arm 오류를 자세가 흡수. 조기 지표: 개발 자료에서 center perturbation에 따른 parameter drift와 독립 위치 오차.
- 전환 기준: 개발 전 범위에서 중심 오차를 무시한 정책의 실패가 반복되면 G-002 HOLD 후 full R,t 별도 설계로 PIVOT. 주장을 억지로 유지하지 않음.
- 가역성: 기존 frozen 원본 유지, 새 analysis namespace만 제거 가능.
- 책임/검토일: 연구자·후속 구현자 / 2026-10-28. ADR-0006.

### D-002 기존 자료 재사용과 새 기록

- 질문: 기존 all/200 기록에서 실제 spatial anchor 수 q를 복원할 수 있는가?
- 대안: epoch·RTK·방문 구간이 있으면 사전 고정한 clustering으로 replay / 없으면 새 방문 계획. 기본은 먼저 조사.
- 근거: 기존 200쌍은 time-stratified frame subset이며 200개 독립 기준 위치를 뜻하지 않는다.
- 가정: 원 RTK 시각과 시각 표적 대응을 읽을 수 있다. 이번에는 원 기록을 추가 재처리하지 않음.
- 이익: 기존 자료 활용, 비용: provenance·visit identity 조사. 실패: frame 개수를 위치 개수로 바꾸어 부름.
- 조기 지표: 첫 pilot의 spatial ID/visit ID/frame ID/time-domain completeness.
- 전환 기준: q 정의를 결정하는 필드가 하나라도 없으면 기존 q 비교 HOLD, 새 데이터 계획으로 이동. 원 scope 사례는 유지 가능.
- 가역성/책임/날짜: 읽기 전용 조사와 파생 출력 분리 / 연구자 / 2026-10-28. ADR-0006.

### D-003 보류 정책의 추가 가치

- 질문: prior 및 공유 오차 진단이 geometry-only보다 유용한가?
- 대안: full GRA-RTK / geometry-only / current convergence-only. 기본 full 정책을 검증 대상으로 유지하되 우월성 미확정.
- 근거: 원고 §5의 rank lifting 설명은 성능 증명이 아니다. 정확한 prior가 유익한 경우도 있다.
- 이익: 잘못된 보정 사용 감소 가능. 비용: 추가 미분·covariance·threshold 개발. 실패: 단순 거부율 증가로 성능 착시.
- 지표: 같은 coverage에서 위험 초과율, fallback 포함 전체 M의 손실, 정책 계산시간.
- 전환 기준: 개발 전체 또는 사전 지정 unseen 시험에서 geometry-only 대비 추가 이익이 없으면 prior-aware 우월성 삭제, 단순 정책/실패 지형도로 PIVOT.
- 가역성/책임/날짜: wrapper만 분리 / 연구자 / 2026-10-28. ADR-0006.

## 실험 계약

방법명은 GRA-RTK_V1_PROPOSED. 입력은 noisy camera RTK/IMU, 명시된 yaw branch 참조, K/D profile, 후보 기하, 방문 뒤 실제 target RTK와 pixel, covariance 모델, q/m budget이다. simulation truth는 센서 생성·offline 평가에만 사용한다. 선택의 commanded candidate location은 보정기의 측정 RTK를 대신하지 않는다. 실제 보정 자세·공개 출력의 frame 계약은 manuscript §3을 따른다.

출력은 선택 anchor/frame ID, q/n/visit count, solver 상태, data rank·고유값, η, U, 실패 사유, MODEL_ADMISSIBLE/HOLD/UNAVAILABLE 및 fallback 상태이다. MODEL_ADMISSIBLE은 현장 정확도 합격이 아니라 사전 정의된 local model gate 통과이다.

### 계획된 최소 코드 변경

1. `campaigns/stereo_v1_1/`에 별도 replay/selection runner 추가를 제안한다. 기존 `analyze_campaign.py`, `calibration_solver.py`는 원 freeze와 함께 보존한다. 새 runner는 `calibration_budget`와 `evaluation_mask_id`를 독립 필드로 갖는다.
2. 명목 Jacobian 선택과 실제 fitted-pose 사용 gate를 구분한 순수 정책 모듈을 제안한다. n<6에서는 기존 A를 호출하지 않고 NEED_MORE_PAIRS로 누적한다. qmax 이전 기하 rank 부족을 이유로 방문 자체를 중단하지 않는다.
3. θ(s)와 triangulation G의 전체 미분 exporter를 제안한다. 선택된 subset을 고정하고 shared camera RTK·IMU·anchor bias를 한 번만 perturb한다. cross covariance를 없애는 독립 합산 금지.
4. 새로운 artifact schema와 source hash를 남긴다. 기존 public CSV 열의 뜻이나 Workstation VALID/ESTIMATED 의미는 변경하지 않는다. UI 통합은 정책 검증 후 별도 작업이다.

위 파일명·API는 제안이며 아직 생성하거나 연결하지 않았다. 현재 추가한 Python은 원고 PDF를 만드는 문서용 builder뿐이다.

## Gate와 통과 조건

| Gate / milestone | 검사와 관찰 창 | PASS 기준 | HOLD/PIVOT/STOP | 책임 |
| --- | --- | --- | --- | --- |
| G-001 / M-001 계약 | 첫 replay pilot 전체; frame/RTK/visit/epoch/profile/hash | 원점·ENU/NED·optical/body 구분, 위치·영상 ID, 평가 mask가 전부 추적됨 | 누락 HOLD; GT 입력 유입 STOP | 구현자 |
| G-002 / M-002 수학·구현 | 알려진 singular/near-parallel case와 perturbation 검사 | rank/prior 분해, 동일 선형화점, 공유오차 한번계수, chain-rule 미분 수렴 | 불일치 HOLD, 중심모델 부적합 full R,t 분기 | 구현자+검증자 |
| G-003 / M-003 사전 동결 | 개발 분할 전체, test 개봉 직전 | 후보 U, Q, Ω, q/m, rvisit, threshold, metric, 실패·fallback 정책, 분석 hash 고정 | test 결과를 본 뒤 조정하면 STOP confirmatory 주장 | 연구자 |
| G-004 / M-004 성능 | 미관측 run/scene 단위 시험 한 묶음 | 사전 정한 τpos/coverage 조건 만족 및 비교군 대비 계획한 효과 확인 | 차이 없음은 PIVOT 단순법/실패보고; 새 결과를 숨기지 않음 | 연구자 |
| G-005 / M-005 현장 | 선택 방문-only 수행과 독립 평가 | 실제 q·이동시간 기록, 보정과 다른 평가 표적, GT/epoch 불확실성 보고 | GT 없으면 출력 특성화; 동기화 불명확하면 정지 표적 | 현장 담당 |

과학적 임계값은 현재 미정이다. 다음 항목은 실험 착수 전에 연구자가 선택할 입력이며, 경과 시간이나 내부 심사 Accept로 자동 승인하지 않는다.

- τpos: 운용에서 허용할 3D/거리 오차(m).
- cmin: 전체 적격 프레임에 대한 최소 출력률, δreg: fallback 포함 서비스 오차의 허용 악화.
- εrank, λmin,req, ηmax, Umax: 수치 scaling과 개발 operating envelope에 대응하는 정책 threshold.
- rvisit 및 재방문 판정 거리, m 측정 간격, covariance와 Ω 상관 시나리오.
- 새 run/scene 수: 기존 독립 run 변동을 바탕으로 검정력/정밀도 목표에 맞추어 결정. 100 MC를 독립 표본수로 대신하지 않음.

이 값 없이도 원고의 수식·정책 구조를 검토할 수 있지만, 배포 가능한 사용 판정이나 empirical sample sufficiency 결론은 낼 수 없다.

## 비교 및 실패 처리

- 첫 진단: 기존 frozen all/200 poses × all/200 evaluation의 2×2. 아직 실행하지 않음. 주 비교는 고정된 M에서 calibration만 바꾼다.
- 주 selector 비교: uniform/spatial spread/information-only/GRA-RTK, 동일 A·q·m·initialization·후보 접근 권한. 전체 A는 비용 기준, B는 estimator comparator로 분리.
- Gate 비교: 동일 coverage, 동일 fallback. 보류한 frame도 전체 분모에 유지. 위치를 출력하지 않은 경우 RMSE의 숫자 0으로 대체하지 않음.
- q×m<6인 조합: 최소 입력 미달로 표시. q=2의 이상 이론을 실제 solver 최소 입력으로 몰래 적용하지 않음.
- 같은 scene/run/seed를 개발과 시험에 나누어 넣지 않음. 실제 independent setup 불명확이면 interval·유의성 대신 기술통계.
- 출력 가능한 subset에 대한 오류와 전체 availability를 함께 보고한다. 모든 방법의 교집합만 골라 핵심 실패를 지우지 않는다.

## 위험 등록부

| 위험 | D/G 연결 | 최초 예방 | 검출 신호 | 즉시 대응과 fallback |
| --- | --- | --- | --- | --- |
| R-001 프레임 수를 공간점 수로 오해 | D-002/G-001 | dual ID/visit rule | q=n 자동 복제, 공간분포 불명확 | HOLD q 주장, 기존 scope 분석만 |
| R-002 evaluation mask 혼입 | D-002/G-001 | budget/mask 별도 schema | 비교별 M hash 불일치 | STOP 해당 비교, 고정 mask 재평가 |
| R-003 rank lifting을 관측 충분성으로 오해 | D-003/G-002 | data/prior 행 구분 | data rank 부족인데 total만 PASS | HOLD_GEOMETRY, 진단 수정 |
| R-004 shared bias를 i.i.d. 복제 | D-003/G-002 | 입력 s와 covariance block 정의 | frames 증가 시 shared variance가 소멸 | STOP covariance 주장, 보수 시나리오 |
| R-005 참조점/lever arm 오류 흡수 | D-001/G-002 | 기준점·중심 계약 | pose correction이 target/center bias와 함께 변함 | HOLD, 측량/모델 변경 |
| R-006 후보 전체 촬영 후 비용 절감 주장 | D-002/G-005 | replay/실제 acquisition 구분 | 수집 비용을 selected q만으로 계산 | 비용 주장을 삭제, 방문-only 시험 |
| R-007 기존 연구 재포장 | D-003/G-004 | [1–4]와 근접 baseline 명세 | information-only로 효과 설명됨 | prior-aware 신규성 철회, 단순법/조건지도 |
| R-008 원본 freeze 훼손·외부 상태 의존 | 전부/G-001 | 별도 namespace/manifest | 원 hash 변경, checkout 절대경로 | STOP 파생 실행, 원본 보존 및 상대경로 |

## 미확인 사항의 해결 경로

investigate: 기존 raw의 visit ID/RTK epoch/공통 mask/solver provenance(구현자, G-001 전).
experiment: threshold 성능·공유 bias 민감도·현장 절감(연구자, G-002 이후).
assume and proceed: 이번 문서는 한국어 방법 설계 초안이며 새 empirical 결과 없음(작성자).
user decision: 운용 오차 허용치·후속 실험 투자 범위(실험 착수 전, 현재 원고 작성을 막지 않음).
defer: full R,t/UI 자동 적용(고정 중심 모델 실패 또는 정책 검증 후).

## 현재 판정의 경계

내부 reviewer 판정은 이 방법 명세·조건부 유도·검증 프로토콜 원고에 대한 것이다. 새 시뮬레이션 정확도나 현장 개선이 입증되었다는 뜻으로 사용하지 않는다. 추가 성능 실험이 필요하면 이 계획의 gate를 완료한 뒤 결과를 원고의 새로운 판본에 추가하고 다시 심사한다.
