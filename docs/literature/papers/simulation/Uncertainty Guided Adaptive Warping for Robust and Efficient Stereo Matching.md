---
색상그룹: "시뮬레이션"
paper_id: "SIM-086"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2023
venue_year: "ICCV, 2023"
title: "Uncertainty Guided Adaptive Warping for Robust and Efficient Stereo Matching"
source_url: "https://openaccess.thecvf.com/content/ICCV2023/html/Jing_Uncertainty_Guided_Adaptive_Warping_for_Robust_and_Efficient_Stereo_Matching_ICCV_2023_paper.html"
summary_access_level: "publisher abstract"
summary_source_url: "https://openaccess.thecvf.com/content/ICCV2023/html/Jing_Uncertainty_Guided_Adaptive_Warping_for_Robust_and_Efficient_Stereo_Matching_ICCV_2023_paper.html"
summary_source_locator: "CVF proceedings page, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - baseline
---
# Uncertainty Guided Adaptive Warping for Robust and Efficient Stereo Matching

**출판처·연도:** ICCV, 2023
**공식 출처:** [https://openaccess.thecvf.com/content/ICCV2023/html/Jing_Uncertainty_Guided_Adaptive_Warping_for_Robust_and_Efficient_Stereo_Matching_ICCV_2023_paper.html](https://openaccess.thecvf.com/content/ICCV2023/html/Jing_Uncertainty_Guided_Adaptive_Warping_for_Robust_and_Efficient_Stereo_Matching_ICCV_2023_paper.html)

## 논문 내용 요약

**연구 질문:** fixed stereo model이 다양한 dataset에 일반화되지 않는 문제를 어떻게 줄이는가?

**방법과 평가:** variance uncertainty로 warping sampling area 조정하는 UGAC와 learnable positional weights 사용.

**확인된 결과:** ETH3D/KITTI/Middlebury에서 재학습 없이 state-of-the-art, light model 0.6M parameters 보고.

**SASL과의 관계:** domain robustness에 참고하나 field camera conditions 검증 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://openaccess.thecvf.com/content/ICCV2023/html/Jing_Uncertainty_Guided_Adaptive_Warping_for_Robust_and_Efficient_Stereo_Matching_ICCV_2023_paper.html) — CVF proceedings page, Abstract

## 탐색 연결

불확실도 기반 dynamic correlation — 기준선

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
