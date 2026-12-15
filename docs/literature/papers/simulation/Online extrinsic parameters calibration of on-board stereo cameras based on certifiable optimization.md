---
색상그룹: "시뮬레이션"
paper_id: "SIM-053"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2025
venue_year: "Measurement, 2025"
title: "Online extrinsic parameters calibration of on-board stereo cameras based on certifiable optimization"
doi: "10.1016/j.measurement.2024.115911"
source_url: "https://doi.org/10.1016/j.measurement.2024.115911"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.measurement.2024.115911"
summary_source_locator: "Teesside University portal, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Online extrinsic parameters calibration of on-board stereo cameras based on certifiable optimization

**출판처·연도:** Measurement, 2025
**공식 출처:** [https://doi.org/10.1016/j.measurement.2024.115911](https://doi.org/10.1016/j.measurement.2024.115911)

## 논문 내용 요약

**연구 질문:** 주행 중 onboard stereo extrinsic drift를 globally certifiable optimization으로 보정할 수 있는가?

**방법과 평가:** plane-distributed sparse feature로 epipolar error 최적화, outlier 제거 후 5DOF 추정 및 global certificate.

**확인된 결과:** 높은 accuracy/reliability와 offline 수준 disparity map 품질을 보고.

**SASL과의 관계:** online calibration과 관련되나 차량 feature 조건을 확인해야 함.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.measurement.2024.115911) — Teesside University portal, Abstract

## 탐색 연결

진동·온도 변화 이후 on-board stereo extrinsic 복구 — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
