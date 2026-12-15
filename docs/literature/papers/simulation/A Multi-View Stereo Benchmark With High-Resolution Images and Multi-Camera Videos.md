---
색상그룹: "시뮬레이션"
paper_id: "SIM-068"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_doi
year: 2017
venue_year: "CVPR, 2017"
title: "A Multi-View Stereo Benchmark With High-Resolution Images and Multi-Camera Videos"
source_url: "https://openaccess.thecvf.com/content_cvpr_2017/html/Schops_A_Multi-View_Stereo_CVPR_2017_paper.html"
summary_access_level: "selected full text"
summary_source_url: "https://openaccess.thecvf.com/content_cvpr_2017/html/Schops_A_Multi-View_Stereo_CVPR_2017_paper.html"
summary_source_locator: "CVF proceedings PDF, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - adjacent
---
# A Multi-View Stereo Benchmark With High-Resolution Images and Multi-Camera Videos

**출판처·연도:** CVPR, 2017
**공식 출처:** [https://openaccess.thecvf.com/content_cvpr_2017/html/Schops_A_Multi-View_Stereo_CVPR_2017_paper.html](https://openaccess.thecvf.com/content_cvpr_2017/html/Schops_A_Multi-View_Stereo_CVPR_2017_paper.html)

## 논문 내용 요약

**연구 질문:** high-resolution images와 moving multi-camera videos로 MVS benchmark를 확장할 수 있는가?

**방법과 평가:** 실내외 DSLR scenes와 4 synchronized cameras의 두 stereo pairs moving sequences로 benchmark 구성.

**확인된 결과:** 기존 benchmark를 여러 차원에서 보완하도록 설계.

**SASL과의 관계:** SASL matcher/MVS evaluation 참고; benchmark-to-field gap 존재.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://openaccess.thecvf.com/content_cvpr_2017/html/Schops_A_Multi-View_Stereo_CVPR_2017_paper.html) — CVF proceedings PDF, Abstract

## 탐색 연결

고해상도 MVS 데이터와 평가 설계 — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
