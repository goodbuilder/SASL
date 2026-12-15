# Simulation 논문 주장 선택과 추가 실험 계획

2026-10-28 · 상태: 추가 실험은 미실행, 추천은 잠정적. 책임자: 연구자, 구현 담당: 후속 작업자. 관련 결정: [ADR-0005](../../../../../docs/adr/ADR-0005-simulation-calibration-claims.md).

## 권고

현재 자료로는 **보정·평가 표본 규칙에 따른 경로 순위 역전의 기술적 사례 연구**를 쓸 수 있다. 높은 방법론적 신규성을 노린다면 **사전정보 의존성을 분리하여 보정을 승인하거나 보류하는 방법**을 1순위로 검토한다. 다만 관측 가능성과 정보 기반 보정 자체는 이미 연구되어 있다. 새로운 기여는 '작은 posterior covariance인데 실제 오차가 큰 경우를, GT 없는 입력으로 식별하고 일정한 출력 가용성에서 위험을 줄이는가'라는 구체적 질문에서 입증해야 한다. 현재 결과는 이 방법의 효과를 증명하지 않는다.

| 경로 | 방어할 주장 | 신규성 잠재력에 대한 판단 | 추가 작업 | 실패 시 남는 가치 |
| --- | --- | --- | --- | --- |
| A 현재 자료 | 결합 표본 프로토콜에 따라 경로 평균 순위가 달라지고 선정이 기록 반복에 민감하다 | 제한적. 구체적 반례·재현 자료 기여이며 새 알고리즘 아님 | 기존 CSV 재집계와 논문 수정, 완료 | 기술적 사례 연구 |
| B 우선 추천 | IMU prior로 채워진 정보와 관측이 제공하는 정보를 분리한 승인/보류 규칙이 동일 가용성에서 위험한 보정을 덜 승인한다 | 중상 잠재력. 기존 observability gate를 넘는 비교가 필요 | 작은 독립 분석 모듈, 기존 진단 확장, 새 독립 평가 | prior 의존성의 실패 지형도 |
| C 차선 | 평가 프레임을 고정하면 경로 선정의 표본 예산 민감성을 제어하는 안정성 규칙이 선택 regret를 줄인다 | 중간. 단순 재표본화는 신규성이 낮음 | 별도 평가 runner, 재보정 및 고정 프레임 평가 | 원고의 confounding을 분리하는 실험 |
| D 장기 | bbox 기준점 편향과 외부 자세 오차를 식별 가능하게 분리하면 unseen pose에서 bias가 감소한다 | 높을 수 있지만 불확실. 식별성·기존 연구 중복 위험 큼 | 관측 모델/특징 또는 추정 변수 변경, 더 큰 검증 범위 | 원인별 오차 분해 |

개발 시간은 측정되지 않아 수치로 약속하지 않는다. B는 기존 `calibration_solver.py`의 `_prior_observability`, fit component의 rank/condition/singular value를 재사용할 수 있어 D보다 변경 범위가 작을 것으로 추정한다. 단순히 기존 rank 필드를 이름만 바꾸는 것은 새 기여가 아니다.

## 결정 그래프

```mermaid
flowchart TD
  A[현재 위치: 기존 결과의 기술적 원고] -->|AND| G0[G-001 좌표·원자료·평가 마스크 계약 확인]
  A -->|AND| D1{D-001 후속 논문 주장 선택}
  D1 -->|CHOOSE 기본 추천| B[B 사전정보 의존성 승인·보류]
  D1 -->|CHOOSE| C[C 고정 평가의 예산 안정성]
  D1 -->|CHOOSE 장기| D[D 관측 기준점 편향 분리]
  G0 -->|IF 계약 충족| G1[G-002 GT 격리와 정보 분해]
  G0 -->|IF 불일치| H[HOLD 자료 계약 수정]
  H --> G0
  B --> G1
  G1 -->|IF PASS| G2[G-003 개발 분할에서 규칙 동결]
  G1 -->|IF 정보 분해 불가| C
  G2 --> G3[G-004 미관측 시험에서 위험·가용성 비교]
  G3 -->|IF PASS| P[B 방법 논문]
  G3 -->|IF 차이 없음| N[관측된 실패 지형도 또는 현재 사례 연구]
  C --> F[고정 V0 마스크로 2×2 및 예산 비교]
  F -->|IF 효과 재현| Q[C 방법 또는 분석 논문]
  F -->|IF 효과 소멸| N
  D --> I[식별성 반례와 Jacobian 검사]
  I -->|IF 구별 불가| S[STOP 관측 또는 센서 추가 없이는 주장 금지]
  I -->|IF 구별 가능| G2
```

