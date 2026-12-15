---
색상그룹: "시뮬레이션"
paper_id: "SIM-081"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2019
venue_year: "CVPR, 2019"
title: "LAF-Net: Locally Adaptive Fusion Networks for Stereo Confidence Estimation"
source_url: "https://openaccess.thecvf.com/content_CVPR_2019/html/Kim_LAF-Net_Locally_Adaptive_Fusion_Networks_for_Stereo_Confidence_Estimation_CVPR_2019_paper.html"
summary_access_level: "publisher abstract"
summary_source_url: "https://openaccess.thecvf.com/content_CVPR_2019/html/Kim_LAF-Net_Locally_Adaptive_Fusion_Networks_for_Stereo_Confidence_Estimation_CVPR_2019_paper.html"
summary_source_locator: "CVF proceedings page, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - baseline
---
# LAF-Net: Locally Adaptive Fusion Networks for Stereo Confidence Estimation

**출판처·연도:** CVPR, 2019
**공식 출처:** [https://openaccess.thecvf.com/content_CVPR_2019/html/Kim_LAF-Net_Locally_Adaptive_Fusion_Networks_for_Stereo_Confidence_Estimation_CVPR_2019_paper.html](https://openaccess.thecvf.com/content_CVPR_2019/html/Kim_LAF-Net_Locally_Adaptive_Fusion_Networks_for_Stereo_Confidence_Estimation_CVPR_2019_paper.html)

## 논문 내용 요약

**연구 질문:** 초기 disparity의 confidence를 여러 modality로 어떻게 산출하는가?

**방법과 평가:** matching cost, disparity, color를 locally adaptive attention/scale과 recursive refinement로 융합.

**확인된 결과:** 여러 benchmark에서 기존 confidence methods를 능가한다고 보고.

**SASL과의 관계:** SASL quality masks 참고; confidence-error calibration 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://openaccess.thecvf.com/content_CVPR_2019/html/Kim_LAF-Net_Locally_Adaptive_Fusion_Networks_for_Stereo_Confidence_Estimation_CVPR_2019_paper.html) — CVF proceedings page, Abstract

## 탐색 연결

disparity confidence prediction — 기준선

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Error correction and observation fusion|Simulation — Error correction and observation fusion]]
- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
