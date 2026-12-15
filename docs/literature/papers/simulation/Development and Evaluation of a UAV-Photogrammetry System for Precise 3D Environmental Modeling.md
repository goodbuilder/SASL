---
색상그룹: "교차트랙"
paper_id: "SIM-064"
type: literature-paper-node
track: "Simulation"
cross_track: true
related_tracks:
  - Workstation
relevance_by_track:
  Simulation: adjacent
  Workstation: direct
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2015
venue_year: "Sensors, 2015"
title: "Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling"
doi: "10.3390/s151127493"
source_url: "https://doi.org/10.3390/s151127493"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s151127493"
summary_source_locator: "MDPI, Abstract/Conclusions"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - workstation
  - cross-track
  - discovery-candidate
---
# Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling

**출판처·연도:** Sensors, 2015
**공식 출처:** [https://doi.org/10.3390/s151127493](https://doi.org/10.3390/s151127493)

## 논문 내용 요약

**연구 질문:** 정밀 환경 모델을 위한 UAV photogrammetry system을 어떻게 구현·검증하는가?

**방법과 평가:** camera/platform calibration, integration, BBA, flight planning, GCP 및 open-pit mine mapping 평가.

**확인된 결과:** 전체 3D model accuracy 2cm 이내와 자동 target detection으로 calibration 정확도 81% 개선을 보고.

**SASL과의 관계:** UAV georeferencing·ground truth 설계에 참고, stereo setup은 다름.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s151127493) — MDPI, Abstract/Conclusions

## Track별 탐색 연결

- **Simulation — 인접:** UAV photogrammetry system의 imaging/calibration 맥락이다. Passive stereo disparity correction을 직접 검증한 paper는 아니다.
- **Workstation — 직접 관련:** image exposure event와 INS/GPS timestamp 사이의 timing alignment를 다룬다. 이 paper node는 서지·초록 수준이므로 세부 time definition과 error statistics는 원문 확인 전까지 비교하지 않는다.

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]
- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
