---
색상그룹: "시뮬레이션"
paper_id: "SIM-026"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: 9D25EUR3
year: 2025
venue_year: "Measurement, 2025"
title: "Calibration Accuracy Evaluation Method for Multi-Camera Measurement Systems"
author_hint: "Yuan et al."
doi: "10.1016/j.measurement.2024.116311"
source_url: "https://doi.org/10.1016/j.measurement.2024.116311"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.measurement.2024.116311"
summary_source_locator: "ScienceDirect, Highlights/Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# Calibration Accuracy Evaluation Method for Multi-Camera Measurement Systems

**Zotero:** [Zotero에서 열기](zotero://select/library/items/9D25EUR3)

**출판처·연도:** Measurement, 2025
**목록의 저자 표기:** Yuan et al.
**공식 출처:** [https://doi.org/10.1016/j.measurement.2024.116311](https://doi.org/10.1016/j.measurement.2024.116311)

## 논문 내용 요약

**연구 질문:** multi-camera calibration 품질을 정성·정량 평가하는 지표는 무엇인가?

**방법과 평가:** rotation determinant로 정성 점검, control-point residual mean/SD로 정량평가; translation·thermal tests.

**확인된 결과:** 두 시험 유형으로 지표를 검증했다고 보고.

**SASL과의 관계:** SASL calibration validation metric 후보; stereo 단일쌍 적용 확인 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.measurement.2024.116311) — ScienceDirect, Highlights/Abstract

## 탐색 연결

multi-camera extrinsic registration의 residual 기반 calibration quality 지표.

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
