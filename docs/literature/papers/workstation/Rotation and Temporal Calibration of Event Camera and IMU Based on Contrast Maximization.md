---
색상그룹: "워크스테이션"
paper_id: "WS-072"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2025
venue_year: "IEEE Transactions on Instrumentation and Measurement, 2025"
title: "Rotation and Temporal Calibration of Event Camera and IMU Based on Contrast Maximization"
doi: "10.1109/tim.2025.3568945"
source_url: "https://doi.org/10.1109/TIM.2025.3568945"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/document/11002642/"
summary_source_locator: "https://ieeexplore.ieee.org/document/11002642/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Rotation and Temporal Calibration of Event Camera and IMU Based on Contrast Maximization

**출판처·연도:** IEEE Transactions on Instrumentation and Measurement, 2025
**공식 출처:** [https://doi.org/10.1109/TIM.2025.3568945](https://doi.org/10.1109/TIM.2025.3568945)

## 논문 내용 요약

**연구 질문:** Can raw asynchronous event streams support targetless estimation of event-camera/IMU rotational extrinsics and temporal offset without manual initialization?

**방법과 평가:** Uses contrast maximization and a sliding window to estimate event-camera angular velocity, then jointly minimizes continuous-time event-camera and IMU-gyroscope rotational factors. Evaluated on public and self-collected datasets.

**확인된 결과:** IEEE reports calibration accuracy comparable to state-of-the-art target-based methods and releases code and collected data.

**SASL과의 관계:** Camera-IMU temporal/extrinsic calibration is relevant to SASL sensor alignment, but event-camera measurement models differ from SASL frame cameras.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/document/11002642/)

## 탐색 연결

event-camera/IMU의 temporal calibration — 인접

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
