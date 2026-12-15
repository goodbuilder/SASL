---
색상그룹: "워크스테이션"
paper_id: "WS-062"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2014
venue_year: "IEEE Communications Letters, 2014"
title: "Mitigation of Asymmetric Link Delays in IEEE 1588 Clock Synchronization Systems"
doi: "10.1109/lcomm.2014.012214.132540"
source_url: "https://doi.org/10.1109/LCOMM.2014.012214.132540"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/document/6784558/"
summary_source_locator: "https://ieeexplore.ieee.org/document/6784558/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Mitigation of Asymmetric Link Delays in IEEE 1588 Clock Synchronization Systems

**출판처·연도:** IEEE Communications Letters, 2014
**공식 출처:** [https://doi.org/10.1109/LCOMM.2014.012214.132540](https://doi.org/10.1109/LCOMM.2014.012214.132540)

## 논문 내용 요약

**연구 질문:** How can asymmetric network-link delay be estimated and compensated in software-timestamped IEEE 1588 PTP synchronization?

**방법과 평가:** Analyzes PTP asymmetry mitigation and proposes a timestamp-correction compensation scheme. Measurements use WLAN synchronization hardware; the scheme adds no PTP messages and requires no PTP protocol changes.

**확인된 결과:** IEEE abstract reports that the method can almost mitigate link asymmetry in the measured setup.

**SASL과의 관계:** Network-delay asymmetry matters when comparing host/device timestamps in SASL. The result concerns PTP software timestamps, not camera exposure timing.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/document/6784558/)

## 탐색 연결

network timestamp asymmetry 보정 — 인접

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
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
