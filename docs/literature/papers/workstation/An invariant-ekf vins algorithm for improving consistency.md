---
색상그룹: "참고문헌보강"
paper_id: "WS-145"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2017
venue_year: "2017 IEEE/RSJ international conference on intelligent robots and systems (IROS), 2017"
title: "An invariant-ekf vins algorithm for improving consistency"
author_hint: "Wu K; Zhang T; Su D; Huang S; Dissanayake G"
doi: "10.1109/iros.2017.8205965"
source_url: "https://doi.org/10.1109/IROS.2017.8205965"
citation_sources:
  - "WS-101 refs 40"
summary_access_level: "author repository abstract"
summary_source_url: "https://arxiv.org/abs/1702.07920"
summary_source_locator: "https://arxiv.org/abs/1702.07920"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# An invariant-ekf vins algorithm for improving consistency

**인용 서지:** Wu K; Zhang T; Su D; Huang S; Dissanayake G. *2017 IEEE/RSJ international conference on intelligent robots and systems (IROS)*, 2017.

## 논문 내용 요약

**연구 질문:** 기존 EKF-VINS의 선형화가 translation과 gravity 축 주위 회전의 unobservable symmetry를 보존하지 못해 상태추정 일관성을 떨어뜨리는가?

**방법과 평가:** Right-Invariant Error EKF (RIEKF-VINS)를 유도해 물리 시스템의 stochastic unobservable transformation에 대한 불변성을 유지한 다음 MSCKF 구조에 적용한다. Monte Carlo 시뮬레이션과 실제 실험으로 검증했다.

**확인된 결과:** 저자 초록은 기존 EKF-VINS가 해당 불변성을 따르지 않으며 이로 인해 inconsistency가 생길 수 있음을 보이고, 제안 RIEKF의 일관성을 시뮬레이션·실험으로 평가했다고 보고한다.

**SASL과의 관계:** VINS 일관성 및 관측불가능성은 SASL 자세·위치 추정 검토에 관련된다. 해당 분석은 SASL의 NED/body 축 변환을 명세하지 않는다.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://arxiv.org/abs/1702.07920)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 40

## 서지 링크

- [10.1109/iros.2017.8205965](https://doi.org/10.1109/iros.2017.8205965)

## 검토 범위

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

