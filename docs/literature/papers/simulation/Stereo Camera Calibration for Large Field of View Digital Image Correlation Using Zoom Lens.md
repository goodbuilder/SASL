---
색상그룹: "교차트랙"
paper_id: "SIM-023"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: SLRH2SZ9
year: 2021
venue_year: "Measurement, 2021"
title: "Stereo Camera Calibration for Large Field of View Digital Image Correlation Using Zoom Lens"
author_hint: "Gao et al."
doi: "10.1016/j.measurement.2021.109999"
source_url: "https://doi.org/10.1016/j.measurement.2021.109999"
related_tracks:
  - Workstation
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.measurement.2021.109999"
summary_source_locator: "ScienceDirect, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
  - workstation
  - cross-track
  - reference-backfill
---
# Stereo Camera Calibration for Large Field of View Digital Image Correlation Using Zoom Lens

**Zotero:** [Zotero에서 열기](zotero://select/library/items/SLRH2SZ9)

**출판처·연도:** Measurement, 2021
**목록의 저자 표기:** Gao et al.
**공식 출처:** [https://doi.org/10.1016/j.measurement.2021.109999](https://doi.org/10.1016/j.measurement.2021.109999)

## 논문 내용 요약

**연구 질문:** large-FOV stereo DIC를 표준 calibration board로 보정할 수 있는가?

**방법과 평가:** Magill formula로 거리별 intrinsics를 이전하고 zoom으로 FOV를 줄여 extrinsics 보정.

**확인된 결과:** 큰 FOV 보정과 scale 보존을 목표로; 수치 not checked.

**SASL과의 관계:** large-FOV calibration에 참고되나 DIC/zoom 조건 차이 있음.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.measurement.2021.109999) — ScienceDirect, Abstract

## 탐색 연결

넓은 FOV에서 zoom lens와 calibration board를 조합한 calibration, 약 6×6 m 장면 검증.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]


## Workstation 참고문헌 네트워크

이 기존 논문 노드는 [[Workstation - Wang and Souza reference network]]에서 재사용하며 중복 노트를 만들지 않았다.
