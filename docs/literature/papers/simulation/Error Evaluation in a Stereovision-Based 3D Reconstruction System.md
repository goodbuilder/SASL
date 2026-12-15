---
색상그룹: "시뮬레이션"
paper_id: "SIM-036"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2010
venue_year: "EURASIP Journal on Image and Video Processing, 2010"
title: "Error Evaluation in a Stereovision-Based 3D Reconstruction System"
doi: "10.1155/2010/539836"
source_url: "https://doi.org/10.1155/2010/539836"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.1155/2010/539836"
summary_source_locator: "Springer, Conclusions/experiments"
summary_coordinate_frames: "camera coordinate system 및 image directions 명시; axis order/sign convention not checked."
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Error Evaluation in a Stereovision-Based 3D Reconstruction System

**출판처·연도:** EURASIP Journal on Image and Video Processing, 2010
**공식 출처:** [https://doi.org/10.1155/2010/539836](https://doi.org/10.1155/2010/539836)

## 논문 내용 요약

**연구 질문:** feature extraction부터 triangulation까지 reconstruction uncertainty를 어떻게 전파하는가?

**방법과 평가:** contour segmentation/fitting 오차를 3D reconstruction까지 propagate하고 error bounds를 평가.

**확인된 결과:** 실험이 방법을 검증했으며 비교 결과보다 높은 precision을 보고; matching errors는 후속 과제.

**SASL과의 관계:** SASL image-processing error propagation에 직접 관련.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.1155/2010/539836) — Springer, Conclusions/experiments

## 탐색 연결

영상 특징 오차를 3D 재구성까지 전파 — 직접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
