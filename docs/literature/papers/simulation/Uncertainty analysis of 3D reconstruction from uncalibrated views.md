---
색상그룹: "시뮬레이션"
paper_id: "SIM-037"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_doi
year: 2000
venue_year: "Image and Vision Computing, 2000"
title: "Uncertainty analysis of 3D reconstruction from uncalibrated views"
source_url: "https://www.sciencedirect.com/science/article/abs/pii/S0262885699000724"
summary_access_level: "selected full text"
summary_source_url: "https://www.sciencedirect.com/science/article/abs/pii/S0262885699000724"
summary_source_locator: "author-hosted paper PDF, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - adjacent
---
# Uncertainty analysis of 3D reconstruction from uncalibrated views

**출판처·연도:** Image and Vision Computing, 2000
**공식 출처:** [https://www.sciencedirect.com/science/article/abs/pii/S0262885699000724](https://www.sciencedirect.com/science/article/abs/pii/S0262885699000724)

## 논문 내용 요약

**연구 질문:** uncalibrated multi-view에서 camera·structure·intrinsic 추정의 uncertainty는 얼마인가?

**방법과 평가:** fixed/prior intrinsics 조건별 maximum-likelihood estimator covariance를 해석적으로 유도.

**확인된 결과:** 가정별 estimator precision 분석을 제시; 단일 수치 결론 없음.

**SASL과의 관계:** SASL uncertainty 개념에 참고되나 uncalibrated SfM와 calibrated stereo는 다름.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.sciencedirect.com/science/article/abs/pii/S0262885699000724) — author-hosted paper PDF, Abstract

## 탐색 연결

intrinsic 가정과 카메라·3D 점 추정 분산 — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
