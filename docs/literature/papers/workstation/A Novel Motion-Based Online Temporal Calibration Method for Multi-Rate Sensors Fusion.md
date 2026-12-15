---
색상그룹: "워크스테이션"
paper_id: "WS-016"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: RVBIIQNC
year: 2022
venue_year: "Information Fusion, 2022"
title: "A Novel Motion-Based Online Temporal Calibration Method for Multi-Rate Sensors Fusion"
author_hint: "Liu et al."
doi: "10.1016/j.inffus.2022.07.004"
source_url: "https://doi.org/10.1016/j.inffus.2022.07.004"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.inffus.2022.07.004"
summary_source_locator: "https://www.sciencedirect.com/science/article/pii/S1566253522000628"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# A Novel Motion-Based Online Temporal Calibration Method for Multi-Rate Sensors Fusion

**Zotero:** [Zotero에서 열기](zotero://select/library/items/RVBIIQNC)

**출판처·연도:** Information Fusion, 2022
**목록의 저자 표기:** Liu et al.
**공식 출처:** [https://doi.org/10.1016/j.inffus.2022.07.004](https://doi.org/10.1016/j.inffus.2022.07.004)

## 논문 내용 요약

**연구 질문:** 질문: 서로 다른 주기의 센서 스트림의 시간 오프셋을 움직이는 시스템에서 온라인 추정할 수 있는가?

**방법과 평가:** 고속 IMU를 기준으로 다중상태 제약 칼만 필터를 구성하고, 2D·3D 자가운동 제약으로 다른 센서의 시간·위치 상태를 추정한다.

**확인된 결과:** 실험 결과가 시간 오프셋과 변환을 온라인 추정하고 로봇 궤적 추정을 개선한다고 보고한다.

**SASL과의 관계:** 온라인 시간 보정은 SASL 센서 정합 문제에 개념상 관련된다. SASL의 관측 모델과 기동 조건에서 검증된 결과는 아니다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.inffus.2022.07.004) — https://www.sciencedirect.com/science/article/pii/S1566253522000628

## 탐색 연결

high-rate IMU를 기준으로 다른 sensor의 temporal offset을 online 추정한다.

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
