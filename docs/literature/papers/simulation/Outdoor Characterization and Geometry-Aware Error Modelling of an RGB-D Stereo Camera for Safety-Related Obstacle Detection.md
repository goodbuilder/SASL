---
색상그룹: "시뮬레이션"
paper_id: "SIM-046"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2025
venue_year: "Sensors, 2025"
title: "Outdoor Characterization and Geometry-Aware Error Modelling of an RGB-D Stereo Camera for Safety-Related Obstacle Detection"
doi: "10.3390/s25247495"
source_url: "https://doi.org/10.3390/s25247495"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s25247495"
summary_source_locator: "MDPI, Methods/Results/Conclusions"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - adjacent
---
# Outdoor Characterization and Geometry-Aware Error Modelling of an RGB-D Stereo Camera for Safety-Related Obstacle Detection

**출판처·연도:** Sensors, 2025
**공식 출처:** [https://doi.org/10.3390/s25247495](https://doi.org/10.3390/s25247495)

## 논문 내용 요약

**연구 질문:** outdoor D455 depth error는 거리·FOV angle·illumination에 따라 어떻게 변하는가?

**방법과 평가:** 4–16m, 0–35° off-axis 및 조명 128회 시험으로 geometry-aware regression 구축.

**확인된 결과:** 오차는 거리·각도와 함께 증가, 16m 표적에서 최대 3.5m; projector 이득은 일반 거리에서 작다고 보고.

**SASL과의 관계:** field validity/error envelope에 참고되나 RGB-D-specific.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s25247495) — MDPI, Methods/Results/Conclusions

## 탐색 연결

거리·시야각 조건을 포함한 depth error 모델 — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Error correction and observation fusion|Simulation — Error correction and observation fusion]]
- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
