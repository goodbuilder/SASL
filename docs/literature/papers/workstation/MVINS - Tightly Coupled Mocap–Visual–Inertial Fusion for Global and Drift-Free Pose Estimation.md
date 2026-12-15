---
색상그룹: "워크스테이션"
paper_id: "WS-078"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2024
venue_year: "IEEE Internet of Things Journal, 2024"
title: "MVINS: Tightly Coupled Mocap–Visual–Inertial Fusion for Global and Drift-Free Pose Estimation"
doi: "10.1109/jiot.2024.3367417"
source_url: "https://doi.org/10.1109/JIOT.2024.3367417"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/abstract/document/10440136"
summary_source_locator: "https://ieeexplore.ieee.org/abstract/document/10440136"
summary_coordinate_frames: "The abstract explicitly says measurements are fused in a unified global frame; it does not state axis or origin conventions."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# MVINS: Tightly Coupled Mocap–Visual–Inertial Fusion for Global and Drift-Free Pose Estimation

**출판처·연도:** IEEE Internet of Things Journal, 2024
**공식 출처:** [https://doi.org/10.1109/JIOT.2024.3367417](https://doi.org/10.1109/JIOT.2024.3367417)

## 논문 내용 요약

**연구 질문:** Can markerless motion capture provide a global reference for tightly coupled visual-inertial pose estimation and reduce VINS drift?

**방법과 평가:** Introduces coarse-to-fine initialization linking IMU and Mocap, then fuses Mocap, visual, and inertial factors in a global-frame factor graph. Online spatiotemporal calibration estimates IMU–Mocap extrinsics and time offset; evaluated in real experiments and on EuRoC.

**확인된 결과:** IEEE reports translation-accuracy improvements of 81% over VINS-Fusion, 42% over ORB-SLAM3, and 33% over GVIS; rotation improvements of 58%, 33%, and 72%, respectively.

**SASL과의 관계:** The global-reference visual-inertial calibration problem is relevant to SASL navigation, but Mocap is a laboratory sensor and the reported AR-glasses results do not establish outdoor GNSS performance.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/abstract/document/10440136)

## 탐색 연결

online IMU–mocap spatiotemporal calibration — 인접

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
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
