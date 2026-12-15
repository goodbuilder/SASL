---
색상그룹: "참고문헌보강"
paper_id: "WS-120"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2017
venue_year: "IEEE/RSJ Int Conf Intell Robots Syst (IROS)., 2017"
title: "Unscented Kalman filtering on lie groups"
author_hint: "Brossard M; Bonnabel S; Condomines J-P"
doi: "10.1109/iros.2017.8206066"
source_url: "https://doi.org/10.1109/IROS.2017.8206066"
citation_sources:
  - "WS-101 refs 11"
summary_access_level: "author repository full text"
summary_source_url: "https://hal.science/hal-01489204/document"
summary_source_locator: "https://hal.science/hal-01489204/document"
summary_coordinate_frames: "본문 발췌는 body-frame 측정의 경우 right-multiplication UKF가 적합할 수 있다고 말한다. 해당 프레임의 축·기체 계약은 확인되지 않음."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Unscented Kalman filtering on lie groups

**인용 서지:** Brossard M; Bonnabel S; Condomines J-P. *IEEE/RSJ Int Conf Intell Robots Syst (IROS).*, 2017.

## 논문 내용 요약

**연구 질문:** 상태가 행렬 Lie group 위에 있는 로봇 추정에서 비선형 형상을 반영한 unscented Kalman filtering을 구성할 수 있는가?

**방법과 평가:** Lie group의 Bayesian fusion에 unscented transform을 적용하고, 부분 관측과 전체 상태 관측에 대한 두 대안 UKF를 유도한다. 로봇 위치추정 실험과 다양한 잡음 수준의 Monte Carlo 시뮬레이션을 표준 UKF와 비교한다.

**확인된 결과:** 저자 초록은 제안법이 표준 UKF보다 우수함을 실험 데이터와 Monte Carlo 결과로 보였다고 보고한다.

**SASL과의 관계:** 회전·자세 상태의 기하를 보존하는 필터링은 SASL 자세 추정과 이론적으로 연관될 수 있다. 논문 결과는 SASL의 PX4/NED/FRD 변환을 지정하거나 검증하지 않는다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://hal.science/hal-01489204/document)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 11

## 서지 링크

- [10.1109/iros.2017.8206066](https://doi.org/10.1109/iros.2017.8206066)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

