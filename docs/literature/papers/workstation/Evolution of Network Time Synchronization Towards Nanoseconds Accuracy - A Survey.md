---
색상그룹: "워크스테이션"
paper_id: "WS-061"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2022
venue_year: "Computer Communications, 2022"
title: "Evolution of Network Time Synchronization Towards Nanoseconds Accuracy: A Survey"
doi: "10.1016/j.comcom.2022.04.023"
source_url: "https://doi.org/10.1016/j.comcom.2022.04.023"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.comcom.2022.04.023"
summary_source_locator: "https://www.sciencedirect.com/science/article/pii/S0140366422001359"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Evolution of Network Time Synchronization Towards Nanoseconds Accuracy: A Survey

**출판처·연도:** Computer Communications, 2022
**공식 출처:** [https://doi.org/10.1016/j.comcom.2022.04.023](https://doi.org/10.1016/j.comcom.2022.04.023)

## 논문 내용 요약

**연구 질문:** 질문: 네트워크 시간 동기화가 마이크로초·나노초 정확도를 향해 어떻게 발전했는가?

**방법과 평가:** GPS/NTP/PTP와 최근 기법을 검토하고, 호스트 시계를 바꾸는지 여부에 따라 분류한다.

**확인된 결과:** 저자는 유선 네트워크의 일부 기법이 마이크로초·나노초 수준을 달성한다고 초록에서 요약한다.

**SASL과의 관계:** 네트워크 시각 동기화 배경은 SASL 수신 파이프라인 검토에 관련되지만 카메라 노출 정확도와 동일한 지표가 아니다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.comcom.2022.04.023) — https://www.sciencedirect.com/science/article/pii/S0140366422001359

## 탐색 연결

network delay·clock drift·PTP/NTP 방법 분류 — 인접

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
