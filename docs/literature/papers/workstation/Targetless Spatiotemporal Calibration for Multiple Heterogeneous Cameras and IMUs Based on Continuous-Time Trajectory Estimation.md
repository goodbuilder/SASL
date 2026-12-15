---
색상그룹: "워크스테이션"
paper_id: "WS-073"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2023
venue_year: "IEEE Transactions on Instrumentation and Measurement, 2023"
title: "Targetless Spatiotemporal Calibration for Multiple Heterogeneous Cameras and IMUs Based on Continuous-Time Trajectory Estimation"
doi: "10.1109/tim.2023.3328688"
source_url: "https://doi.org/10.1109/TIM.2023.3328688"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/document/10301598/"
summary_source_locator: "https://ieeexplore.ieee.org/document/10301598/"
summary_coordinate_frames: "The abstract names a virtual central IMU used for optimization; exact axes and transform conventions are not stated there."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Targetless Spatiotemporal Calibration for Multiple Heterogeneous Cameras and IMUs Based on Continuous-Time Trajectory Estimation

**출판처·연도:** IEEE Transactions on Instrumentation and Measurement, 2023
**공식 출처:** [https://doi.org/10.1109/TIM.2023.3328688](https://doi.org/10.1109/TIM.2023.3328688)

## 논문 내용 요약

**연구 질문:** Can multiple heterogeneous cameras and IMUs, including global- and rolling-shutter cameras, be calibrated in space and time without targets or overlapping fields of view?

**방법과 평가:** A continuous-time preintegration initialization estimates initial parameters, followed by batch optimization with a virtual central IMU to jointly refine spatiotemporal parameters and camera intrinsics. Simulation and real-world experiments quantify performance.

**확인된 결과:** IEEE reports accurate, consistent calibration and intrinsic refinement, outperforming compared state-of-the-art methods.

**SASL과의 관계:** Targetless camera/IMU spatiotemporal calibration is directly relevant to SASL, especially if camera fields do not overlap. The study’s multi-IMU rig and camera models are not SASL measurements.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/document/10301598/)

## 탐색 연결

rolling/global shutter camera와 여러 IMU의 joint calibration — 인접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
