---
색상그룹: "시뮬레이션"
paper_id: "SIM-076"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_doi
year: 2020
venue_year: "CVPR, 2020"
title: "AANet: Adaptive Aggregation Network for Efficient Stereo Matching"
source_url: "https://openaccess.thecvf.com/content_CVPR_2020/html/Xu_AANet_Adaptive_Aggregation_Network_for_Efficient_Stereo_Matching_CVPR_2020_paper.html"
summary_access_level: "selected full text"
summary_source_url: "https://openaccess.thecvf.com/content_CVPR_2020/html/Xu_AANet_Adaptive_Aggregation_Network_for_Efficient_Stereo_Matching_CVPR_2020_paper.html"
summary_source_locator: "CVF proceedings PDF, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - baseline
---
# AANet: Adaptive Aggregation Network for Efficient Stereo Matching

**출판처·연도:** CVPR, 2020
**공식 출처:** [https://openaccess.thecvf.com/content_CVPR_2020/html/Xu_AANet_Adaptive_Aggregation_Network_for_Efficient_Stereo_Matching_CVPR_2020_paper.html](https://openaccess.thecvf.com/content_CVPR_2020/html/Xu_AANet_Adaptive_Aggregation_Network_for_Efficient_Stereo_Matching_CVPR_2020_paper.html)

## 논문 내용 요약

**연구 질문:** 3D convolution을 줄이고 효율적인 stereo cost aggregation을 할 수 있는가?

**방법과 평가:** AANet은 sparse-point intra-scale 및 deformable cross-scale aggregation을 사용.

**확인된 결과:** 빠른 추론과 경쟁력 있는 정확도를 목표로 benchmark 평가; 세부 수치 not checked.

**SASL과의 관계:** SASL embedded matcher 후보; hardware-specific test 필요.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://openaccess.thecvf.com/content_CVPR_2020/html/Xu_AANet_Adaptive_Aggregation_Network_for_Efficient_Stereo_Matching_CVPR_2020_paper.html) — CVF proceedings PDF, Abstract

## 탐색 연결

효율적 disparity aggregation baseline — 기준선

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
