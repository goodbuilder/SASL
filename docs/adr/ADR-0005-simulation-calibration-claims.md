# ADR-0005: Simulation 보정 논문의 현재 주장과 후속 방법 연구 분리

- Status: proposed (후속 방법); 현재 원고·계획 작성은 사용자 요청 범위에서 수행
- Date: 2026-10-28
- Owner: 연구자
- Blueprint: [D-001–003, G-001–004, R-001–008](../../apps/Simulation/docs/papers/calibration_path_audit/blueprint.md)
- Supersedes: none

## Context and question

사용자는 Simulation의 기존 결과로 논문을 작성·심사하고, 작은 코드 수정과 새 결과가 필요한 큰 신규성 주장은 계획만 요청했다. 기존 all_data와 matched_200는 보정과 평가의 표본 집합을 동시에 바꾼다. 고정 covariance 선정과 실제 평가 평균도 서로 다른 대상량이다. 현재 근거만으로 보정 예산의 인과효과나 신규 gate 성능을 주장해서는 안 된다.

## Constraints and alternatives

| 대안 | 이익 | 비용·실패 위험 | 되돌리기 |
| --- | --- | --- | --- |
| A 기존 결과의 기술적 사례 연구 | 즉시 검증 가능한 주장 | 방법론적 신규성 제한 | 독립 원고 버전 |
| B prior 분리 승인·보류 | 작은 진단 확장으로 큰 연구 질문 | 기존 연구 중복, gate 효과 미확인 | 별도 모듈 제거 |
| C 고정 평가의 예산 안정성 | confounding을 직접 분리 | 재평가/재보정 필요 | 새 분석 버전 분리 |
| D bbox 기준점·자세 공동 보정 | 구조적 오차 원인 접근 | 식별성 실패, 작은 수정 범위 초과 | 별도 연구로 중단 |

## Proposed decision and rationale

현재는 A를 근거 범위에 맞추어 작성한다. 후속 연구는 B를 우선 추천하되, 순수 영상 정보와 RTK/IMU 정보의 구분 및 기존 observability baseline 대비 차별성이 G-002/G-003을 통과해야 한다. B 실패 시 C, C에서도 효과가 구분되지 않으면 A 또는 실패 지형도로 복귀한다. 원래 frozen solver/분석 파일은 수정하지 않고 별도 runner와 analysis namespace를 제안한다. 이 ADR은 후속 실험 실행 승인이 아니다.

## Evidence and assumptions

확인된 자료: [경로 집계](../../apps/Simulation/docs/papers/calibration_path_audit/evidence/path_summary.csv), [실행 차이](../../apps/Simulation/docs/papers/calibration_path_audit/evidence/paired_deltas.csv), producer `analyze_campaign.py::_v0_evaluation_inputs`, `calibration_solver.py::_prior_observability`. 미확인: B의 위험 감소, 독립 run 효과, D 식별성. gate 기준과 추가 자료는 blueprint에 정의한다.

## Consequences and exit contract

현재 결과와 계획의 구분 및 freeze 보존이 쉬워지나 높은 신규성 방법 논문까지는 새 증거가 필요하다. 조기 신호는 첫 pilot의 mask/GT/정보분해 검사이고 하나의 계약 위반도 HOLD 또는 STOP이다. 개발 분할 전체에서 equal-coverage 차별성이 없으면 C로 전환한다. 첫 unseen 시험에서 개발 후 policy 변경을 발견하면 confirmatory 주장을 철회하고 새 버전으로 재등록한다. 원 데이터와 분석은 보존하고 후속 출력만 격리하여 되돌린다. Git 메타데이터 연결이 끊겨 tracked/ignored 상태 확인은 별도 복구 후 필요하다.

## Verification and review

- 대안·위험·가정 구분과 blueprint 양방향 연결 완료.
- 후속 선택의 연구자 확정 및 G-002–004는 미완료.
- Review date: 2026-10-28; 후속 구현 전 또는 새로운 원문/자료가 차별성 가정을 바꾸면 재검토.
