---
색상그룹: "워크스테이션"
paper_id: "WS-075"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2022
venue_year: "IEEE CCDC, 2022"
title: "Spatiotemporal LiDAR-IMU-Camera Calibration: A Targetless and IMU-Centric Approach Based on Continuous-Time Batch Optimization"
doi: "10.1109/ccdc55256.2022.10034283"
source_url: "https://doi.org/10.1109/CCDC55256.2022.10034283"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/document/10034283/"
summary_source_locator: "https://ieeexplore.ieee.org/document/10034283/"
summary_coordinate_frames: "Extrinsic transforms are parameterized relative to the IMU for LiDAR and camera; axes and sign conventions are not stated in the abstract."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Spatiotemporal LiDAR-IMU-Camera Calibration: A Targetless and IMU-Centric Approach Based on Continuous-Time Batch Optimization

**출판처·연도:** IEEE CCDC, 2022
**공식 출처:** [https://doi.org/10.1109/CCDC55256.2022.10034283](https://doi.org/10.1109/CCDC55256.2022.10034283)

## 논문 내용 요약

**연구 질문:** Can LiDAR, IMU, and camera extrinsics and timing be calibrated without artificial targets using a common IMU-centric continuous-time approach?

**방법과 평가:** A two-stage method initializes IMU-LiDAR and IMU-camera rotation/time offsets with correlation and hand-eye calibration, then jointly estimates IMU-LiDAR extrinsics and IMU trajectory via continuous-time batch optimization; the optimized trajectory supports IMU-camera calibration. Public and self-recorded data are compared with state-of-the-art methods.

**SASL과의 관계:** Targetless LiDAR/IMU/camera calibration is relevant to SASL multimodal geometry and timing. No direct SASL platform results are reported in the abstract.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/document/10034283/)

## 탐색 연결

camera/LiDAR/IMU time offset와 extrinsic calibration — 인접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
