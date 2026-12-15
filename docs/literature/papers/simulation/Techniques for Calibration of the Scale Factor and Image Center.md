---
색상그룹: "시뮬레이션"
paper_id: "SIM-017"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: "ZGBC3RGI"
year: 1988
venue_year: "IEEE TPAMI, 1988"
title: "Techniques for Calibration of the Scale Factor and Image Center for High Accuracy 3-D Machine Vision Metrology"
aliases:
  - "Techniques for Calibration of the Scale Factor and Image Center"
author_hint: "Lenz & Tsai"
doi: "10.1109/34.6781"
source_url: "https://doi.org/10.1109/34.6781"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1109/34.6781"
summary_source_locator: "IBM Research, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# Techniques for Calibration of the Scale Factor and Image Center

**Zotero:** [Zotero에서 열기](zotero://select/library/items/ZGBC3RGI)

**출판처·연도:** IEEE TPAMI, 1988
**목록의 저자 표기:** Lenz & Tsai
**공식 출처:** [https://doi.org/10.1109/34.6781](https://doi.org/10.1109/34.6781)

## 논문 내용 요약

**연구 질문:** machine vision에서 image scale factor와 center를 어떻게 보정하는가?

**방법과 평가:** 1D FFT로 scale factor 보정, image center 보정을 위한 세 절차를 정확도·실행 요구로 비교.

**확인된 결과:** 세 center 방식의 정확도·난이도 차이를 보고; 정량값 not checked.

**SASL과의 관계:** SASL intrinsics 점검에 참고되나 장비 조건 확인 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1109/34.6781) — IBM Research, Abstract

## 탐색 연결

scale factor와 image center 보정이 실제 3D measurement에 미치는 영향.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
