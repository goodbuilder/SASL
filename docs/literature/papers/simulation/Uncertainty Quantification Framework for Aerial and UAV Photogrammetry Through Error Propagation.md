---
색상그룹: "시뮬레이션"
paper_id: "SIM-029"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: 9G6E2XLE
year: 2026
venue_year: "ISPRS Journal of Photogrammetry and Remote Sensing, 2026"
title: "Uncertainty Quantification Framework for Aerial and UAV Photogrammetry Through Error Propagation"
author_hint: "Huang & Qin"
doi: "10.1016/j.isprsjprs.2026.04.047"
source_url: "https://doi.org/10.1016/j.isprsjprs.2026.04.047"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.isprsjprs.2026.04.047"
summary_source_locator: "ScienceDirect, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# Uncertainty Quantification Framework for Aerial and UAV Photogrammetry Through Error Propagation

**Zotero:** [Zotero에서 열기](zotero://select/library/items/9G6E2XLE)

**출판처·연도:** ISPRS Journal of Photogrammetry and Remote Sensing, 2026
**목록의 저자 표기:** Huang & Qin
**공식 출처:** [https://doi.org/10.1016/j.isprsjprs.2026.04.047](https://doi.org/10.1016/j.isprsjprs.2026.04.047)

## 논문 내용 요약

**연구 질문:** SfM-BA와 MVS를 거친 aerial/UAV point cloud의 점별 uncertainty를 어떻게 구하는가?

**방법과 평가:** point covariance error propagation 및 n≥6 multi-view points·matching cues로 MVS disparity uncertainty self-calibration; aerial/UAV datasets 평가.

**확인된 결과:** 기존법 대비 높은 bounding rate, 과대추정 억제를 보고.

**SASL과의 관계:** SASL point uncertainty 전파와 직접 관련; aerial MVS와 binocular rig 차이 고려.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.isprsjprs.2026.04.047) — ScienceDirect, Abstract

## 탐색 연결

SfM/BA와 MVS 오차를 point covariance로 연결하고 disparity 불확실도를 추정한다.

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
