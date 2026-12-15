---
색상그룹: "참고문헌보강"
paper_id: "WS-113"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2023
venue_year: "IEEE Robot Autom Lett., 2023"
title: "IC-GVINS: a robust, real-time, INS-centric GNSS-visual-inertial navigation system"
author_hint: "Niu X; Tang H; Zhang T; Fan J; Liu J"
doi: "10.1109/lra.2022.3224367"
source_url: "https://doi.org/10.1109/LRA.2022.3224367"
citation_sources:
  - "WS-101 refs 4"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/abstract/document/9961886"
summary_source_locator: "https://ieeexplore.ieee.org/abstract/document/9961886"
summary_coordinate_frames: "초록은 IMU·시각·GNSS를 unified world frame에서 결합한다고 명시한다. 그 프레임의 축·원점 계약은 확인되지 않음."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# IC-GVINS: a robust, real-time, INS-centric GNSS-visual-inertial navigation system

**인용 서지:** Niu X; Tang H; Zhang T; Fan J; Liu J. *IEEE Robot Autom Lett.*, 2023.

## 논문 내용 요약

**연구 질문:** 시각정보가 약해지는 환경에서 INS를 적극 활용해 GNSS·시각·관성 통합 항법의 연속성과 강건성을 높일 수 있는가?

**방법과 평가:** 지구 자전을 보정하고 INS 정보를 특징 추적·랜드마크 삼각측량에 사용한다. GNSS 보조 초기화 후 IMU·시각·GNSS를 factor graph에서 통합하며 공개 차량 및 자체 로봇 데이터로 평가한다.

**확인된 결과:** IEEE 초록은 복잡한 환경에서 기존 최신 방법보다 강건성과 정확도가 향상됐다고 보고한다.

**SASL과의 관계:** GNSS·IMU·영상 결합과 시각 정보 퇴화 처리는 SASL 항법/영상 융합과 관련 가능성이 있다. 초록의 차량·로봇 결과가 SASL 기체나 카메라에 적용된다는 증거는 아니다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/abstract/document/9961886)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 4

## 서지 링크

- [10.1109/lra.2022.3224367](https://doi.org/10.1109/lra.2022.3224367)

## 검토 범위

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

