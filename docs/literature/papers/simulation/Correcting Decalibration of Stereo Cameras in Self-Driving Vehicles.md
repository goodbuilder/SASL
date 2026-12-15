---
색상그룹: "시뮬레이션"
paper_id: "SIM-044"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2020
venue_year: "Sensors, 2020"
title: "Correcting Decalibration of Stereo Cameras in Self-Driving Vehicles"
doi: "10.3390/s20113241"
source_url: "https://doi.org/10.3390/s20113241"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.3390/s20113241"
summary_source_locator: "MDPI, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Correcting Decalibration of Stereo Cameras in Self-Driving Vehicles

**출판처·연도:** Sensors, 2020
**공식 출처:** [https://doi.org/10.3390/s20113241](https://doi.org/10.3390/s20113241)

## 논문 내용 요약

**연구 질문:** vehicle stereo decalibration을 주행 중 자동으로 수정할 수 있는가?

**방법과 평가:** camera model 최적화 뒤 external sensor로 scale 조정하는 recalibration 방법.

**확인된 결과:** 자동 decalibration correction 방법 제안; 수치 성능 not checked.

**SASL과의 관계:** SASL online extrinsic drift 대응에 간접 관련, external sensor assumptions 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.3390/s20113241) — MDPI, Abstract

## 탐색 연결

decalibration 뒤 상대 깊이와 거리 scale 복원 — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Error correction and observation fusion|Simulation — Error correction and observation fusion]]
- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
