---
색상그룹: "시뮬레이션"
paper_id: "SIM-100"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2011
venue_year: "Sensors, 2011"
title: "Development of a Stereo Vision Measurement System for a 3D Three-Axial Pneumatic Parallel Mechanism Robot Arm"
doi: "10.3390/s110202257"
source_url: "https://doi.org/10.3390/s110202257"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s110202257"
summary_source_locator: "MDPI/PMC, Abstract/Methods/Results"
summary_coordinate_frames: "camera frame에서 end-effector frame으로 변환이 필요하다고 명시; X/Y/Z 축 순서·부호 not checked."
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Development of a Stereo Vision Measurement System for a 3D Three-Axial Pneumatic Parallel Mechanism Robot Arm

**출판처·연도:** Sensors, 2011
**공식 출처:** [https://doi.org/10.3390/s110202257](https://doi.org/10.3390/s110202257)

## 논문 내용 요약

**연구 질문:** parallel robot arm end-effector trajectory를 stereo vision으로 측정할 수 있는가?

**방법과 평가:** circle detection·SAD epipolar search, calibration/rectification, triangulation; polynomial·sinusoidal trajectories 시험.

**확인된 결과:** 두 trajectory를 성공적으로 추적·측정했다고 보고.

**SASL과의 관계:** SASL의 camera-to-body/end-effector transform 분리·trajectory validation에 직접 참고.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s110202257) — MDPI/PMC, Abstract/Methods/Results

## 탐색 연결

stereo 3D position measurement와 로봇 end-effector 경로 검증 — 직접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
