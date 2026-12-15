---
색상그룹: "시뮬레이션"
paper_id: "SIM-048"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2023
venue_year: "Sensors, 2023"
title: "Calibration of a Stereoscopic Vision System in the Presence of Errors in Pitch Angle"
doi: "10.3390/s23010212"
source_url: "https://doi.org/10.3390/s23010212"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.3390/s23010212"
summary_source_locator: "MDPI, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Calibration of a Stereoscopic Vision System in the Presence of Errors in Pitch Angle

**출판처·연도:** Sensors, 2023
**공식 출처:** [https://doi.org/10.3390/s23010212](https://doi.org/10.3390/s23010212)

## 논문 내용 요약

**연구 질문:** pitch-angle error가 있는 stereo camera를 보정해 3D scene 왜곡을 줄일 수 있는가?

**방법과 평가:** pitch error의 plane distortion 모델을 기반으로 오차를 추정하고 계산된 planes를 correction.

**확인된 결과:** pitch error 추정·보정법을 제안; 정량 결과 not checked.

**SASL과의 관계:** SASL attitude/pitch error study에 직접 관련, frame 기준 확인 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.3390/s23010212) — MDPI, Abstract

## 탐색 연결

pitch 오차가 stereo calibration에 미치는 영향 — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
