---
색상그룹: "워크스테이션"
paper_id: "WS-008"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: 9QQSQJQ3
year: 2020
venue_year: "IEEE TIM, 2020"
title: "Online Temporal Calibration Based on Modified Projection Model for Visual-Inertial Odometry"
author_hint: "Liu & Meng"
doi: "10.1109/tim.2019.2951863"
source_url: "https://doi.org/10.1109/TIM.2019.2951863"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1109/TIM.2019.2951863"
summary_source_locator: "https://ieeexplore.ieee.org/document/8892743/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Online Temporal Calibration Based on Modified Projection Model for Visual-Inertial Odometry

**Zotero:** [Zotero에서 열기](zotero://select/library/items/9QQSQJQ3)

**출판처·연도:** IEEE TIM, 2020
**목록의 저자 표기:** Liu & Meng
**공식 출처:** [https://doi.org/10.1109/TIM.2019.2951863](https://doi.org/10.1109/TIM.2019.2951863)

## 논문 내용 요약

**연구 질문:** 질문: EKF 기반 VIO에서 카메라-IMU 시간 오프셋을 온라인 보정할 수 있는가?

**방법과 평가:** 수정 투영 모델을 사용하고 오프셋을 EKF 상태로 포함했으며, 시간 오프셋에 맞춘 가상 특징 관측을 구성했다. 기존 오프라인 도구와 비교 실험했다.

**확인된 결과:** 초록은 오프셋이 빠르고 정확히 보정되고 VIO 성능이 개선됐다고 보고한다.

**SASL과의 관계:** 카메라-IMU 시간 정합은 SASL 센서 융합과 주제상 인접하다. SASL의 타임스탬프 경로에 대한 검증은 아니다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1109/TIM.2019.2951863) — https://ieeexplore.ieee.org/document/8892743/

## 탐색 연결

EKF state에 camera–IMU time offset을 포함하는 online calibration.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
