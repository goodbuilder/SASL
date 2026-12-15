---
색상그룹: "참고문헌보강"
paper_id: "WS-158"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2022
venue_year: "2022 international conference on robotics and automation (ICRA),. IEEE, Philadelphia, PA, USA, 2022"
title: "Tightly-coupled GNSS-aided visual-inertial localization"
author_hint: "Lee W; Geneva P; Yang Y; Huang G"
doi: "10.1109/icra46639.2022.9811362"
source_url: "https://doi.org/10.1109/icra46639.2022.9811362"
citation_sources:
  - "WS-101 refs 53"
summary_access_level: "author repository full text"
summary_source_url: "https://pgeneva.com/downloads/papers/Lee2022ICRA.pdf"
summary_source_locator: "https://pgeneva.com/downloads/papers/Lee2022ICRA.pdf"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Tightly-coupled GNSS-aided visual-inertial localization

**인용 서지:** Lee W; Geneva P; Yang Y; Huang G. *2022 international conference on robotics and automation (ICRA),. IEEE, Philadelphia, PA, USA*, 2022.

## 논문 내용 요약

**연구 질문:** 저주파 GNSS 관측과 고주파 VIO를 raw pseudorange, carrier-phase 변화, Doppler 수준에서 결합해 global drift를 없애면서 local consistency를 유지할 수 있는가?

**방법과 평가:** GAINS는 visual-inertial 측정과 raw GNSS 관측을 tightly couple하고 대기 지연을 별도 prior model 없이 처리한다. 견고한 초기화, GNSS-IMU 시공간 보정도 estimator에서 최적화한다. 도시 주행 기반 Monte Carlo와 ground-truth 공개 자료로 비교 평가했다.

**확인된 결과:** 저자 초록은 제안 시스템이 기존 최신 방법들과 경쟁력 있는 결과를 보였다고 보고한다. 구체 오차 개선치는 해당 초록에 없다.

**SASL과의 관계:** GNSS raw measurement와 VIO의 결합·온라인 보정은 SASL의 센서 융합과 직접 인접하다. 자동차/공개 데이터 결과를 SASL 비행 자료의 성능으로 해석할 수 없다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://pgeneva.com/downloads/papers/Lee2022ICRA.pdf)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 53

## 서지 링크

- [10.1109/icra46639.2022.9811362](https://doi.org/10.1109/icra46639.2022.9811362)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

