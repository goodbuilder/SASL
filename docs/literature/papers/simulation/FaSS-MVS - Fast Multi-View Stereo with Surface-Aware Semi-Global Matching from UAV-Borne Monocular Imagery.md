---
색상그룹: "시뮬레이션"
paper_id: "SIM-063"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2024
venue_year: "Sensors, 2024"
title: "FaSS-MVS: Fast Multi-View Stereo with Surface-Aware Semi-Global Matching from UAV-Borne Monocular Imagery"
doi: "10.3390/s24196397"
source_url: "https://doi.org/10.3390/s24196397"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.3390/s24196397"
summary_source_locator: "MDPI, Methods/pipeline"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - adjacent
---
# FaSS-MVS: Fast Multi-View Stereo with Surface-Aware Semi-Global Matching from UAV-Borne Monocular Imagery

**출판처·연도:** Sensors, 2024
**공식 출처:** [https://doi.org/10.3390/s24196397](https://doi.org/10.3390/s24196397)

## 논문 내용 요약

**연구 질문:** UAV monocular sequences로 surface-aware fast multi-view stereo를 어떻게 수행하는가?

**방법과 평가:** hierarchical plane-sweep MVS와 surface-aware SGM, depth/normal/confidence maps 및 geometric outlier filtering.

**확인된 결과:** 초록/본문 발췌는 파이프라인을 제시; 수치 비교 not checked.

**SASL과의 관계:** MVS와 관련되나 binocular stereo와 시점 수·성능 조건 다름.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.3390/s24196397) — MDPI, Methods/pipeline

## 탐색 연결

UAV imagery의 다중시점 matching과 3D reconstruction — 인접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
