---
색상그룹: "워크스테이션"
paper_id: "WS-056"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2013
venue_year: "Journal of the Institute of Image Electronics Engineers of Japan, 2013"
title: "Construction of Multi-View Synchronized Video Acquisition System Using Android Smartphones and Its Evaluation of Synchronization"
source_url: "https://www.jstage.jst.go.jp/article/iieej/42/3/42_384/_pdf/-char/ja"
summary_access_level: "publisher abstract"
summary_source_url: "https://www.jstage.jst.go.jp/article/iieej/42/3/42_384/_pdf/-char/ja"
summary_source_locator: "https://www.jstage.jst.go.jp/article/iieej/42/3/42_384/_pdf/-char/ja"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Construction of Multi-View Synchronized Video Acquisition System Using Android Smartphones and Its Evaluation of Synchronization

**출판처·연도:** Journal of the Institute of Image Electronics Engineers of Japan, 2013
**공식 출처:** [https://www.jstage.jst.go.jp/article/iieej/42/3/42_384/_pdf/-char/ja](https://www.jstage.jst.go.jp/article/iieej/42/3/42_384/_pdf/-char/ja)

## 논문 내용 요약

**연구 질문:** 질문: Android 스마트폰을 이용해 다중 시점 영상을 동시 수집하고 동기 상태를 평가할 수 있는가?

**방법과 평가:** 일본 영상전자학회 공식 원문 PDF가 다중 뷰 획득 시스템과 동기화 평가를 다룬다. 검색 결과에서는 NTP와 동시 촬영 제어가 확인되나 상세 실험 결과는 확인되지 않았다.

**확인된 결과:** 공식 페이지 정보는 연구 주제와 NTP 기반 구성은 뒷받침하지만 정량 결론은 확인하지 않았다.

**SASL과의 관계:** 스마트폰 영상 동기화는 SASL 다중카메라 기록과 비교될 수 있으나 사용 장치와 수집 API 차이를 반영해야 한다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://www.jstage.jst.go.jp/article/iieej/42/3/42_384/_pdf/-char/ja)

## 탐색 연결

NTP 시계 보정과 스마트폰 trigger delay — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
