---
색상그룹: "시뮬레이션"
paper_id: "SIM-072"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_doi
year: 2024
venue_year: "CVPR Workshops, 2024"
title: "Semi-Stereo: A Universal Stereo Matching Framework for Imperfect Data via Semi-Supervised Learning"
source_url: "https://openaccess.thecvf.com/content/CVPR2024W/3DMV/papers/Yue_Semi-Stereo_A_Universal_Stereo_Matching_Framework_for_Imperfect_Data_via_CVPRW_2024_paper.pdf"
summary_access_level: "selected full text"
summary_source_url: "https://openaccess.thecvf.com/content/CVPR2024W/3DMV/papers/Yue_Semi-Stereo_A_Universal_Stereo_Matching_Framework_for_Imperfect_Data_via_CVPRW_2024_paper.pdf"
summary_source_locator: "CVF workshop PDF, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - baseline
---
# Semi-Stereo: A Universal Stereo Matching Framework for Imperfect Data via Semi-Supervised Learning

**출판처·연도:** CVPR Workshops, 2024
**공식 출처:** [https://openaccess.thecvf.com/content/CVPR2024W/3DMV/papers/Yue_Semi-Stereo_A_Universal_Stereo_Matching_Framework_for_Imperfect_Data_via_CVPRW_2024_paper.pdf](https://openaccess.thecvf.com/content/CVPR2024W/3DMV/papers/Yue_Semi-Stereo_A_Universal_Stereo_Matching_Framework_for_Imperfect_Data_via_CVPRW_2024_paper.pdf)

## 논문 내용 요약

**연구 질문:** 불완전 data를 semi-supervised로 활용하는 universal stereo framework는 가능한가?

**방법과 평가:** EMA teacher/student 상호 학습과 consistency regularization을 구성하고 matcher 구조와 독립적으로 결합.

**확인된 결과:** framework가 임의 stereo network에 적용 가능하다고 설명; 수치 finding not checked.

**SASL과의 관계:** 학습 데이터 부족 문제 참고; runtime calibration과는 별개.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://openaccess.thecvf.com/content/CVPR2024W/3DMV/papers/Yue_Semi-Stereo_A_Universal_Stereo_Matching_Framework_for_Imperfect_Data_via_CVPRW_2024_paper.pdf) — CVF workshop PDF, Abstract

## 탐색 연결

imperfect labels와 real-domain adaptation — 기준선

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
