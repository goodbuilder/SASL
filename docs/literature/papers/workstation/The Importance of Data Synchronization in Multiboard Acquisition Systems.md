---
색상그룹: "워크스테이션"
paper_id: "WS-059"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2020
venue_year: "IEEE MELECON, 2020"
title: "The Importance of Data Synchronization in Multiboard Acquisition Systems"
doi: "10.1109/melecon48756.2020.9140622"
source_url: "https://doi.org/10.1109/MELECON48756.2020.9140622"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1109/MELECON48756.2020.9140622"
summary_source_locator: "https://ieeexplore.ieee.org/document/9140622/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# The Importance of Data Synchronization in Multiboard Acquisition Systems

**출판처·연도:** IEEE MELECON, 2020
**공식 출처:** [https://doi.org/10.1109/MELECON48756.2020.9140622](https://doi.org/10.1109/MELECON48756.2020.9140622)

## 논문 내용 요약

**연구 질문:** 질문: 다중 보드 생체 계측에서 동기화 메시지 수신 지연이 전체 성능에 미치는 영향은 무엇인가?

**방법과 평가:** star-topology 네트워크의 중앙 시간 조정 노드에서 수신기 동기화 알고리즘을 실험하고 메시지 처리 지연 영향을 평가했다.

**확인된 결과:** IEEE 초록은 수신 지연을 줄이는 전략이 전체 시스템 성능과 계측 유효성에 유의한 영향을 준다고 보고한다.

**SASL과의 관계:** 다중 보드 시간 정합은 SASL 수신·기록 지연 분석과 비교될 수 있지만 생체 계측 구성의 수치는 SASL에 그대로 적용되지 않는다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1109/MELECON48756.2020.9140622) — https://ieeexplore.ieee.org/document/9140622/

## 탐색 연결

distributed acquisition message latency와 sync 성능 — 인접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
