---
색상그룹: "워크스테이션"
paper_id: "WS-041"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2022
venue_year: "Sensors, 2022"
title: "Spatio-Temporal Calibration of Multiple Kinect Cameras Using 3D Human Pose"
doi: "10.3390/s22228900"
source_url: "https://doi.org/10.3390/s22228900"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.3390/s22228900"
summary_source_locator: "https://www.mdpi.com/1424-8220/22/22/8900"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Spatio-Temporal Calibration of Multiple Kinect Cameras Using 3D Human Pose

**출판처·연도:** Sensors, 2022
**공식 출처:** [https://doi.org/10.3390/s22228900](https://doi.org/10.3390/s22228900)

## 논문 내용 요약

**연구 질문:** 질문: 비동기 Kinect들의 3D 인간 자세 기록만으로 카메라 간 시간·공간 보정을 수행할 수 있는가?

**방법과 평가:** 동일 장면의 비동기 3D 인간 포즈를 이용해 시공간 보정을 수행하고 checkerboard 기반 방식과 여러 구성·평가지표로 비교했다.

**확인된 결과:** MDPI 초록/본문은 제안 절차의 사용 편의성과 여러 구성에서의 보정 성능을 설명하나 여기서 구체 수치는 확정하지 않았다.

**SASL과의 관계:** 3D 포즈 기반 시공간 보정은 SASL 다중카메라 처리와 인접하지만 Kinect 깊이·인체 포즈 계약은 SASL 카메라와 다르다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.3390/s22228900) — https://www.mdpi.com/1424-8220/22/22/8900

## 탐색 연결

pose 기반으로 camera stream의 time shift와 공간 관계 추정 — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
