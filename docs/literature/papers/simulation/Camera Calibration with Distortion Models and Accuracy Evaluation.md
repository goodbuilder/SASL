---
색상그룹: "교차트랙"
paper_id: "SIM-015"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: matched
zotero_item_key: M6P2U5SE
year: 1992
venue_year: "IEEE TPAMI, 1992"
title: "Camera Calibration with Distortion Models and Accuracy Evaluation"
author_hint: "Weng et al."
doi: "10.1109/34.159901"
source_url: "https://doi.org/10.1109/34.159901"
related_tracks:
  - Workstation
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.1109/34.159901"
summary_source_locator: "author-hosted paper PDF, Abstract"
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
# Camera Calibration with Distortion Models and Accuracy Evaluation

**Zotero:** [Zotero에서 열기](zotero://select/library/items/M6P2U5SE)

**출판처·연도:** IEEE TPAMI, 1992
**목록의 저자 표기:** Weng et al.
**공식 출처:** [https://doi.org/10.1109/34.159901](https://doi.org/10.1109/34.159901)

## 논문 내용 요약

**연구 질문:** 왜곡을 포함한 stereo camera 모델을 어떻게 보정·평가하는가?

**방법과 평가:** radial/decentering/thin-prism 왜곡 모델, 폐형 초기화 후 nonlinear optimization.

**확인된 결과:** 보정 성능 직접 비교 지표를 제안; 정량값 not checked.

**SASL과의 관계:** 왜곡 모델·정련에 직접 참고되나 카메라별 재검증 필요.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.1109/34.159901) — author-hosted paper PDF, Abstract

## 탐색 연결

radial/decentering/thin-prism distortion을 포함한 calibration과 오차 평가.

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]


## Workstation 참고문헌 네트워크

이 기존 논문 노드는 [[Workstation - Wang and Souza reference network]]에서 재사용하며 중복 노트를 만들지 않았다.
