---
색상그룹: "시뮬레이션"
paper_id: "SIM-074"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2025
venue_year: "CVPR Workshops, 2025"
title: "Improving Optical Flow and Stereo Depth Estimation by Leveraging Uncertainty-Based Learning Difficulties"
source_url: "https://www.openaccess.thecvf.com/content/CVPR2025W/UNCV/papers/Jeong_Improving_Optical_Flow_and_Stereo_Depth_Estimation_by_Leveraging_Uncertainty-Based_CVPRW_2025_paper.pdf"
summary_access_level: "publisher abstract"
summary_source_url: "https://www.openaccess.thecvf.com/content/CVPR2025W/UNCV/papers/Jeong_Improving_Optical_Flow_and_Stereo_Depth_Estimation_by_Leveraging_Uncertainty-Based_CVPRW_2025_paper.pdf"
summary_source_locator: "CVF workshop page, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - baseline
---
# Improving Optical Flow and Stereo Depth Estimation by Leveraging Uncertainty-Based Learning Difficulties

**출판처·연도:** CVPR Workshops, 2025
**공식 출처:** [https://www.openaccess.thecvf.com/content/CVPR2025W/UNCV/papers/Jeong_Improving_Optical_Flow_and_Stereo_Depth_Estimation_by_Leveraging_Uncertainty-Based_CVPRW_2025_paper.pdf](https://www.openaccess.thecvf.com/content/CVPR2025W/UNCV/papers/Jeong_Improving_Optical_Flow_and_Stereo_Depth_Estimation_by_Leveraging_Uncertainty-Based_CVPRW_2025_paper.pdf)

## 논문 내용 요약

**연구 질문:** pixel별 학습 난이도와 occlusion을 optical-flow/stereo training에서 어떻게 다루는가?

**방법과 평가:** confidence 기반 Difficulty Balancing loss와 cycle-consistency 기반 Occlusion Avoiding loss를 결합.

**확인된 결과:** 두 loss 조합이 flow·stereo tasks에서 성능을 개선했다고 보고.

**SASL과의 관계:** confidence-aware perception 참고; training metric과 measurement accuracy 구분 필요.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://www.openaccess.thecvf.com/content/CVPR2025W/UNCV/papers/Jeong_Improving_Optical_Flow_and_Stereo_Depth_Estimation_by_Leveraging_Uncertainty-Based_CVPRW_2025_paper.pdf) — CVF workshop page, Abstract

## 탐색 연결

uncertainty-aware stereo loss와 depth metrics — 기준선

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
