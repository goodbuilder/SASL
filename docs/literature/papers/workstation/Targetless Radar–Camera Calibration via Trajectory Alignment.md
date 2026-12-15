---
색상그룹: "워크스테이션"
paper_id: "WS-091"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2025
venue_year: "Sensors, 2025"
title: "Targetless Radar–Camera Calibration via Trajectory Alignment"
doi: "10.3390/s25247574"
source_url: "https://doi.org/10.3390/s25247574"
summary_access_level: "selected full text"
summary_source_url: "https://www.mdpi.com/1424-8220/25/24/7574"
summary_source_locator: "MDPI abstract; Sections 2.3, 2.5, 3.1–3.2 and conclusions."
summary_coordinate_frames: "레이더 {r}, 카메라 {c}, OptiTrack 전역 {gt} 프레임을 구별하고 레이더 측정을 카메라 프레임으로 변환한다고 명시한다."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Targetless Radar–Camera Calibration via Trajectory Alignment

**출판처·연도:** Sensors, 2025
**공식 출처:** [https://doi.org/10.3390/s25247574](https://doi.org/10.3390/s25247574)

## 논문 내용 요약

**연구 질문:** 인공 표적 없이 움직이는 물체의 레이더·카메라 궤적을 정합해 외부 변환과 시간 오프셋을 추정할 수 있는가?

**방법과 평가:** 카메라에는 YOLOv5 기반 3D 위치 추정, 희소 레이더에는 DBSCAN과 RANSAC 필터를 적용했다. 궤적 RMSE 최소화로 수동 시간 동기화 후 Kabsch/Umeyama 정합을 수행하고 OptiTrack 기준과 별도 비행 궤적으로 검증했다.

**확인된 결과:** 실내 드론 시험에서 회전 오차는 축별 0.68°, 0.09°, 0.15°였고, 추정 변환과 OptiTrack 기준의 이동 차이는 약 0.12–0.27 m 범위(3차원 차이 0.275 m)였다. 별도 궤적 정합 RMSE는 대략 0.12–0.17 m로 보고됐다.

**SASL과의 관계:** 표적 없는 시간·외부 파라미터 정합의 사례로 방법론 참고가 가능하다. 해당 연구는 mmWave 레이더와 RGB-D 카메라, 실내 드론을 사용했으므로 SASL 센서 구성에서의 성능은 별도 검증이 필요하다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/1424-8220/25/24/7574) — MDPI abstract; Sections 2.3, 2.5, 3.1–3.2 and conclusions.

## 탐색 연결

trajectory alignment로 camera–radar timing mismatch 처리 — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
