---
색상그룹: "시뮬레이션"
paper_id: "SIM-022"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: matched
zotero_item_key: 9SQZVYPU
year: 2014
venue_year: "GCPR, 2014"
title: "High-Resolution Stereo Datasets with Subpixel-Accurate Ground Truth"
author_hint: "Scharstein et al."
doi: "10.1007/978-3-319-11752-2_3"
source_url: "https://doi.org/10.1007/978-3-319-11752-2_3"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.1007/978-3-319-11752-2_3"
summary_source_locator: "DLR author repository PDF, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# High-Resolution Stereo Datasets with Subpixel-Accurate Ground Truth

**Zotero:** [Zotero에서 열기](zotero://select/library/items/9SQZVYPU)

**출판처·연도:** GCPR, 2014
**목록의 저자 표기:** Scharstein et al.
**공식 출처:** [https://doi.org/10.1007/978-3-319-11752-2_3](https://doi.org/10.1007/978-3-319-11752-2_3)

## 논문 내용 요약

**연구 질문:** subpixel-accurate GT가 있는 high-resolution stereo dataset을 어떻게 구축하는가?

**방법과 평가:** DSLR·point-and-shoot rig, lighting-code interpolation, subpixel matching, bundle adjustment 및 projector self-calibration.

**확인된 결과:** 새 dataset이 실외 장면 다양성과 floating-point disparity GT를 제공.

**SASL과의 관계:** SASL matcher·subpixel benchmark 후보; 장면/센서 차이 고려.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.1007/978-3-319-11752-2_3) — DLR author repository PDF, Abstract

## 탐색 연결

subpixel ground-truth disparity와 rectification accuracy를 평가하는 데이터셋 방법.

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
