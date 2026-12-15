---
색상그룹: "시뮬레이션"
paper_id: "SIM-043"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2018
venue_year: "Sensors, 2018"
title: "A Versatile Method for Depth Data Error Estimation in RGB-D Sensors"
doi: "10.3390/s18093122"
source_url: "https://doi.org/10.3390/s18093122"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s18093122"
summary_source_locator: "PMC/MDPI, Abstract/Methods"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - adjacent
---
# A Versatile Method for Depth Data Error Estimation in RGB-D Sensors

**출판처·연도:** Sensors, 2018
**공식 출처:** [https://doi.org/10.3390/s18093122](https://doi.org/10.3390/s18093122)

## 논문 내용 요약

**연구 질문:** 여러 RGB-D 기술의 depth error를 범용 방식으로 추정할 수 있는가?

**방법과 평가:** 3D-space point errors에서 RMS depth error 산출; plane/checkerboard reference 사용.

**확인된 결과:** 센서 기술과 무관하게 적용 가능하고 plane estimate error에 강건하다고 보고.

**SASL과의 관계:** depth QA 방식에 간접 참고; RGB-D 결과를 stereo에 전용하면 안 됨.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s18093122) — PMC/MDPI, Abstract/Methods

## 탐색 연결

RGB-D 깊이 오차 추정·보정 절차 — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
