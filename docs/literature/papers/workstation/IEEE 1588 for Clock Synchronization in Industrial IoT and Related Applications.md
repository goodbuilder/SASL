---
색상그룹: "워크스테이션"
paper_id: "WS-063"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2020
venue_year: "IEEE Access, 2020"
title: "IEEE 1588 for Clock Synchronization in Industrial IoT and Related Applications"
doi: "10.1109/access.2020.3013669"
source_url: "https://doi.org/10.1109/ACCESS.2020.3013669"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/document/9154372/"
summary_source_locator: "https://ieeexplore.ieee.org/document/9154372/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# IEEE 1588 for Clock Synchronization in Industrial IoT and Related Applications

**출판처·연도:** IEEE Access, 2020
**공식 출처:** [https://doi.org/10.1109/ACCESS.2020.3013669](https://doi.org/10.1109/ACCESS.2020.3013669)

## 논문 내용 요약

**연구 질문:** What technologies, protocol components, error sources and improvement methods determine IEEE 1588/PTP clock synchronization performance in industrial IoT?

**방법과 평가:** Reviews PTP operation, clock-network components, synchronization techniques, error sources and enhancement strategies, and establishes a testbench using commercial devices and development boards under multiple configurations.

**확인된 결과:** The review identifies PTP as a suitable robust clock-synchronization approach while noting remaining challenges and future improvements; its abstract gives no single accuracy value.

**SASL과의 관계:** PTP deployment and error budgeting are relevant to SASL host/network timing, but network clock synchronization is not evidence of camera exposure synchronization.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/document/9154372/)

## 탐색 연결

PTP implementation과 synchronization error 요인 review — 인접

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
