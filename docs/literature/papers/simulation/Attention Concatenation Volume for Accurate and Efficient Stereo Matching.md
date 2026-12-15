---
색상그룹: "시뮬레이션"
paper_id: "SIM-079"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2022
venue_year: "CVPR, 2022"
title: "Attention Concatenation Volume for Accurate and Efficient Stereo Matching"
source_url: "https://openaccess.thecvf.com/content/CVPR2022/html/Xu_Attention_Concatenation_Volume_for_Accurate_and_Efficient_Stereo_Matching_CVPR_2022_paper.html"
summary_access_level: "publisher abstract"
summary_source_url: "https://openaccess.thecvf.com/content/CVPR2022/html/Xu_Attention_Concatenation_Volume_for_Accurate_and_Efficient_Stereo_Matching_CVPR_2022_paper.html"
summary_source_locator: "CVF proceedings page, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - baseline
---
# Attention Concatenation Volume for Accurate and Efficient Stereo Matching

**출판처·연도:** CVPR, 2022
**공식 출처:** [https://openaccess.thecvf.com/content/CVPR2022/html/Xu_Attention_Concatenation_Volume_for_Accurate_and_Efficient_Stereo_Matching_CVPR_2022_paper.html](https://openaccess.thecvf.com/content/CVPR2022/html/Xu_Attention_Concatenation_Volume_for_Accurate_and_Efficient_Stereo_Matching_CVPR_2022_paper.html)

## 논문 내용 요약

**연구 질문:** cost volume 정보를 정확하고 효율적으로 표현하는 방법은?

**방법과 평가:** correlation-derived attention으로 concatenation volume의 중복을 줄이고 adaptive patch matching 적용.

**확인된 결과:** benchmark에서 state-of-the-art를 보고.

**SASL과의 관계:** matcher 후보로 참고되나 calibration robustness 별도 시험 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://openaccess.thecvf.com/content/CVPR2022/html/Xu_Attention_Concatenation_Volume_for_Accurate_and_Efficient_Stereo_Matching_CVPR_2022_paper.html) — CVF proceedings page, Abstract

## 탐색 연결

attention cost-volume construction — 기준선

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
