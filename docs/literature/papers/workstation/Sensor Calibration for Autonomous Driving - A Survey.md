---
색상그룹: "워크스테이션"
paper_id: "WS-070"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_doi
year: 2026
venue_year: "Measurement, 2026"
title: "Sensor Calibration for Autonomous Driving: A Survey"
source_url: "https://www.sciencedirect.com/science/article/pii/S0263224126022013"
summary_access_level: "publisher abstract and selected full text"
summary_source_url: "https://www.sciencedirect.com/science/article/pii/S0263224126022013"
summary_source_locator: "https://www.sciencedirect.com/science/article/pii/S0263224126022013"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Sensor Calibration for Autonomous Driving: A Survey

**출판처·연도:** Measurement, 2026
**공식 출처:** [https://www.sciencedirect.com/science/article/pii/S0263224126022013](https://www.sciencedirect.com/science/article/pii/S0263224126022013)

## 논문 내용 요약

**연구 질문:** How have multi-sensor calibration approaches for autonomous driving evolved across geometric, learning-based, cooperative V2X, and online state-estimation methods?

**방법과 평가:** Systematically surveys more than 180 studies and compares calibration methods across target-based/targetless geometry, learning/semantic methods, V2X alignment, and recursive or nonlinear online estimation. It reviews datasets and robustness under degraded conditions.

**SASL과의 관계:** The survey’s camera/LiDAR/IMU spatiotemporal-calibration taxonomy is relevant to SASL multi-sensor design, but its quantitative comparisons concern autonomous-driving literature, not SASL validation.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.sciencedirect.com/science/article/pii/S0263224126022013)

## 탐색 연결

camera·LiDAR·IMU spatiotemporal calibration review — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
