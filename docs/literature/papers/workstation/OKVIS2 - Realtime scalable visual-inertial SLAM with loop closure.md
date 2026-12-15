---
색상그룹: "참고문헌보강"
paper_id: "WS-152"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "arXiv v2: abstract, Visual-Inertial Estimator (Section V), and Section VII experimental results checked; full text not comprehensively reviewed."
review_stage: selected_sections
zotero_match_status: no_match
year: 2022
venue_year: "arXiv, 2022"
title: "OKVIS2: Realtime scalable visual-inertial SLAM with loop closure"
author_hint: "Leutenegger S"
doi: "10.48550/arxiv.2202.09199"
source_url: "https://doi.org/10.48550/arXiv.2202.09199"
citation_sources:
  - "WS-101 refs 47"
summary_access_level: "author paper (arXiv); selected sections"
summary_source_url: "https://arxiv.org/abs/2202.09199"
summary_source_locator: "https://arxiv.org/abs/2202.09199"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# OKVIS2: Realtime scalable visual-inertial SLAM with loop closure

**인용 서지:** Leutenegger S. *arXiv*, 2022.

## 논문 내용 요약

**연구 질문:** 장기·반복 loop closure가 있는 VI-SLAM에서 실시간 상태 추정을 유지하면서 과거 landmark 관측의 정보를 복원·재사용할 수 있는가?

**방법과 평가:** 한정 크기 factor graph의 pose/IMU preintegration을 실시간 최적화하고, marginalization으로 얻은 pose-graph edges를 loop closure 시 원래 관측·landmark로 되돌린다. 더 큰 loop의 최적화는 비동기로 처리한다.

**확인된 결과:** 저자 초록은 실험에서 최신 오픈소스 시스템과 비슷하거나 일부 앞서는 성능을 보고한다.

**SASL과의 관계:** 긴 비행 궤적의 시각-관성 loop closure와 상태 최적화는 SASL 항법과 직접 인접한다. 초록 결과는 SASL 실기체·센서 자료를 평가한 것이 아니다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://arxiv.org/abs/2202.09199)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 47

## 서지 링크

- [10.48550/arxiv.2202.09199](https://doi.org/10.48550/arxiv.2202.09199)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

