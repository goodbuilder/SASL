# ADR-0006: RTK 기준 위치 예산 방법 원고와 미실행 검증의 분리

- Status: accepted
- Decision scope: 원고 작성·범위 분리. Method implementation and experiment status: proposed
- Date: 2026-10-28
- Owner: 사용자(두 번째 Simulation 방법 원고 작성 선택), 연구자(후속 검증)
- Links: [D-001–003, G-001–005, R-001–008](../../apps/Simulation/docs/papers/rtk_reference_budget/blueprint.md)
- Related: ADR-0005-simulation-calibration-claims; ADR-0004-gps-baseline-yaw-primary-paper-method
- Supersedes: none. 기존 사례 원고와 현장 원고는 보존한다.

## Context and decision question

사용자는 Workstation 현장 시험을 고려한 두 번째 Simulation 방법 원고와 세 명의 reviewer 심사를 요청했다. 최초 범위는 새 결과가 필요한 주장을 Risk-plan으로 계획하는 것이며 이번에 실험 실행을 지시하지 않았다. 기존 결과는 calibration/evaluation scope를 함께 바꾸므로 기준 위치 예산의 독립 효과를 증명하지 않는다. RTK 드론 보정과 정보 기반 관측 선택은 이미 선행연구가 있다.

## Options and tradeoffs

| 대안 | 장점 | 비용·위험 | 가역성 |
| --- | --- | --- | --- |
| 기존 결과만의 사례 논문 유지 | 현재 근거로 결과 완성 | 새 방법 방향 미충족 | 별도 판본 유지 |
| 고정 중심 A 위의 기준 위치 선택·보류 방법 명세 | 사용자의 방법 논문 방향, 작은 후속 변경 후보 | empirical 우월성 없음, 신규성 검증 필요 | 독립 wrapper·원고 |
| 지금 full R,t/새 Simulation/현장 실행 | 새 성능 근거 가능 | 최초 계획-only 범위 초과 및 비용 | 원본 보존 시 부분 가역 |

## Decision and rationale

새 원고는 GRA-RTK의 방법 계약, 알려진 방향 관측 기하의 적용 유도, 고정 평가·실패 분모를 포함한 검증 프로토콜로 작성한다. fixed-center 자세-only와 Workstation full R,t를 구분한다. 새로운 정확도 수치나 최소 기준 위치 수는 만들지 않는다. 구현·새 실험은 proposed로 두고 blueprint에 연결한다. 사용자 지정 reviewer.toml의 판단을 실제 반환대로 기록하며 Accept를 얻기 위해 근거를 조작하거나 실험을 수행했다고 쓰지 않는다.

## Evidence and assumptions

확인: Simulation A의 최소 6 valid stereo pairs, RPY_IMU·camera center fixed, 기존 prior-observability diagnostics; GPS_YAW90의 nominal-north branch 가정; Workstation의 measured yaw branch 및 full R,t 별도 경로; 기존 all/200의 평가 마스크 차이. 근거 위치와 hash는 새 evidence/source_manifest.json.

가정: 고정 중심 자세-only가 목표 운용 오차를 설명할 정도로 적합하다. 미확인: qpath, η/U threshold, gate 효과, 실제 방문시간 절감, 새 현장 GT 상태. 해당 항목은 G-001–005로 해결한다.

## Consequences and exit

명세의 검토·비판은 지금 가능하지만 성능 방법 논문의 실험 결론은 후속이다. 개발 pilot에서 참조점/중심 bias가 지배하면 fixed-center 주장 HOLD 후 측량 또는 full R,t 별도 연구로 PIVOT한다. information-only가 full gate와 같거나 더 좋으면 prior gate의 추가 기여를 철회한다. 시험 데이터 개봉 후 threshold를 바꾸면 confirmatory 주장을 중단하고 새 판본과 새 시험 분할을 정의한다. 기존 앱과 frozen 입력은 수정하지 않으며 새 원고·파생 산출물은 독립 폴더에서 되돌릴 수 있다.

## Verification

작성 범위 승인 근거는 사용자의 “두번째도 써보자”이다. 성능/배포/새 현장 실험 승인을 뜻하지 않는다. 결정·대안·위험·양방향 링크 기록 완료, 구현 및 실험 gate는 미완료. 다음 검토는 심사 지적 또는 후속 실험 착수 전에 수행한다.
