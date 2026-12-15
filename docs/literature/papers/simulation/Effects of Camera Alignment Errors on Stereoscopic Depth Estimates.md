---
색상그룹: "시뮬레이션"
paper_id: "SIM-012"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: KPDKVLL3
year: 1996
venue_year: "Pattern Recognition, 1996"
title: "Effects of Camera Alignment Errors on Stereoscopic Depth Estimates"
author_hint: "Zhao & Nandhakumar"
doi: "10.1016/s0031-3203(96)00051-9"
source_url: "https://doi.org/10.1016/S0031-3203(96)00051-9"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/S0031-3203(96)00051-9"
summary_source_locator: "ScienceDirect, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# Effects of Camera Alignment Errors on Stereoscopic Depth Estimates

**Zotero:** [Zotero에서 열기](zotero://select/library/items/KPDKVLL3)

**출판처·연도:** Pattern Recognition, 1996
**목록의 저자 표기:** Zhao & Nandhakumar
**공식 출처:** [https://doi.org/10.1016/S0031-3203(96)00051-9](https://doi.org/10.1016/S0031-3203(96)00051-9)

## 논문 내용 요약

**연구 질문:** camera alignment 오차가 stereo 깊이 복원에 미치는 민감도는 어떠한가?

**방법과 평가:** 각 calibration/alignment parameter error와 3D reconstruction error의 정량 관계를 분석.

**확인된 결과:** 주어진 3D 허용오차에 대한 파라미터 허용오차를 제시.

**SASL과의 관계:** SASL pitch/extrinsic 허용치 설정에 참고되며 현재 기하로 재계산 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/S0031-3203(96)00051-9) — ScienceDirect, Abstract

## 탐색 연결

calibration/alignment 파라미터 오차와 3D depth 오차의 민감도 관계.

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
