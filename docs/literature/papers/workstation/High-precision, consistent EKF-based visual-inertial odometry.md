---
색상그룹: "참고문헌보강"
paper_id: "WS-142"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2013
venue_year: "Int J Robot Res., 2013"
title: "High-precision, consistent EKF-based visual-inertial odometry"
author_hint: "Li M; Mourikis AI"
doi: "10.1177/0278364913481251"
source_url: "https://doi.org/10.1177/0278364913481251"
citation_sources:
  - "WS-101 refs 37"
summary_access_level: "publisher abstract"
summary_source_url: "https://journals.sagepub.com/doi/abs/10.1177/0278364913481251"
summary_source_locator: "https://journals.sagepub.com/doi/abs/10.1177/0278364913481251"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# High-precision, consistent EKF-based visual-inertial odometry

**인용 서지:** Li M; Mourikis AI. *Int J Robot Res.*, 2013.

## 논문 내용 요약

**연구 질문:** EKF 기반 VIO에서 추정 일관성을 보장하면서 카메라-IMU 캘리브레이션 파라미터도 온라인 추정할 수 있는가?

**방법과 평가:** 시각·관성으로 미지 환경의 운동을 추적하는 EKF-VIO를 이론적 성질과 실험 성능으로 분석한다. 슬라이딩 포즈 윈도우를 쓰는 MSCKF와 현재 자세+특징을 상태에 넣는 EKF-SLAM을 비교한다.

**확인된 결과:** SAGE 초록은 선형화 모델의 올바른 관측가능성 구조 유지와 온라인 camera-IMU 보정을 통해 일관된 추정을 얻으며, MSCKF가 EKF-SLAM보다 정확도·일관성·계산효율 면에서 낫다고 보고한다.

**SASL과의 관계:** VIO 일관성과 online camera-IMU 보정은 SASL 항법에 직접 인접한 연구다. 초록은 SASL의 자체 좌표축·보정 상태를 확인하지 않는다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://journals.sagepub.com/doi/abs/10.1177/0278364913481251)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 37

## 서지 링크

- [10.1177/0278364913481251](https://doi.org/10.1177/0278364913481251)

## 검토 범위

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

