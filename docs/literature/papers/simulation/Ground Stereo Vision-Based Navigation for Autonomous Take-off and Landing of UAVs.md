---
색상그룹: "시뮬레이션"
paper_id: "SIM-007"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: "8E98LFE3"
year: 2016
venue_year: "International Journal of Advanced Robotic Systems, 2016"
title: "Ground Stereo Vision-Based Navigation for Autonomous Take-off and Landing of UAVs: A Chan-Vese Model Approach"
aliases:
  - "Ground Stereo Vision-Based Navigation for Autonomous Take-off and Landing of UAVs"
author_hint: "Tang et al."
doi: "10.5772/62027"
source_url: "https://doi.org/10.5772/62027"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.5772/62027"
summary_source_locator: "SAGE, Abstract"
summary_coordinate_frames: "이미지 위치 domain (pixel)과 spatial position (meter), X/Y/Z 명시; spatial reference frame·축 부호는 not checked."
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# Ground Stereo Vision-Based Navigation for Autonomous Take-off and Landing of UAVs

**Zotero:** [Zotero에서 열기](zotero://select/library/items/8E98LFE3)

**출판처·연도:** International Journal of Advanced Robotic Systems, 2016
**목록의 저자 표기:** Tang et al.
**공식 출처:** [https://doi.org/10.5772/62027](https://doi.org/10.5772/62027)

## 논문 내용 요약

**연구 질문:** GNSS-denied에서 고정익 UAV 이착륙을 지상 stereo vision으로 안내할 수 있는가?

**방법과 평가:** Chan–Vese 검출, 예측 ROI와 PTU 측정을 EKF에 융합하고 offline·online 실험으로 삼각측량법과 비교.

**확인된 결과:** 정확도·강건성·실시간성이 개선됐다고 보고.

**SASL과의 관계:** UAV 시각 위치추정에 관련되나 지상/PTU 기하는 SASL과 다름.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.5772/62027) — SAGE, Abstract

## 탐색 연결

ground stereo를 UAV landing/navigation에 적용한 응용 범위 참고.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
