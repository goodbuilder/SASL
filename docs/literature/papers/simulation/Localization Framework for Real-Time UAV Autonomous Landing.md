---
색상그룹: "시뮬레이션"
paper_id: "SIM-008"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: "AQZFXQ63"
year: 2017
venue_year: "Sensors, 2017"
title: "Localization Framework for Real-Time UAV Autonomous Landing: An On-Ground Deployed Visual Approach"
aliases:
  - "Localization Framework for Real-Time UAV Autonomous Landing"
author_hint: "Kong et al."
doi: "10.3390/s17061437"
source_url: "https://doi.org/10.3390/s17061437"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.3390/s17061437"
summary_source_locator: "MDPI, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# Localization Framework for Real-Time UAV Autonomous Landing

**Zotero:** [Zotero에서 열기](zotero://select/library/items/AQZFXQ63)

**출판처·연도:** Sensors, 2017
**목록의 저자 표기:** Kong et al.
**공식 출처:** [https://doi.org/10.3390/s17061437](https://doi.org/10.3390/s17061437)

## 논문 내용 요약

**연구 질문:** GNSS-denied UAV 착륙용 실시간 지상 시각 위치추정은 어떻게 구성되는가?

**방법과 평가:** 지상 stereo 기반 표적 탐지·위치추정·안내 프레임워크를 데이터셋/실험으로 평가.

**확인된 결과:** 실험 결과가 접근의 feasibility/effectiveness를 보였다고 보고; 수치 not checked.

**SASL과의 관계:** UAV localization 검증 흐름에 참고되나 가시거리·동기화 조건을 고려해야 함.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.3390/s17061437) — MDPI, Abstract

## 탐색 연결

on-ground visual localization을 UAV landing에 적용한 시스템 맥락.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
