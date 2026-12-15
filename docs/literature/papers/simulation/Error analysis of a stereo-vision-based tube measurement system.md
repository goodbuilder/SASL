---
색상그룹: "시뮬레이션"
paper_id: "SIM-031"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2020
venue_year: "Measurement, 2020"
title: "Error analysis of a stereo-vision-based tube measurement system"
doi: "10.1016/j.measurement.2020.107659"
source_url: "https://doi.org/10.1016/j.measurement.2020.107659"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.measurement.2020.107659"
summary_source_locator: "ScienceDirect, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Error analysis of a stereo-vision-based tube measurement system

**출판처·연도:** Measurement, 2020
**공식 출처:** [https://doi.org/10.1016/j.measurement.2020.107659](https://doi.org/10.1016/j.measurement.2020.107659)

## 논문 내용 요약

**연구 질문:** multi-stereo tube measurement의 오차원과 전파를 어떻게 정의·분석하는가?

**방법과 평가:** reconstructed tube centerline과 design model 간 거리를 error로 정의하고 propagation model을 시험.

**확인된 결과:** 초록은 정의·모델을 설명; 수치 finding not checked.

**SASL과의 관계:** SASL pipeline-level error definition에 참고; tube-specific geometry 한계.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.measurement.2020.107659) — ScienceDirect, Abstract

## 탐색 연결

calibration·matching·reconstruction 오차 전파 모델 — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
