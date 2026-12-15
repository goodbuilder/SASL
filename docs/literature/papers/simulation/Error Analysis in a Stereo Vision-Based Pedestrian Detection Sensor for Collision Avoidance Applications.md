---
색상그룹: "시뮬레이션"
paper_id: "SIM-095"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2010
venue_year: "Sensors, 2010"
title: "Error Analysis in a Stereo Vision-Based Pedestrian Detection Sensor for Collision Avoidance Applications"
doi: "10.3390/s100403741"
source_url: "https://doi.org/10.3390/s100403741"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s100403741"
summary_source_locator: "MDPI/PMC, Results"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Error Analysis in a Stereo Vision-Based Pedestrian Detection Sensor for Collision Avoidance Applications

**출판처·연도:** Sensors, 2010
**공식 출처:** [https://doi.org/10.3390/s100403741](https://doi.org/10.3390/s100403741)

## 논문 내용 요약

**연구 질문:** 자동차 pedestrian collision avoidance용 stereo sensor depth error는 거리별 어떠한가?

**방법과 평가:** 시스템 파라미터 기반 analytical error analysis와 실제 steering/braking/avoidance experiments.

**확인된 결과:** 약 15m에서 ±1.5m, 10m에서 ±0.7m, 5m에서 ±0.2m 이하 error 예를 제시.

**SASL과의 관계:** SASL range-dependent error envelopes 참고; 자동차 geometry와 다름.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s100403741) — MDPI/PMC, Results

## 탐색 연결

passive stereo depth error와 RTK 기반 field validation — 직접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
