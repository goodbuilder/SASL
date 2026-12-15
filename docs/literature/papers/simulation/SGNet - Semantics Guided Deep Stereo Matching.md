---
색상그룹: "시뮬레이션"
paper_id: "SIM-090"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2020
venue_year: "ACCV, 2020"
title: "SGNet: Semantics Guided Deep Stereo Matching"
source_url: "https://openaccess.thecvf.com/content/ACCV2020/html/Chen_SGNet_Semantics_Guided_Deep_Stereo_Matching_ACCV_2020_paper.html"
summary_access_level: "publisher abstract"
summary_source_url: "https://openaccess.thecvf.com/content/ACCV2020/html/Chen_SGNet_Semantics_Guided_Deep_Stereo_Matching_ACCV_2020_paper.html"
summary_source_locator: "CVF proceedings page, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - baseline
---
# SGNet: Semantics Guided Deep Stereo Matching

**출판처·연도:** ACCV, 2020
**공식 출처:** [https://openaccess.thecvf.com/content/ACCV2020/html/Chen_SGNet_Semantics_Guided_Deep_Stereo_Matching_ACCV_2020_paper.html](https://openaccess.thecvf.com/content/ACCV2020/html/Chen_SGNet_Semantics_Guided_Deep_Stereo_Matching_ACCV_2020_paper.html)

## 논문 내용 요약

**연구 질문:** semantic features가 stereo matching ambiguity를 줄이는가?

**방법과 평가:** SGNet semantic-guided matching과 좌우 disparity/semantic consistency 기반 cost confidence 구성.

**확인된 결과:** deep semantic guidance 방법 제안; 구체 result not checked.

**SASL과의 관계:** semantic context 활용에 참고되나 SASL domain에서 확인 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://openaccess.thecvf.com/content/ACCV2020/html/Chen_SGNet_Semantics_Guided_Deep_Stereo_Matching_ACCV_2020_paper.html) — CVF proceedings page, Abstract

## 탐색 연결

semantic constraints와 confidence map — 기준선

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
