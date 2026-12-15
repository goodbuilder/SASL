---
색상그룹: "시뮬레이션"
paper_id: "SIM-058"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2022
venue_year: "Sensors, 2022"
title: "Sensing Range Extension for Short-Baseline Stereo Camera Using Monocular Depth Estimation"
doi: "10.3390/s22124605"
source_url: "https://doi.org/10.3390/s22124605"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s22124605"
summary_source_locator: "MDPI, Methods/results excerpts"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - adjacent
---
# Sensing Range Extension for Short-Baseline Stereo Camera Using Monocular Depth Estimation

**출판처·연도:** Sensors, 2022
**공식 출처:** [https://doi.org/10.3390/s22124605](https://doi.org/10.3390/s22124605)

## 논문 내용 요약

**연구 질문:** short-baseline stereo의 sensing range를 monocular depth estimation으로 늘릴 수 있는가?

**방법과 평가:** 겹치는 범위에서 stereo/monocular depth 쌍으로 scale factor를 RANSAC 추정하고 바깥 depth를 융합.

**확인된 결과:** 기존 MDE 재학습 없이 확장 절차를 평가; 정량 finding not checked.

**SASL과의 관계:** SASL 장거리 depth 보완에 간접 관련, monocular scale bias 관리 필요.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s22124605) — MDPI, Methods/results excerpts

## 탐색 연결

short-baseline stereo의 range 확장과 depth fusion — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Error correction and observation fusion|Simulation — Error correction and observation fusion]]
- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
