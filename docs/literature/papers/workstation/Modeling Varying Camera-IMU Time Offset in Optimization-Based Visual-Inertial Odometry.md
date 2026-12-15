---
색상그룹: "워크스테이션"
paper_id: "WS-076"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2018
venue_year: "ECCV, 2018"
title: "Modeling Varying Camera-IMU Time Offset in Optimization-Based Visual-Inertial Odometry"
source_url: "https://openaccess.thecvf.com/content_ECCV_2018/papers/Yonggen_Ling_Modeling_Varying_Camera-IMU_ECCV_2018_paper.pdf"
summary_access_level: "official proceedings abstract"
summary_source_url: "https://www.ecva.net/papers/eccv_2018/papers_ECCV/html/Yonggen_Ling_Modeling_Varying_Camera-IMU_ECCV_2018_paper.php"
summary_source_locator: "https://www.ecva.net/papers/eccv_2018/papers_ECCV/html/Yonggen_Ling_Modeling_Varying_Camera-IMU_ECCV_2018_paper.php"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Modeling Varying Camera-IMU Time Offset in Optimization-Based Visual-Inertial Odometry

**출판처·연도:** ECCV, 2018
**공식 출처:** [https://openaccess.thecvf.com/content_ECCV_2018/papers/Yonggen_Ling_Modeling_Varying_Camera-IMU_ECCV_2018_paper.pdf](https://openaccess.thecvf.com/content_ECCV_2018/papers/Yonggen_Ling_Modeling_Varying_Camera-IMU_ECCV_2018_paper.pdf)

## 논문 내용 요약

**연구 질문:** Can monocular VIO estimate a time-varying camera–IMU timestamp offset while also handling rolling-shutter effects?

**방법과 평가:** Models the camera–IMU offset as an unknown state in nonlinear optimization; uses a dynamic-programming/red-black-tree method to accelerate variable-interval IMU integration and an uncertainty-aware initializer. Evaluated on EuRoC and mobile-phone data.

**SASL과의 관계:** Time-varying camera–IMU offsets and rolling-shutter effects are relevant to SASL timing assessment, but the experiments do not use SASL cameras or flight logs.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://www.ecva.net/papers/eccv_2018/papers_ECCV/html/Yonggen_Ling_Modeling_Varying_Camera-IMU_ECCV_2018_paper.php)

## 탐색 연결

시간에 따라 변하는 camera–IMU offset 모델 — 인접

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
