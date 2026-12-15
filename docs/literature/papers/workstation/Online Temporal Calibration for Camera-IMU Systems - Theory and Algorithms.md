---
색상그룹: "워크스테이션"
paper_id: "WS-018"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: 7GZMD3P2
year: 2014
venue_year: "The International Journal of Robotics Research, 2014"
title: "Online Temporal Calibration for Camera-IMU Systems: Theory and Algorithms"
author_hint: "Li & Mourikis"
doi: "10.1177/0278364913515286"
source_url: "https://doi.org/10.1177/0278364913515286"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1177/0278364913515286"
summary_source_locator: "https://journals.sagepub.com/doi/pdf/10.1177/0278364913515286"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
  - graph-overview
---
# Online Temporal Calibration for Camera-IMU Systems: Theory and Algorithms

**Zotero:** [Zotero에서 열기](zotero://select/library/items/7GZMD3P2)

**출판처·연도:** The International Journal of Robotics Research, 2014
**목록의 저자 표기:** Li & Mourikis
**공식 출처:** [https://doi.org/10.1177/0278364913515286](https://doi.org/10.1177/0278364913515286)

## 논문 내용 요약

**연구 질문:** 질문: 온라인 카메라-IMU 시간 오프셋 추정은 언제 관측 가능하며 얼마나 안정적인가?

**방법과 평가:** 오프셋을 추가 상태로 함께 추정하는 방법을 SLAM/VIO 등에 적용하고, 식별 가능성의 퇴화 운동 조건을 분석했다. 시뮬레이션·실험으로 검증했다.

**확인된 결과:** 초록은 소수의 퇴화 운동을 제외하고 오프셋이 국소 식별 가능하며 일정·변동 오프셋에서도 일관된 추정을 보였다고 보고한다.

**SASL과의 관계:** 기동에 따른 시간 오프셋 관측 가능성은 SASL 캘리브레이션 설계에 참고될 수 있으나 SASL 운항 조건에서 확인된 것은 아니다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1177/0278364913515286) — https://journals.sagepub.com/doi/pdf/10.1177/0278364913515286

## 탐색 연결

offset의 식별 가능성과 degenerate motion 조건을 분석하고 constant/time-varying offset을 평가한다.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
