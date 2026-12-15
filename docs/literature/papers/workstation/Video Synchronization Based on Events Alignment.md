---
색상그룹: "워크스테이션"
paper_id: "WS-012"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: SEC4LAB6
year: 2012
venue_year: "Pattern Recognition Letters, 2012"
title: "Video Synchronization Based on Events Alignment"
author_hint: "Liu et al."
doi: "10.1016/j.patrec.2012.02.009"
source_url: "https://doi.org/10.1016/j.patrec.2012.02.009"
summary_access_level: "publisher abstract indexed"
summary_source_url: "https://www.sciencedirect.com/science/article/abs/pii/S0167865512000505"
summary_source_locator: "https://www.sciencedirect.com/science/article/abs/pii/S0167865512000505"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Video Synchronization Based on Events Alignment

**Zotero:** [Zotero에서 열기](zotero://select/library/items/SEC4LAB6)

**출판처·연도:** Pattern Recognition Letters, 2012
**목록의 저자 표기:** Liu et al.
**공식 출처:** [https://doi.org/10.1016/j.patrec.2012.02.009](https://doi.org/10.1016/j.patrec.2012.02.009)

## 논문 내용 요약

**연구 질문:** Can event correspondences in two videos provide temporal synchronization when pointwise frame matching is ambiguous?

**방법과 평가:** Treat changes in feature-point kinematic status as events, score candidate cross-video event correspondences and reject low-scoring matches, then use recovered correspondences and a Hough transform to estimate synchronization parameters coarsely.

**SASL과의 관계:** Content-based post hoc video synchronization is relevant to aligning SASL camera streams, but this abstract does not establish camera exposure time or a metric timing accuracy.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://www.sciencedirect.com/science/article/abs/pii/S0167865512000505)

## 탐색 연결

motion event correspondence와 최적화를 이용해 서로 다른 frame rate에서 subframe align한다.

## 검토 상태

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
