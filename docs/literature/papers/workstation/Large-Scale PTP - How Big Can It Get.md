---
색상그룹: "워크스테이션"
paper_id: "WS-067"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2017
venue_year: "SMPTE Motion Imaging Journal, 2017"
title: "Large-Scale PTP: How Big Can It Get?"
doi: "10.5594/jmi.2017.2681818"
source_url: "https://doi.org/10.5594/JMI.2017.2681818"
summary_access_level: "official publisher abstract"
summary_source_url: "https://journal.smpte.org/periodicals/SMPTE%20Motion%20Imaging%20Journal/126/4/23/"
summary_source_locator: "https://journal.smpte.org/periodicals/SMPTE%20Motion%20Imaging%20Journal/126/4/23/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Large-Scale PTP: How Big Can It Get?

**출판처·연도:** SMPTE Motion Imaging Journal, 2017
**공식 출처:** [https://doi.org/10.5594/JMI.2017.2681818](https://doi.org/10.5594/JMI.2017.2681818)

## 논문 내용 요약

**연구 질문:** Can commercial PTP implementations scale to synchronization networks with more than one thousand slave clocks in broadcast facilities?

**방법과 평가:** Tests PTP with over 1,000 slave clocks, comparing boundary- and transparent-clock network modes, end-to-end and peer-delay mechanisms, and different synchronization/delay-request message intervals.

**확인된 결과:** The SMPTE publisher page reports real-world scaling tests and discusses best practices for large COTS PTP deployments; no single accuracy value is stated in the abstract.

**SASL과의 관계:** Large-scale PTP deployment informs network clock architecture for SASL, but broadcast plants and camera exposure timing are different measurement contexts.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://journal.smpte.org/periodicals/SMPTE%20Motion%20Imaging%20Journal/126/4/23/)

## 탐색 연결

1000개 이상 media-network clock의 PTP scaling — 인접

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
