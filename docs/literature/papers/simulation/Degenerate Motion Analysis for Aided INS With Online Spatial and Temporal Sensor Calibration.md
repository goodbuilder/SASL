---
색상그룹: "교차트랙"
paper_id: "SIM-102"
type: literature-paper-node
track: "Simulation"
related_tracks:
  - Workstation
relevance_by_track:
  Simulation: direct
  Workstation: adjacent
list_status: "focused-comparator"
review_status: "publisher metadata and abstract checked; final article methods and results not comprehensively reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2019
venue_year: "IEEE Robotics and Automation Letters, 4(2), 2070–2077, 2019"
title: "Degenerate Motion Analysis for Aided INS With Online Spatial and Temporal Sensor Calibration"
author_hint: "Yang et al."
doi: "10.1109/LRA.2019.2893803"
source_url: "https://doi.org/10.1109/LRA.2019.2893803"
summary_access_level: "publisher metadata and abstract"
summary_source_url: "https://doi.org/10.1109/LRA.2019.2893803"
summary_source_locator: "IEEE publisher abstract and article record"
summary_coordinate_frames: "The publisher abstract distinguishes global and local sensing and spatial/temporal calibration. Exact final-article frame IDs, axis order, units, and time-offset sign were not checked; no aliases to SASL NED, body FRD, optical RDF, or host/exposure timestamps are assumed."
tags:
  - literature-paper
  - simulation
  - workstation
  - cross-track
  - focused-comparator
---
# Degenerate Motion Analysis for Aided INS With Online Spatial and Temporal Sensor Calibration

**출판처·연도:** IEEE Robotics and Automation Letters, 4(2), 2070–2077, 2019  
**저자:** Yulin Yang, Patrick Geneva, Kevin Eckenhoff, Guoquan Huang  
**DOI:** [10.1109/LRA.2019.2893803](https://doi.org/10.1109/LRA.2019.2893803)

## 논문 내용 요약

**연구 질문:** global 또는 local aiding을 받는 INS에서 spatial·temporal sensor calibration이 어떤 움직임 조건에서 관측 불가능하거나 불안정해지는가?

**확인한 근거:** 출판사 초록은 임의의 충분한 움직임에서 두 calibration 종류가 관측 가능하다고 설명하고, 네 가지 퇴화 운동 유형을 식별한다고 보고한다. 저자들은 global pose measurements가 있어도 해당 퇴화 조건이 남을 수 있다고 적으며, Monte Carlo와 실제 실험으로 분석을 확인했다고 보고한다.

**SASL과의 관계:** global-pose/RTK aiding이 있어도 동작 조건에 따라 calibration 상태가 관측되지 않을 수 있다는 비교 근거다. Workstation의 camera–IMU 시간 보정 문헌과도 인접하지만, abstract에서 말하는 sensor time offset을 실제 exposure timestamp나 RTCP/RTP 시간과 동일시하지 않는다.

## 좌표·시간 계약과 한계

초록은 global/local sensing, spatial calibration, temporal offset을 구분한다. 최종 논문의 구체 frame ID, 축 순서, 단위와 time-offset 부호를 아직 대조하지 않았으므로 SASL 필드에 대응시키지 않는다. 이 노트는 초록 수준의 관련성만 주장하며, 실험 조건·퇴화 운동별 세부 결과는 전문에서 추가 확인해야 한다.

SASL 쪽 비교 시 `NED [North, East, Down]`, body `FRD [Forward, Right, Down]`, camera optical `RDF [Right, Down, Forward]`, 그리고 `baseline_center_frd`를 독립 계약으로 둔다. Workstation에서는 sensor exposure, RTCP/RTP clock, host receipt monotonic time를 별도로 취급한다. 계약 근거는 [StereoWIRIS 좌표 계약](../../../../apps/StereoWIRIS/docs/COORDINATE_CONTRACT.md)과 [[Reading guide]]를 따른다.

## 연결

- [[Simulation - Calibration observability]]
- [[Simulation - Calibration and geometry]]
- [[Workstation - Spatiotemporal sensor calibration]]
- [[Workstation - 30 papers|기본 30편 core 목록에는 미포함; focused comparator]]
