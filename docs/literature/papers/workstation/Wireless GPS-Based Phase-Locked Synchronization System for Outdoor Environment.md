---
색상그룹: "워크스테이션"
paper_id: "WS-057"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2012
venue_year: "Journal of Biomechanics, 2012"
title: "Wireless GPS-Based Phase-Locked Synchronization System for Outdoor Environment"
doi: "10.1016/j.jbiomech.2011.09.014"
source_url: "https://doi.org/10.1016/j.jbiomech.2011.09.014"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.jbiomech.2011.09.014"
summary_source_locator: "https://www.sciencedirect.com/science/article/abs/pii/S0021929011006130"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Wireless GPS-Based Phase-Locked Synchronization System for Outdoor Environment

**출판처·연도:** Journal of Biomechanics, 2012
**공식 출처:** [https://doi.org/10.1016/j.jbiomech.2011.09.014](https://doi.org/10.1016/j.jbiomech.2011.09.014)

## 논문 내용 요약

**연구 질문:** 질문: 야외에서 움직이거나 내장된 장치 여러 종류를 무선으로 동기화할 수 있는가?

**방법과 평가:** GPS 수신기를 시각 기준으로 삼고 각 장치에 무선 송신기와 마이크로컨트롤러를 구성하는 phase-locked 동기화 시스템을 제시한다.

**확인된 결과:** 출판사 초록은 시스템의 야외 동기화 목적과 구성요소를 설명하지만 구체 성능 수치는 접근한 요약에 없다.

**SASL과의 관계:** GPS 공통 시각을 이용한 다장치 정합은 SASL 로그 동기화와 주제상 관련되지만 장치별 입력 지연과 실제 오차는 별도 검증이 필요하다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.jbiomech.2011.09.014) — https://www.sciencedirect.com/science/article/abs/pii/S0021929011006130

## 탐색 연결

GPS PPS 기반 무선 카메라 trigger 동기화 — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Cross-track - Candidate error pathways|Cross-track — Error pathways to compare (unranked)]]
- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
