---
색상그룹: "시뮬레이션"
paper_id: "SIM-067"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2026
venue_year: "Applied Sciences, 2026"
title: "Geometric Principles of Stereo Vision: A Quantitative Evaluation and Physical Validation of the Classical Pipeline"
doi: "10.3390/app16126212"
source_url: "https://doi.org/10.3390/app16126212"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/app16126212"
summary_source_locator: "MDPI, Abstract/Results"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Geometric Principles of Stereo Vision: A Quantitative Evaluation and Physical Validation of the Classical Pipeline

**출판처·연도:** Applied Sciences, 2026
**공식 출처:** [https://doi.org/10.3390/app16126212](https://doi.org/10.3390/app16126212)

## 논문 내용 요약

**연구 질문:** classical stereo pipeline의 기하·정확도·물리적 타당성은 어떻게 benchmark할 것인가?

**방법과 평가:** survey, quantitative benchmark, physical validation을 수행하고 efficiency·radiometric robustness·density·detail trade-off 분석.

**확인된 결과:** 여러 성능 특성 간 fundamental trade-off를 보고.

**SASL과의 관계:** SASL classical stereo 선택·검증 항목에 참고.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/app16126212) — MDPI, Abstract/Results

## 탐색 연결

전통 stereo pipeline의 실물 target 검증 — 직접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
