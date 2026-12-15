---
색상그룹: "시뮬레이션"
paper_id: "SIM-030"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: RJK9XKH8
year: 2026
venue_year: "Measurement, 2026"
title: "DRVEM-Net: A Deep Residual Volume Error Modeling Network for Stereo Vision System"
author_hint: "Zhang et al."
doi: "10.1016/j.measurement.2026.120726"
source_url: "https://doi.org/10.1016/j.measurement.2026.120726"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.measurement.2026.120726"
summary_source_locator: "ScienceDirect, Highlights/Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# DRVEM-Net: A Deep Residual Volume Error Modeling Network for Stereo Vision System

**Zotero:** [Zotero에서 열기](zotero://select/library/items/RJK9XKH8)

**출판처·연도:** Measurement, 2026
**목록의 저자 표기:** Zhang et al.
**공식 출처:** [https://doi.org/10.1016/j.measurement.2026.120726](https://doi.org/10.1016/j.measurement.2026.120726)

## 논문 내용 요약

**연구 질문:** geometric calibration 이후 남은 stereo systematic error를 공간별 모델링해 보상할 수 있는가?

**방법과 평가:** DRVEM-Net volumetric error model, calibration target 기반 데이터 수집; simulation·real data 평가.

**확인된 결과:** 기존 모델 대비 우수, laser-tracker 기준 subpixel consistency를 보고.

**SASL과의 관계:** SASL volumetric correction과 독립검증에 직접 관련, 학습 범위 검증 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.measurement.2026.120726) — ScienceDirect, Highlights/Abstract

## 탐색 연결

calibrated stereo의 잔류 volumetric error를 simulated/real data에서 보정하는 최근 비교 방법.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Simulation - Error correction and observation fusion|Simulation — Error correction and observation fusion]]
- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
