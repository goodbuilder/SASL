---
색상그룹: "워크스테이션"
paper_id: "WS-079"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2022
venue_year: "IEEE/RSJ IROS, 2022"
title: "Robust Real-Time LiDAR-Inertial Initialization"
doi: "10.1109/iros47612.2022.9982225"
source_url: "https://doi.org/10.1109/IROS47612.2022.9982225"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/document/9982225/"
summary_source_locator: "https://ieeexplore.ieee.org/document/9982225/"
summary_coordinate_frames: "The abstract estimates a LiDAR–IMU extrinsic and gravity vector; it does not state axis conventions."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Robust Real-Time LiDAR-Inertial Initialization

**출판처·연도:** IEEE/RSJ IROS, 2022
**공식 출처:** [https://doi.org/10.1109/IROS47612.2022.9982225](https://doi.org/10.1109/IROS47612.2022.9982225)

## 논문 내용 요약

**연구 질문:** Can LiDAR-inertial odometry automatically initialize temporal offset, LiDAR–IMU extrinsics, gravity, and IMU bias when their prior values are unavailable?

**방법과 평가:** LI-Init aligns states from LiDAR measurements with IMU estimates, detects excitation level automatically, and estimates time offset, extrinsics, gravity vector, and IMU bias online. Tested with multiple LiDAR types and LiDAR–inertial combinations; integrated into FAST-LIO2.

**확인된 결과:** IEEE reports robustness, adaptability, and efficiency across different sensor combinations; the abstract gives no numeric error.

**SASL과의 관계:** LiDAR/IMU timing and extrinsic initialization are relevant to SASL multi-sensor calibration where LiDAR is used, but camera/GNSS and SASL frame outputs are not assessed.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/document/9982225/)

## 탐색 연결

LiDAR–IMU time offset의 online calibration — 인접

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
