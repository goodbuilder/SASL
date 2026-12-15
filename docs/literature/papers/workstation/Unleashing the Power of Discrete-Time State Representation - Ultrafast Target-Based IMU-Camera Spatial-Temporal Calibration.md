---
색상그룹: "워크스테이션"
paper_id: "WS-074"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2026
venue_year: "IEEE ICRA, 2026"
title: "Unleashing the Power of Discrete-Time State Representation: Ultrafast Target-Based IMU-Camera Spatial-Temporal Calibration"
doi: "10.1109/icra57385.2026.11696581"
source_url: "https://doi.org/10.1109/ICRA57385.2026.11696581"
summary_access_level: "publisher abstract and author repository"
summary_source_url: "https://ieeexplore.ieee.org/abstract/document/11696581"
summary_source_locator: "https://ieeexplore.ieee.org/abstract/document/11696581"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Unleashing the Power of Discrete-Time State Representation: Ultrafast Target-Based IMU-Camera Spatial-Temporal Calibration

**출판처·연도:** IEEE ICRA, 2026
**공식 출처:** [https://doi.org/10.1109/ICRA57385.2026.11696581](https://doi.org/10.1109/ICRA57385.2026.11696581)

## 논문 내용 요약

**연구 질문:** Can discrete-time state representation reduce the high computation cost of continuous-time, target-based IMU-camera spatiotemporal calibration while retaining temporal calibration capability?

**방법과 평가:** Proposes a target-based IMU-camera calibration method based on discrete-time state representation and addresses its weakness in estimating temporal offset. The abstract motivates efficiency at scale and links to an open-source implementation, but gives no empirical comparison metrics.

**SASL과의 관계:** Faster target-based camera-IMU spatial-temporal calibration is relevant to SASL calibration workflow, but the abstract alone does not establish actual speed or accuracy for SASL hardware.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/abstract/document/11696581)

## 탐색 연결

빠른 camera–IMU spatial-temporal calibration — 인접

## 검토 상태

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
