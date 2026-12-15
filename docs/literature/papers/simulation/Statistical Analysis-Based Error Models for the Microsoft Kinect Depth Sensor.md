---
색상그룹: "시뮬레이션"
paper_id: "SIM-042"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2014
venue_year: "Sensors, 2014"
title: "Statistical Analysis-Based Error Models for the Microsoft Kinect Depth Sensor"
doi: "10.3390/s140917430"
source_url: "https://doi.org/10.3390/s140917430"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.3390/s140917430"
summary_source_locator: "PMC/MDPI, Abstract"
summary_coordinate_frames: "sensor axes explicitly x=horizontal, y=vertical, z=depth; sign/handedness not checked."
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - adjacent
---
# Statistical Analysis-Based Error Models for the Microsoft Kinect Depth Sensor

**출판처·연도:** Sensors, 2014
**공식 출처:** [https://doi.org/10.3390/s140917430](https://doi.org/10.3390/s140917430)

## 논문 내용 요약

**연구 질문:** Kinect 축별 stochastic error를 깊이·영상 위치로 모델링할 수 있는가?

**방법과 평가:** depth z는 flat plane, horizontal x·vertical y는 3D checkerboard로 측정; pixel별 통계모델을 비교.

**확인된 결과:** 오차가 주로 depth와 radial factors에 좌우되고 기존보다 정밀한 분포 특성을 제공.

**SASL과의 관계:** 축별 sensor test에 참고되나 Kinect active depth와 stereo는 다른 원리.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.3390/s140917430) — PMC/MDPI, Abstract

## 탐색 연결

active RGB-D 깊이 오차의 공간·거리별 모델 — 인접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
