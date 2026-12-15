---
색상그룹: "워크스테이션"
paper_id: "WS-017"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: WU6XB7VZ
year: 2013
venue_year: "ICRA, 2013"
title: "3-D Motion Estimation and Online Temporal Calibration for Camera-IMU Systems"
author_hint: "Li & Mourikis"
doi: "10.1109/icra.2013.6631398"
source_url: "https://doi.org/10.1109/ICRA.2013.6631398"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1109/ICRA.2013.6631398"
summary_source_locator: "https://ieeexplore.ieee.org/document/6631398/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# 3-D Motion Estimation and Online Temporal Calibration for Camera-IMU Systems

**Zotero:** [Zotero에서 열기](zotero://select/library/items/WU6XB7VZ)

**출판처·연도:** ICRA, 2013
**목록의 저자 표기:** Li & Mourikis
**공식 출처:** [https://doi.org/10.1109/ICRA.2013.6631398](https://doi.org/10.1109/ICRA.2013.6631398)

## 논문 내용 요약

**연구 질문:** 질문: 카메라-IMU 시간 오프셋을 EKF 기반 상태 추정과 동시에 온라인으로 보정할 수 있는가?

**방법과 평가:** 시간 오프셋을 EKF 상태에 추가해 IMU 자세와 카메라-IMU 변환 등과 함께 추정하고 시뮬레이션 및 실제 실험으로 평가했다.

**확인된 결과:** 초록은 일정·변동 오프셋 조건에서 고정밀·일관된 추정을 보고한다.

**SASL과의 관계:** 카메라-IMU 정합은 SASL 융합과 주제상 관련되나 플랫폼과 측정 체인이 달라 성능 전이는 확인되지 않았다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1109/ICRA.2013.6631398) — https://ieeexplore.ieee.org/document/6631398/

## 탐색 연결

camera–IMU time offset을 EKF state에서 pose/extrinsic과 함께 online 추정한다.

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
