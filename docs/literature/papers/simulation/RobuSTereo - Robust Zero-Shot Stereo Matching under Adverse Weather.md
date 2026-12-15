---
색상그룹: "시뮬레이션"
paper_id: "SIM-092"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2025
venue_year: "ICCV, 2025"
title: "RobuSTereo: Robust Zero-Shot Stereo Matching under Adverse Weather"
source_url: "https://openaccess.thecvf.com/content/ICCV2025/papers/Wang_RobuSTereo_Robust_Zero-Shot_Stereo_Matching_under_Adverse_Weather_ICCV_2025_paper.pdf"
summary_access_level: "publisher abstract"
summary_source_url: "https://openaccess.thecvf.com/content/ICCV2025/papers/Wang_RobuSTereo_Robust_Zero-Shot_Stereo_Matching_under_Adverse_Weather_ICCV_2025_paper.pdf"
summary_source_locator: "CVF proceedings page, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - baseline
---
# RobuSTereo: Robust Zero-Shot Stereo Matching under Adverse Weather

**출판처·연도:** ICCV, 2025
**공식 출처:** [https://openaccess.thecvf.com/content/ICCV2025/papers/Wang_RobuSTereo_Robust_Zero-Shot_Stereo_Matching_under_Adverse_Weather_ICCV_2025_paper.pdf](https://openaccess.thecvf.com/content/ICCV2025/papers/Wang_RobuSTereo_Robust_Zero-Shot_Stereo_Matching_under_Adverse_Weather_ICCV_2025_paper.pdf)

## 논문 내용 요약

**연구 질문:** adverse weather에서 zero-shot stereo matching을 어떻게 견고하게 하는가?

**방법과 평가:** stereo-consistent diffusion weather simulation data와 robust feature extraction을 결합.

**확인된 결과:** unseen weather robustness 개선을 보고.

**SASL과의 관계:** SASL 야외 weather tests 참고; synthetic/real gap 검증 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://openaccess.thecvf.com/content/ICCV2025/papers/Wang_RobuSTereo_Robust_Zero-Shot_Stereo_Matching_under_Adverse_Weather_ICCV_2025_paper.pdf) — CVF proceedings page, Abstract

## 탐색 연결

악천후 domain shift에서의 stereo robustness — 기준선

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
