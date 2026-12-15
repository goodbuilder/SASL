---
색상그룹: "워크스테이션"
paper_id: "WS-021"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: AGFD3LK6
year: 2016
venue_year: "IEEE Transactions on Robotics, 2016"
title: "A General Approach to Spatiotemporal Calibration in Multisensor Systems"
author_hint: "Rehder et al."
doi: "10.1109/tro.2016.2529645"
source_url: "https://doi.org/10.1109/TRO.2016.2529645"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/document/7445934/"
summary_source_locator: "https://ieeexplore.ieee.org/document/7445934/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# A General Approach to Spatiotemporal Calibration in Multisensor Systems

**Zotero:** [Zotero에서 열기](zotero://select/library/items/AGFD3LK6)

**출판처·연도:** IEEE Transactions on Robotics, 2016
**목록의 저자 표기:** Rehder et al.
**공식 출처:** [https://doi.org/10.1109/TRO.2016.2529645](https://doi.org/10.1109/TRO.2016.2529645)

## 논문 내용 요약

**연구 질문:** Can spatial transformations and temporal offsets be jointly estimated for arbitrary multisensor combinations without assuming accurate initial calibration?

**방법과 평가:** A general continuous-time batch maximum-likelihood framework jointly estimates sensor extrinsics and timing offsets, demonstrated on camera–IMU and stereo-camera–laser-rangefinder pairs.

**확인된 결과:** IEEE reports higher repeatability and accuracy than the compared state of the art, with millimeter-level spatial displacement and time offsets below a fraction of the fastest sampling interval.

**SASL과의 관계:** Joint timing/extrinsic calibration is directly relevant to SASL multi-sensor alignment, though the paper’s experiments do not test SASL’s stereo/GNSS/IMU hardware.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/document/7445934/)

## 탐색 연결

camera–IMU 및 stereo camera–laser range finder의 spatial/temporal calibration.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
