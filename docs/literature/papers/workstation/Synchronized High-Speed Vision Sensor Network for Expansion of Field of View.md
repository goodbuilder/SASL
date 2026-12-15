---
색상그룹: "워크스테이션"
paper_id: "WS-050"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2018
venue_year: "Sensors, 2018"
title: "Synchronized High-Speed Vision Sensor Network for Expansion of Field of View"
doi: "10.3390/s18041276"
source_url: "https://doi.org/10.3390/s18041276"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.3390/s18041276"
summary_source_locator: "https://www.mdpi.com/1424-8220/18/4/1276"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Synchronized High-Speed Vision Sensor Network for Expansion of Field of View

**출판처·연도:** Sensors, 2018
**공식 출처:** [https://doi.org/10.3390/s18041276](https://doi.org/10.3390/s18041276)

## 논문 내용 요약

**연구 질문:** 질문: 네트워크형 500 fps 비전 센서 노드들을 동기화해 총 시야를 넓힐 수 있는가?

**방법과 평가:** Ethernet 연결 노드 간 PTP로 PC 시계를 정렬하고 로컬 시계에 따라 카메라 셔터를 제어했다. 4노드 장치로 구조물 변위 전파를 기록했다.

**확인된 결과:** 실험은 노드 간 셔터 트리거 편차가 최대 수십 μs라고 보고한다.

**SASL과의 관계:** PTP 기반 카메라 노드 동기화는 SASL 다중센서 설계와 비교할 수 있으나 해당 네트워크·카메라 성능을 직접 보장하지 않는다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.3390/s18041276) — https://www.mdpi.com/1424-8220/18/4/1276

## 탐색 연결

PTP 네트워크로 고속 카메라 shutter trigger를 맞춤 — 직접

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
