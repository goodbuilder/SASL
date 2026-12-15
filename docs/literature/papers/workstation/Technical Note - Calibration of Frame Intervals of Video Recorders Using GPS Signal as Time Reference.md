---
색상그룹: "워크스테이션"
paper_id: "WS-099"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2021
venue_year: "Forensic Science International: Reports, 2021"
title: "Technical Note: Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference"
doi: "10.1016/j.fsir.2021.100225"
source_url: "https://doi.org/10.1016/j.fsir.2021.100225"
summary_access_level: "publisher abstract"
summary_source_url: "https://www.sciencedirect.com/science/article/pii/S2665910721000566"
summary_source_locator: "ScienceDirect publisher abstract and highlights."
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Technical Note: Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference

**출판처·연도:** Forensic Science International: Reports, 2021
**공식 출처:** [https://doi.org/10.1016/j.fsir.2021.100225](https://doi.org/10.1016/j.fsir.2021.100225)

## 논문 내용 요약

**연구 질문:** 영상기록기의 실제 프레임 간격과 프레임 건너뜀·롤링셔터 특성을 GPS 시각 기준으로 프레임 단위 측정할 수 있는가?

**방법과 평가:** GPS 신호를 기준으로 LED 패널 SEXTA를 구동해 CCD/CMOS, 글로벌/롤링셔터 기록기의 프레임 간격을 측정했다. DSLR과 기존 시험된 대시보드 카메라로 방법을 검증했다.

**확인된 결과:** 방법은 프레임 간격을 2 ms 시간 해상도로 직접 측정하고, 기록 데이터에서 프레임 누락, 노출 시간 및 CMOS 롤링셔터 방향·속도 같은 특성을 드러낼 수 있다고 보고한다.

**SASL과의 관계:** 영상 프레임과 GPS 기반 시간 기준을 검증하는 절차로 카메라 시간 계약 점검에 참고 가능하다. 프레임 간격 교정 자체가 IMU·비행 텔레메트리 동기화나 SASL 시간 정확도를 입증하지는 않는다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://www.sciencedirect.com/science/article/pii/S2665910721000566) — ScienceDirect publisher abstract and highlights.

## 탐색 연결

frame interval·frame skipping·rolling shutter 측정 — 직접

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
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
