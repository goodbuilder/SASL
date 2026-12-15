---
색상그룹: "워크스테이션"
paper_id: "WS-011"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: K8WICMXJ
year: 2011
venue_year: "Image and Vision Computing, 2011"
title: "Cost-Effective Solution to Synchronised Audio-Visual Data Capture Using Multiple Sensors"
author_hint: "Lichtenauer et al."
doi: "10.1016/j.imavis.2011.07.004"
source_url: "https://doi.org/10.1016/j.imavis.2011.07.004"
summary_access_level: "author institutional repository abstract"
summary_source_url: "https://research.utwente.nl/en/publications/cost-effective-solution-to-synchronised-audio-visual-data-capture/"
summary_source_locator: "https://research.utwente.nl/en/publications/cost-effective-solution-to-synchronised-audio-visual-data-capture/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Cost-Effective Solution to Synchronised Audio-Visual Data Capture Using Multiple Sensors

**Zotero:** [Zotero에서 열기](zotero://select/library/items/K8WICMXJ)

**출판처·연도:** Image and Vision Computing, 2011
**목록의 저자 표기:** Lichtenauer et al.
**공식 출처:** [https://doi.org/10.1016/j.imavis.2011.07.004](https://doi.org/10.1016/j.imavis.2011.07.004)

## 논문 내용 요약

**연구 질문:** How can a low-cost consumer-PC setup synchronize high-bandwidth capture from multiple asynchronous cameras, audio devices, and other sensors?

**방법과 평가:** A multichannel audio interface records trigger/timestamp signals centrally. For devices without external triggers, the capture computer emits periodic serial-port timestamp signals, which also synchronize asynchronous audio interfaces. The authors demonstrate an implementation capacity test.

**확인된 결과:** The institutional abstract reports capture of at least 14 cameras at 1024×1024, 59.1 Hz video plus eight channels of 24-bit 96 kHz audio using a consumer PC.

**SASL과의 관계:** The centralized timing and capture architecture is relevant to SASL recording and synchronization. Its host/audio-card timing behavior is not a measurement of SASL camera exposure timing.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://research.utwente.nl/en/publications/cost-effective-solution-to-synchronised-audio-visual-data-capture/)

## 탐색 연결

독립 clock의 offset/rate, trigger signal, timestamp 출처를 다중채널 audio interface로 기록하는 acquisition 설계.

## 검토 상태

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
