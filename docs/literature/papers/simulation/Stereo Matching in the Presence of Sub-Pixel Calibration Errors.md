---
색상그룹: "시뮬레이션"
paper_id: "SIM-021"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: matched
zotero_item_key: PEW6MHIC
year: 2009
venue_year: "CVPR, 2009"
title: "Stereo Matching in the Presence of Sub-Pixel Calibration Errors"
author_hint: "Hirschmüller & Gehrig"
doi: "10.1109/cvpr.2009.5206493"
source_url: "https://doi.org/10.1109/CVPR.2009.5206493"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.1109/CVPR.2009.5206493"
summary_source_locator: "DLR author paper, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# Stereo Matching in the Presence of Sub-Pixel Calibration Errors

**Zotero:** [Zotero에서 열기](zotero://select/library/items/PEW6MHIC)

**출판처·연도:** CVPR, 2009
**목록의 저자 표기:** Hirschmüller & Gehrig
**공식 출처:** [https://doi.org/10.1109/CVPR.2009.5206493](https://doi.org/10.1109/CVPR.2009.5206493)

## 논문 내용 요약

**연구 질문:** subpixel calibration error가 stereo matching에 미치는 영향을 어떻게 완화하는가?

**방법과 평가:** 작은 calibration errors의 증폭을 사례 분석하고 signal-theory filter를 제안.

**확인된 결과:** 특정 구조에서 0.25 px 오차도 크게 증폭되며 필터가 민감도를 줄인다고 보고.

**SASL과의 관계:** rectification 스트레스 시험에 직접 관련.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.1109/CVPR.2009.5206493) — DLR author paper, Abstract

## 탐색 연결

0.25-pixel급 calibration 오차가 구조에 따라 disparity 오류를 키울 수 있음을 평가한다.

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
