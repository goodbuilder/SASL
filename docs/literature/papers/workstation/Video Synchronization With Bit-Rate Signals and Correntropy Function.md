---
색상그룹: "워크스테이션"
paper_id: "WS-044"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2017
venue_year: "Sensors, 2017"
title: "Video Synchronization With Bit-Rate Signals and Correntropy Function"
doi: "10.3390/s17092021"
source_url: "https://doi.org/10.3390/s17092021"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.3390/s17092021"
summary_source_locator: "https://www.mdpi.com/1424-8220/17/9/2021"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Video Synchronization With Bit-Rate Signals and Correntropy Function

**출판처·연도:** Sensors, 2017
**공식 출처:** [https://doi.org/10.3390/s17092021](https://doi.org/10.3390/s17092021)

## 논문 내용 요약

**연구 질문:** 질문: 네트워크 영상의 variable bit-rate 신호만으로 시간 오프셋을 온라인 추정할 수 있는가?

**방법과 평가:** 영상 스트림의 순간 전송률을 단변량 시간 신호로 만들고 correntropy 기반 time-lag 분석과 창 처리로 정렬한다.

**확인된 결과:** MDPI 자료는 낮은 계산 복잡도로 온라인 적용에 적합한 방식을 설명하지만 초록에 구체 오차 수치는 없다.

**SASL과의 관계:** 스트림 기반 시간 정합은 SASL 영상 수신 파이프라인과 인접하지만 네트워크 전송 시각을 노출 시각으로 대신할 수는 없다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.3390/s17092021) — https://www.mdpi.com/1424-8220/17/9/2021

## 탐색 연결

bit-rate illumination signal로 카메라 동기화 — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
