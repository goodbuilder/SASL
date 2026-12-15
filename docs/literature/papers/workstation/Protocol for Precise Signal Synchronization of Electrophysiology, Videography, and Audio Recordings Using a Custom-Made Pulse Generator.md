---
색상그룹: "워크스테이션"
paper_id: "WS-058"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2023
venue_year: "STAR Protocols, 2023"
title: "Protocol for Precise Signal Synchronization of Electrophysiology, Videography, and Audio Recordings Using a Custom-Made Pulse Generator"
doi: "10.1016/j.xpro.2023.102306"
source_url: "https://doi.org/10.1016/j.xpro.2023.102306"
summary_access_level: "publisher full text"
summary_source_url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC10199308/"
summary_source_locator: "https://pmc.ncbi.nlm.nih.gov/articles/PMC10199308/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Protocol for Precise Signal Synchronization of Electrophysiology, Videography, and Audio Recordings Using a Custom-Made Pulse Generator

**출판처·연도:** STAR Protocols, 2023
**공식 출처:** [https://doi.org/10.1016/j.xpro.2023.102306](https://doi.org/10.1016/j.xpro.2023.102306)

## 논문 내용 요약

**연구 질문:** How can electrophysiology, two-camera video, and audio from separate devices be synchronized in a flexible low-cost experimental setup?

**방법과 평가:** Builds an Arduino/Teensy five-channel pulse generator that sends TTL pulses to recording devices; video stores frame IDs, per-exposure timestamps and TTL state. Post-processing aligns first pulse and normalizes each device’s session duration. Demonstrated with electrophysiology, audio, and two FLIR cameras.

**확인된 결과:** In a 10.5-minute test all 630 pulses were detected; electrophysiology/audio pulse intervals varied by less than ±0.1 ms. The paper warns the protocol may not meet sub-millisecond requirements and that camera clocks drift relative to the generator.

**SASL과의 관계:** TTL-based multimodal recording and per-exposure timestamps are relevant to SASL synchronization checks, but the neuroscience equipment and pulse-generator setup are different.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://pmc.ncbi.nlm.nih.gov/articles/PMC10199308/)

## 탐색 연결

장시간 camera·audio·biomedical clock drift 보정 — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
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
