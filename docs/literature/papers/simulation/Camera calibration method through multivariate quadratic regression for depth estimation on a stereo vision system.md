---
색상그룹: "시뮬레이션"
paper_id: "SIM-052"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2024
venue_year: "Optics and Lasers in Engineering, 2024"
title: "Camera calibration method through multivariate quadratic regression for depth estimation on a stereo vision system"
doi: "10.1016/j.optlaseng.2023.107932"
source_url: "https://doi.org/10.1016/j.optlaseng.2023.107932"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.optlaseng.2023.107932"
summary_source_locator: "ScienceDirect, Highlights/Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Camera calibration method through multivariate quadratic regression for depth estimation on a stereo vision system

**출판처·연도:** Optics and Lasers in Engineering, 2024
**공식 출처:** [https://doi.org/10.1016/j.optlaseng.2023.107932](https://doi.org/10.1016/j.optlaseng.2023.107932)

## 논문 내용 요약

**연구 질문:** stereo depth calibration을 한 이미지/카메라만으로 개선할 수 있는가?

**방법과 평가:** multivariate quadratic regression 왜곡 보정, relative camera orientation correction과 compensation angle 적용.

**확인된 결과:** MAE 34.15%, STD 48.38% 개선을 abstract가 보고.

**SASL과의 관계:** SASL depth calibration 대안 참고; single-image conditions 검증 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.optlaseng.2023.107932) — ScienceDirect, Highlights/Abstract

## 탐색 연결

calibration 계수 회귀와 depth error 개선 — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
