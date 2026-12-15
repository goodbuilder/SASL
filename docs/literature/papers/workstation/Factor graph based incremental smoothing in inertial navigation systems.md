---
색상그룹: "참고문헌보강"
paper_id: "WS-132"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2012
venue_year: "2012 15th international conference on information fusion, 2012"
title: "Factor graph based incremental smoothing in inertial navigation systems"
author_hint: "Indelman V; Williams S; Kaess M; Dellaert F"
source_url: "https://people.csail.mit.edu/kaess/pub/Indelman12fusion.html"
citation_sources:
  - "WS-101 refs 26"
summary_access_level: "author repository abstract"
summary_source_url: "https://www.cs.cmu.edu/~kaess/pub/Indelman12fusion.html"
summary_source_locator: "https://www.cs.cmu.edu/~kaess/pub/Indelman12fusion.html"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Factor graph based incremental smoothing in inertial navigation systems

**인용 서지:** Indelman V; Williams S; Kaess M; Dellaert F. *2012 15th international conference on information fusion*, 2012.

## 논문 내용 요약

**연구 질문:** 여러 주기와 지연을 가진 센서 측정을 관성 항법에 온라인으로 통합하면서 그래프 크기 증가에 따른 계산을 관리할 수 있는가?

**방법과 평가:** IMU와 다른 센서 측정을 비선형 최적화 factor graph로 통합하고, 매 단계 재계산할 상태 수를 자동 선택하는 incremental smoother를 사용한다. 시뮬레이션에서 IMU/GPS/stereo vision을 batch optimization 및 EKF와 비교한다.

**확인된 결과:** 저자 초록은 multi-rate·비동기·지연 측정 처리가 가능하고 그래프 크기와 무관하게 IMU를 실시간 처리한다고 주장한다. 결과는 batch 최적해 및 EKF와 비교했다고 보고한다.

**SASL과의 관계:** IMU·GPS·스테레오의 비동기 융합은 SASL 멀티센서 항법과 매우 가까운 주제다. abstract가 언급한 시뮬레이션 성능은 SASL 실기체에서 검증된 것이 아니다.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://www.cs.cmu.edu/~kaess/pub/Indelman12fusion.html)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 26

## 서지 링크

- [출처 페이지](https://people.csail.mit.edu/kaess/pub/Indelman12fusion.html)

## 검토 범위

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

