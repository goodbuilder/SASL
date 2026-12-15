---
색상그룹: "워크스테이션"
paper_id: "WS-064"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2025
venue_year: "Journal of Sensor and Actuator Networks, 2025"
title: "Practical Aspects of Cross-Vendor TSN Time Synchronization Using IEEE 802.1AS"
doi: "10.3390/jsan14040067"
source_url: "https://doi.org/10.3390/jsan14040067"
summary_access_level: "publisher abstract and full text"
summary_source_url: "https://www.mdpi.com/2224-2708/14/4/67"
summary_source_locator: "https://www.mdpi.com/2224-2708/14/4/67"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Practical Aspects of Cross-Vendor TSN Time Synchronization Using IEEE 802.1AS

**출판처·연도:** Journal of Sensor and Actuator Networks, 2025
**공식 출처:** [https://doi.org/10.3390/jsan14040067](https://doi.org/10.3390/jsan14040067)

## 논문 내용 요약

**연구 질문:** What implementation and standards issues affect IEEE 802.1AS/gPTP synchronization interoperability across vendors in time-sensitive networks?

**방법과 평가:** Reports three findings from multi-vendor TSN plugfests and analyzes standard interpretations, system parameters, and clock-synchronization behavior using vendor equipment.

**확인된 결과:** The paper reports that differing standard interpretations and inconsistent parameter settings caused undesirable whole-system behavior; it recommends consistent system engineering and industry-specific TSN profiles.

**SASL과의 관계:** Cross-vendor time-sync interoperability provides background for SASL network clock design, but industrial TSN behavior does not validate camera exposure synchronization.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/2224-2708/14/4/67)

## 탐색 연결

multi-vendor gPTP interoperability와 clock behavior — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
