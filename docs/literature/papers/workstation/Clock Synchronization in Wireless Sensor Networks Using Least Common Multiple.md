---
색상그룹: "워크스테이션"
paper_id: "WS-066"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2017
venue_year: "AEU – International Journal of Electronics and Communications, 2017"
title: "Clock Synchronization in Wireless Sensor Networks Using Least Common Multiple"
doi: "10.1016/j.aeue.2017.10.014"
source_url: "https://doi.org/10.1016/j.aeue.2017.10.014"
summary_access_level: "publisher abstract"
summary_source_url: "https://www.sciencedirect.com/science/article/abs/pii/S1434841117314991"
summary_source_locator: "https://www.sciencedirect.com/science/article/abs/pii/S1434841117314991"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Clock Synchronization in Wireless Sensor Networks Using Least Common Multiple

**출판처·연도:** AEU – International Journal of Electronics and Communications, 2017
**공식 출처:** [https://doi.org/10.1016/j.aeue.2017.10.014](https://doi.org/10.1016/j.aeue.2017.10.014)

## 논문 내용 요약

**연구 질문:** Can wireless sensor nodes eliminate clock offset and skew using a synchronization time derived from their clock periods?

**방법과 평가:** The CSLCM method groups nodes into clusters and uses the least common multiple of their clock time periods to reach a network synchronization time; simulation compares it with pairwise-message ATSP.

**확인된 결과:** The publisher abstract reports better simulated accuracy, communication overhead, and computation overhead than ATSP.

**SASL과의 관계:** The clock-offset/skew model is generally relevant to distributed SASL sensors, but the paper is simulation-based WSN work rather than camera-capture validation.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://www.sciencedirect.com/science/article/abs/pii/S1434841117314991)

## 탐색 연결

node clock offset·skew consensus 방식 — 인접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
