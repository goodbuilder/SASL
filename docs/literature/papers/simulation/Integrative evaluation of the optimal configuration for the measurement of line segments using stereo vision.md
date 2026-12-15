---
색상그룹: "시뮬레이션"
paper_id: "SIM-099"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2013
venue_year: "Optik, 2013"
title: "Integrative evaluation of the optimal configuration for the measurement of line segments using stereo vision"
doi: "10.1016/j.ijleo.2013.01.018"
source_url: "https://doi.org/10.1016/j.ijleo.2013.01.018"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.ijleo.2013.01.018"
summary_source_locator: "ScienceDirect, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Integrative evaluation of the optimal configuration for the measurement of line segments using stereo vision

**출판처·연도:** Optik, 2013
**공식 출처:** [https://doi.org/10.1016/j.ijleo.2013.01.018](https://doi.org/10.1016/j.ijleo.2013.01.018)

## 논문 내용 요약

**연구 질문:** stereo line-segment measurement의 baseline·거리·방향 최적 설정은 무엇인가?

**방법과 평가:** 25 error cases와 1400mm baseline, 1500–3000mm range에서 여섯 line segments 비교.

**확인된 결과:** 대상점이 두 카메라 사이면 board 내외 오차가 대체로 유사; baseline을 측정방향에 직각으로 두면 정밀도 개선.

**SASL과의 관계:** SASL camera placement/work-volume experiment에 직접 참고되나 같은 geometry에서 재평가 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.ijleo.2013.01.018) — ScienceDirect, Abstract

## 탐색 연결

baseline·거리·타깃 방향에 따른 측정 오차 — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
