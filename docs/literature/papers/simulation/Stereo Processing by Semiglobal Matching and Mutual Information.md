---
색상그룹: "시뮬레이션"
paper_id: "SIM-020"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: E2NET97T
year: 2008
venue_year: "IEEE TPAMI, 2008"
title: "Stereo Processing by Semiglobal Matching and Mutual Information"
author_hint: "Hirschmüller"
doi: "10.1109/tpami.2007.1166"
source_url: "https://doi.org/10.1109/TPAMI.2007.1166"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1109/TPAMI.2007.1166"
summary_source_locator: "PubMed abstract; IEEE metadata"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# Stereo Processing by Semiglobal Matching and Mutual Information

**Zotero:** [Zotero에서 열기](zotero://select/library/items/E2NET97T)

**출판처·연도:** IEEE TPAMI, 2008
**목록의 저자 표기:** Hirschmüller
**공식 출처:** [https://doi.org/10.1109/TPAMI.2007.1166](https://doi.org/10.1109/TPAMI.2007.1166)

## 논문 내용 요약

**연구 질문:** 방사 차이가 있는 입력 영상에서 빠른 stereo matching을 어떻게 구현하는가?

**방법과 평가:** Mutual-Information pixel cost와 다방향 path optimization으로 global smoothness를 근사; 후처리도 다룸.

**확인된 결과:** 표준 stereo images 비교에서 높은 순위를 보고.

**SASL과의 관계:** SASL matcher baseline 비교에 참고되나 metric accuracy와 혼동 금지.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1109/TPAMI.2007.1166) — PubMed abstract; IEEE metadata

## 탐색 연결

SGM, mutual-information matching cost, subpixel refinement의 고전 비교점.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