AND는 병행 가능한 준비, CHOOSE는 주 주장 선택, IF는 관측된 gate 결과이다. 현재 사용자가 결정해야 진행되는 작업은 없다. 이 패키지의 범위는 A 작성과 B/C/D 계획이다. 후속 구현·고비용 재실행·실장비 적용은 이번에 하지 않는다.

## 확인된 사실과 미확인 가설

- **확인:** `evidence/path_summary.csv`에서 all_data A/B는 P0 최저, matched_200 A/B는 P2 최저. `paired_deltas.csv`에서 matched_200는 P2가 3/5 반복에서만 낮다. 현재 평균 차이는 1% 미만이다.
- **확인:** `analyze_campaign.py::_v0_evaluation_inputs`는 matched_200의 V0 평가쌍도 제한한다. 보정만의 예산 효과라고 부를 수 없다. 새 비교에서 보정 budget과 평가 mask를 별도 필드로 분리해야 한다.
- **확인:** `_prior_observability`는 IMU prior 포함/제외의 국소 Jacobian 진단을 제공한다. B의 data block은 RTK 항을 포함할 수 있고 A는 RTK 불확실성을 영상 가중치에 전파한다. `data_only`를 순수 image-only 또는 완전 무prior 증거로 바꾸어 부르면 안 된다.
- **가설:** prior가 강한 경우 형식적 수렴/작은 covariance가 나쁜 일반화를 가릴 수 있다. 원고의 경로 역전이 이 때문에 발생했다고 입증하지 않았다.
- **미확인:** 기존 모든 case의 정보행렬 저장 여부, 실제 rank-lifting 발생 빈도, 새 gate의 위험 감소, 새로운 비행의 stochastic independence, 시험 프레임 공통 가용성. 기록 또는 후속 실험으로 해결한다.

## D-001 주 주장 선택

질문: 현재 분석 논문을 넘는 주 기여는 무엇인가? 대안 A/B/C/D는 위 표. 기본 추천 B, 확정 구현 선택 아님. 근거는 기존 prior-observability 진단과 선택 불안정성이다. 예상 이익은 불필요한 보정 승인 감소, 비용은 기준 정의와 독립 평가이며 효과는 미측정. 주요 실패는 기존 observability 기법의 재포장 또는 GT 기반 gate이다. 연구자 책임, 변경 파일은 새 분석 모듈/결과 패키지로 격리하여 제거 가능. 조기 지표는 G-002 정보 분해 재현 가능 여부와 G-003 baseline 대비 위험–가용성 곡선. 첫 개발 분할에서 B가 유의미한 차별성을 제공하지 못하면 C로 전환하고, C도 구별 불가면 A로 복귀한다. 연결 ADR-0005, 마지막 검토 2026-10-28.

## D-002 정보 분해와 보류 정책

질문: gate의 근거를 기존 진단으로 충분히 만들 수 있는가? 대안 B1은 기존 'IMU 제외 data vs IMU 포함' 진단으로 제한, B2는 이미지·RTK·IMU의 국소 정보 블록을 명시적으로 저장하여 확장. 기본 B1으로 낮은 비용의 가능성 확인 후 B2가 필요하면 승격한다. B1을 image-only로 부르지 않는다. B/C의 잠재 위치는 동일 fitted pose에서 일관된 profiling/Schur complement를 해야 하며 서로 다른 선형화점의 행렬을 빼지 않는다. singular 또는 null 방향은 pseudo-inverse의 작은 값으로 안전하다고 해석하지 않고 보류한다. fixed-center 불확실성은 별도 ENU 전파 항으로 유지한다.

후보 지표(미검증)는 IMU prior 의존도, data block의 약한 방향, 선언된 목표 기하로 전파한 방향별 불확실성이다. PSD인 분해 H_total=H_data+H_imu를 같은 parameter scaling에서 확보한 경우에만 vᵀH_imu v/(vᵀH_total v)를 방향별 prior fraction으로 사용할 수 있다. B에서 RTK를 포함한 H_data는 순수 영상 정보가 아니다. 분모가 0 또는 행렬이 유효하지 않으면 unavailable. 이미지를 robust weighting한 Hessian은 정확한 빈도론적 Fisher 정보가 아니므로 확률 보증을 주장하지 않는다. v는 미리 고정한 약한 고유방향 또는 목표 ENU 전파 민감방향이며 시험 truth로 선택하지 않는다.

