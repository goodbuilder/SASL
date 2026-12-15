---
색상그룹: "시뮬레이션"
paper_id: "SIM-027"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: 4G6S8V6P
year: 2010
venue_year: "Measurement, 2010"
title: "A Cross-Target-Based Accurate Calibration Method of Binocular Stereo Systems with Large-Scale Field-of-View"
author_hint: "Xiao et al."
doi: "10.1016/j.measurement.2010.01.017"
source_url: "https://doi.org/10.1016/j.measurement.2010.01.017"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.measurement.2010.01.017"
summary_source_locator: "ScienceDirect, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# A Cross-Target-Based Accurate Calibration Method of Binocular Stereo Systems with Large-Scale Field-of-View

**Zotero:** [Zotero에서 열기](zotero://select/library/items/4G6S8V6P)

**출판처·연도:** Measurement, 2010
**목록의 저자 표기:** Xiao et al.
**공식 출처:** [https://doi.org/10.1016/j.measurement.2010.01.017](https://doi.org/10.1016/j.measurement.2010.01.017)

## 논문 내용 요약

**연구 질문:** large-FOV binocular stereo를 현장에서 어떻게 정확히 보정하는가?

**방법과 평가:** ring-coded points가 있는 cross target 사용; 사전 world coordinates 요구하지 않음.

**확인된 결과:** 큰 FOV 보정과 정밀도 향상을 주장; 수치 not checked.

**SASL과의 관계:** SASL target calibration에 관련되나 target 구현 가능성 확인 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.measurement.2010.01.017) — ScienceDirect, Abstract

## 탐색 연결

cross target, distortion model, bundle adjustment를 사용한 large-FOV binocular calibration과 CMM 검증.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
