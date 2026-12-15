---
색상그룹: "워크스테이션"
paper_id: "WS-081"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_doi
year: 2026
venue_year: "Measurement, 2026"
title: "Lightweight Standalone Temporal Calibration for Visual-Inertial Odometry on Resource-Constrained Embedded Systems"
source_url: "https://www.sciencedirect.com/science/article/pii/S0263224126024875"
summary_access_level: "publisher article preview and indexed full-text excerpts"
summary_source_url: "https://www.sciencedirect.com/science/article/pii/S0263224126024875"
summary_source_locator: "https://www.sciencedirect.com/science/article/pii/S0263224126024875"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Lightweight Standalone Temporal Calibration for Visual-Inertial Odometry on Resource-Constrained Embedded Systems

**출판처·연도:** Measurement, 2026
**공식 출처:** [https://www.sciencedirect.com/science/article/pii/S0263224126024875](https://www.sciencedirect.com/science/article/pii/S0263224126024875)

## 논문 내용 요약

**연구 질문:** Can camera–IMU temporal offset be estimated by a standalone low-cost module without depending on an initialized VIO back-end?

**방법과 평가:** Derives a closed-form scalar temporal-offset estimator, adds a data-driven zero-velocity guard, sliding-window median filter, and hover fallback. Validated on all 11 EuRoC MAV sequences and compared computationally with six prior methods.

**확인된 결과:** ScienceDirect excerpts report 0.25–0.81 ms mean absolute error on EuRoC, competitive with full VIO back-ends; hover fallback was tested for up to 120 seconds.

**SASL과의 관계:** A standalone camera–IMU time calibrator is directly relevant to SASL calibration and embedded operation, though the paper’s EuRoC results are not SASL-system validation.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.sciencedirect.com/science/article/pii/S0263224126024875)

## 탐색 연결

embedded VIO용 closed-form camera–IMU time offset — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