출력은 `ACCEPT_CALIBRATION`, `HOLD_PRIOR_DOMINATED`, `HOLD_UNOBSERVABLE`, `UNAVAILABLE` 및 근거 값, frame/units, calibration identity, policy hash이다. 보류 시 마지막 검증 보정 또는 sensor-only를 명시적 fallback으로 사용하고 그 오차도 별도로 평가한다. 보류 샘플을 삭제해 평균만 낮추는 정책은 금지한다. 책임자는 분석 구현자, 비용은 국소 진단 export와 evaluator 분리, 이익은 gate 설명 가능성. 실패는 scaling 의존성/RTK prior 오명명/거부율 착시, 조기 신호는 G-002 분해·영공간 검사 실패. 개발 자료 첫 검증에서 실패하면 B2 또는 C로 전환. 새 namespace만 제거하면 되돌릴 수 있다. ADR-0005, 2026-10-28.

## D-003 검증 설계

질문: 기존 기록 재분석과 새 독립 기록 중 무엇이 주장에 필요한가? 대안 V1은 기존 기록으로 feasibility 및 마스크 분리, V2는 새로운 기록과 unseen 조건으로 confirmatory 검증. 기본 순서 V1 → 통과 시 V2. 기존 5회와 이미 본 V0는 개발 자료로만 사용한다. 기존 V0에 맞춘 threshold를 'frozen holdout' 성능이라 부르지 않는다. 책임자 연구자, 비용은 V2의 새 기록·분석, 이익은 leakage 회피. 실패는 시험 결과를 보고 threshold/비교군을 수정하는 것. 첫 새 시험 개봉 시 policy hash와 개발 로그가 불일치하면 STOP하고 결과를 exploratory로 재분류한다. 새로운 사전등록 버전과 다른 시험 데이터로만 재시작한다. 원본 보존으로 되돌리기 가능, ADR-0005, 2026-10-28.

### 공통 실험 계약

| 항목 | 계획 |
| --- | --- |
| 방법명 | `PRIOR_SEPARATED_CALIBRATION_ADMISSION_V1` (가칭, 미구현) |
| 목적 | 동일 출력 가용성에서 과도하게 낙관적인 보정 승인을 줄이는지 검증 |
| 실행 입력 | 관측 pixel u/v, 측정 camera ENU center/공분산, optical IMU 관측/공분산, A/B의 drone RTK, fitted residual/Jacobian, 선언된 운용 목표 기하. GT·실제 평가오차 금지 |
| 보정/개발 truth | 개발 평가에서만 오차 label/threshold 검토에 사용; 실제 runtime에는 전달하지 않음 |
| 출력 | 보정/보류 상태와 기존 ENU 위치/optical RDF rotation 계약. body FRD/로컬 NED와 alias 금지 |
| 비교군 | 무조건 현재 CONVERGED 승인; posterior sigma threshold; data condition/rank-only gate; raw/sensor-only fallback; 제안 prior 분리 gate. 동일 coverage와 동일 fallback을 강제 |
| ablation | prior fraction 제거, data rank 제거, 목표 geometry propagation 제거; 나머지 policy·mask 동일 |
| 개발 요인 | 우선 P0/P2/P4, 공통 지원 내 보정 예산 100/200/400/all, IMU prior scale 0.5/1/2, nominal/bias RTK. 모두 provisional; 실제 유효 표본 수 확인 후 freeze |
| 공통 평가 | calibration budget과 무관한 V0 frame-ID mask를 미리 저장; timestamp pairing/GT validity 동일. mask hash·drop 이유·분모를 보고 |
| 독립 시험 | 최소 새 10 recorded runs를 서로 다른 seed로 계획(검정력 보장 아님). 보지 않은 고각/거리/좌우 heading/시간오프셋 조합 포함. 조건은 렌더링/FOV 유효성 확인 후 고정. 기존 single-condition 5회를 독립 표본 수에 더하지 않음 |
| 통계 단위 | recorded run/scene를 cluster로 두고 MC는 내부 조건부 민감도. cluster bootstrap은 독립성 감사 후에만 사용; 그 전은 개별 차이·범위만 보고 |
| 주 지표 | coverage(승인/전체), 승인 출력의 3D RMSE·P95·위험 초과율, 보류/fallback 포함 전체 서비스 오차; 위험 허용치 τ_m는 운용 요구 또는 개발 단계에서 명시하고 시험 전에 동결 |
| 보조 지표 | frame availability, solver failures, ENU 축별 오차, 예산·runtime cost, prior bias 조건별 실패. all-axis improvement로 scalar 개선을 대체하지 않음 |

### gate와 중단 기준

