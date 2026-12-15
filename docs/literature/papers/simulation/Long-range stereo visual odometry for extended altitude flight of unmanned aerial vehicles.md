---
색상그룹: "시뮬레이션"
paper_id: "SIM-050"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2016
venue_year: "The International Journal of Robotics Research, 2016"
title: "Long-range stereo visual odometry for extended altitude flight of unmanned aerial vehicles"
doi: "10.1177/0278364915581194"
source_url: "https://doi.org/10.1177/0278364915581194"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1177/0278364915581194"
summary_source_locator: "SAGE, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Long-range stereo visual odometry for extended altitude flight of unmanned aerial vehicles

**출판처·연도:** The International Journal of Robotics Research, 2016
**공식 출처:** [https://doi.org/10.1177/0278364915581194](https://doi.org/10.1177/0278364915581194)

## 논문 내용 요약

**연구 질문:** stereo VO가 UAV의 높은 고도에서 scale 약화와 triangulation 오차를 견딜 수 있는가?

**방법과 평가:** traditional stereo VO를 부정확한 triangulation과 약하게 관측되는 baseline scale에 맞게 수정; fixed-wing flight test.

**확인된 결과:** 지상고도 최대 120m에서 stereo visual pose estimation 시연.

**SASL과의 관계:** UAV localization과 관련되나 고도·센서 조건 한정.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1177/0278364915581194) — SAGE, Abstract

## 탐색 연결

30–120 m 고도에서 triangulation bias와 baseline observability — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Cross-track - Candidate error pathways|Cross-track — Error pathways to compare (unranked)]]
- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
