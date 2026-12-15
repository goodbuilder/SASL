---
색상그룹: "시뮬레이션"
paper_id: "SIM-002"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: 2SIQU9BS
year: 1997
venue_year: "Computer Vision and Image Understanding, 1997"
title: "Triangulation"
author_hint: "Hartley & Sturm"
doi: "10.1006/cviu.1997.0547"
source_url: "https://doi.org/10.1006/cviu.1997.0547"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1006/cviu.1997.0547"
summary_source_locator: "ScienceDirect, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# Triangulation

**Zotero:** [Zotero에서 열기](zotero://select/library/items/2SIQU9BS)

**출판처·연도:** Computer Vision and Image Understanding, 1997
**목록의 저자 표기:** Hartley & Sturm
**공식 출처:** [https://doi.org/10.1006/cviu.1997.0547](https://doi.org/10.1006/cviu.1997.0547)

## 논문 내용 요약

**연구 질문:** 잡음이 있는 두 이미지 광선에서 3D 점을 어떻게 추정하는가?

**방법과 평가:** Gaussian image-coordinate noise로 projective-invariant least squares를 세우고 비반복 전역 최소해를 비교.

**확인된 결과:** 국소 최소를 피하고 비교법보다 일관되게 나은 결과를 보고.

**SASL과의 관계:** SASL 삼각측량 오차 검증에 직접 관련, 프레임·잡음모델 차이는 맞춰야 함.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1006/cviu.1997.0547) — ScienceDirect, Abstract

## 탐색 연결

대응점 오차가 있을 때 두-view 3D 교차점을 구하는 triangulation 기준.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Cross-track - Candidate error pathways|Cross-track — Error pathways to compare (unranked)]]
- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