모든 수치 기준은 **잠정 기준**이며 개발 자료와 운용 요구에 맞추어 시험 개봉 전에 확정한다. 현재 미실행이므로 PASS라고 기록하지 않는다.

- **G-001 / M-001 계약 감사:** 보정/평가 ID·mask hash·단위·카메라 origin·R_WC 방향을 기록하고 모든 처리 case가 성공/실패/보류 분모에 포함되어야 PASS. 불일치 한 건이면 HOLD, 데이터 누출이면 STOP. 책임: 구현자. 관찰 창: 새 pilot 한 번 전체.
- **G-002 / M-002 분해 확인:** 한 선형화점에서 분해의 수치 재구성, 알려진 singular geometry, IMU prior만 강화한 rank lifting, optical-to-ENU perturbation 검사. 합성 문제에서 기대 결과 불일치 하나라도 HOLD. 유효 정보 분해가 본질적으로 불가능하면 PIVOT B1의 제한된 주장 또는 C. 책임: 구현자/검증자. 관찰 창: 구현 후 targeted tests와 첫 pilot. 허용오차는 Jacobian finite-difference 수렴 조사로 정하고 임의 0 잔차를 강요하지 않는다.
- **G-003 / M-003 규칙 동결:** 개발 데이터에서 모든 baseline·ablation·threshold와 분석 코드 hash를 확정. 최소 승인 coverage 80%(잠정)를 유지하지 못하면 trivial reject-all이므로 PIVOT. 새 자료의 truth-free 호출을 monkeypatch/allowlist로 검사. 책임: 연구자. 관찰 창: 개발 분할 전체, 시험 열기 직전.
- **G-004 / M-004 과학적 결과:** 동일 coverage에서 제안 gate의 위험 초과율이 posterior-only 대비 상대 20% 감소(잠정), fallback 포함 전체 P95 악화 5% 이내(잠정), 개선 방향이 최소 8/10 새 runs(잠정). τ_m와 표본수는 사전 운용·검정력 검토에서 재설정 가능하나 시험 후에는 변경 금지. cluster interval이 0 효과를 포함하면 강한 우월성 주장을 HOLD하고 관측 효과로 제한. 품질·가용성이 충돌하면 PIVOT 실패 지형도/A. 책임: 연구자. 관찰 창: 미관측 시험 한 묶음 전체. 이 수치는 안전 인증 기준이 아니다.

### C의 구체적 다음 실험

`analyze_campaign.py`를 바꾸면 기존 freeze의 정체성을 훼손할 수 있으므로 새 runner에서 frozen rotations와 평가 함수를 재사용한다. 먼저 동일 V0 mask에 대해 `(all 보정, all 평가), (200 보정, all 평가), (all 보정, 200 평가), (200 보정, 200 평가)` 2×2를 계산하여 현재의 순위 역전이 어디서 발생하는지 분리한다. 이는 기존 보정 결과를 이용할 수 있으나 **새 평가 결과**이므로 이번에는 실행하지 않았다. 이어 공통 지원 내 예산별 재보정이 필요할 때만 새로운 analysis ID로 실행한다. 목적은 수량/구성/평가 마스크를 구분하는 것, 기준은 공통 frame hash와 두 방법의 실행별 변화이다. 차이가 소멸하면 원고의 '결합 프로토콜 사례'만 유지하고 보정 예산 효과를 주장하지 않는다. 안정성 기반 selector는 개발 자료의 worst-case regret 또는 budget간 순위 변동을 최소화하는 후보로 한정하고, 새 시험에서 raw/P0/현재 P2/정보량 selector와 비교한다. regret 계산에 쓰는 시험 oracle는 평가 전용이다.

### D의 구체적 다음 실험

bbox center-to-reference offset와 optical attitude를 동시에 넣으면 서로 설명을 대체할 수 있다. 첫 단계는 실제 객체 pose·좌우 시각·거리 변화에서 두 Jacobian의 rank/상관을 조사하고, 동일 영상 관측을 생성하는 다른 파라미터 조합의 반례를 찾는 것이다. 같은 관측으로 분리 불가하면 GT로 억지 식별하지 않고 STOP한다. 알려진 CAD keypoint, silhouette anchor 또는 추가 센서가 필요하면 작은 수정 범위를 넘어가므로 별도 연구로 전환한다. 비교는 고정 bbox center, bias-only, attitude-only, joint model; runtime 입력과 calibration truth를 명확히 분리한다. 최근 UAV bbox/reference mismatch 연구가 발견되어 단순 bbox offset 학습은 차별성이 약하다. 아래 접근 제한 논문 원문 확인이 선행 gate다.

## 위험과 빠른 예방

| 위험 | 연결 | 가장 이른 예방 | 신호와 관찰 창 | 즉시 대응 | fallback |
| --- | --- | --- | --- | --- | --- |
| R-001 GT leakage | D-002/G-002 | 별도 input allowlist와 GT 미전달 | pilot에서 evaluator import/input 접근 한 건 | STOP 해당 결과 격리 | 진단-only/A |
| R-002 평가 mask 혼입 | D-003/G-001 | budget과 eval-mask 필드 분리 | 모든 비교의 frame hash 불일치 | HOLD 재페어링 | 결합 프로토콜 주장 |
| R-003 prior 정보 오명명 | D-002/G-002 | IMU/RTK/image 블록 정의 | 첫 분해 검사에서 재구성 실패 | HOLD 분해 수정 | B1 제한적 진단 |
| R-004 거부율 착시 | D-002/G-003 | equal coverage 및 fallback 평가 | 개발 전체에서 coverage 80% 미만 | PIVOT threshold/gate | condition-only 또는 A |
| R-005 문헌 중복 | D-001/G-003 | [1–3] 외 prior-aware/degeneracy 최신 원문 비교표 | 구현 전 가장 가까운 방법과 차이 없음 | 방법 우월성 주장 HOLD | 실험·실패 지형도 |
| R-006 반복 독립성 과장 | D-003/G-004 | seed/scene/run 감사 | 시험 묶음에서 seed 상태 미확인 | CI·유의성 중단 | 조건부 기술통계 |
| R-007 freeze 훼손 | D-003/G-001 | 별도 runner/output namespace | 실행 전후 원 hash 한 건 변경 | STOP 원본 변경 작업 취소 | 보존 snapshot 재사용 |
| R-008 이식성 | D-003/G-001 | 데이터·코드 상대경로와 manifest | handoff 전 필수 파일 누락 | HOLD 패키지 작성 | 재집계-only 패키지 |

## 불확실성 해소 목록

- investigate / 구현자 / G-001 전: 실제 frame-ID, frozen algorithm hash, 저장된 Jacobian 정보 범위.
- experiment / 연구자 / G-004: prior gate의 효과와 일반화. 결과를 미리 가정하지 않는다.
- assume and proceed / 작성자: 현재 원고는 한국어 기술적 사례 연구로 작성. 목표 저널이 정해지면 형식·기여 수준을 재검토.
- user decision / 후속 구현 착수 시: A/B/C/D 중 투자 대상과 운용 오차 τ_m. 현재 문서 작업을 막지 않는다.
- defer / 연구자: D의 신규 관측 모델 세부 파라미터와 실장비 적용.

## 선행연구 대조 및 접근 한계

- [Freundlich et al., CVPR 2015](https://www.cv-foundation.org/openaccess/content_cvpr_2015/papers/Freundlich_Exact_Bias_Correction_2015_CVPR_paper.pdf): 스테레오 편향과 covariance가 이미 연구됨. 단순 range correction은 신규 주장으로 약하다. 원문 확인.
- [Ling & Shen 2019](https://arxiv.org/abs/1903.10705): 관측 가능성을 반영한 스테레오 보정과 수렴 판단이 존재. 초록/저자 메타데이터 확인. gate 추가만으로 최초성 주장 금지.
- [Schneider et al. 2019](https://arxiv.org/abs/1901.07242): 정보량 기반 구간 선택이 존재. 초록/저자 메타데이터 확인. C는 단순 좋은 구간 선택 이상의 통제된 결과 필요.
- [Revisiting Stereo Triangulation in UAV Distance Estimation](https://www.mdpi.com/1424-8220/26/15/4798): 검색 반환의 §4에 bbox 중심과 물리 기준점 불일치 및 offset correction이 명시됨. 직접 열기는 HTTP 429로 실패, 원문 전체·서지 날짜 검증 미완료. D의 중복 위험 신호로만 쓰며 방법 세부를 확인했다고 주장하지 않음.
- `Online Self-Calibration for Visual-Inertial Navigation Systems` 관련 저자 PDF와 LiDAR-IMU observability 논문을 검색했으나 각각 크기 제한/timeout으로 본문 확인 실패. B를 최초 방법으로 확정하지 않는 이유이며, 구현 전 최신 원문 비교가 필요하다.

Coordinate contract checked: ENU position, camera optical RDF, link FLU, PX4 NED/body FRD 분리; 기존 좌표·solver targeted tests 결과는 verification.txt 참조.
