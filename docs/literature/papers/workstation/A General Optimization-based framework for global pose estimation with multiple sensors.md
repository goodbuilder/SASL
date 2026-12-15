---
색상그룹: "참고문헌보강"
paper_id: "WS-149"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2019
venue_year: "arXiv, 2019"
title: "A General Optimization-based framework for global pose estimation with multiple sensors"
author_hint: "Qin T; Cao S; Pan J; Shen S"
doi: "10.48550/arxiv.1901.03642"
source_url: "https://doi.org/10.48550/arXiv.1901.03642"
citation_sources:
  - "WS-101 refs 44"
summary_access_level: "author repository abstract"
summary_source_url: "https://arxiv.org/abs/1901.03642"
summary_source_locator: "https://arxiv.org/abs/1901.03642"
summary_coordinate_frames: "초록은 local states를 global coordinate로 정렬한다고 명시한다. global frame의 축·원점은 not checked."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# A General Optimization-based framework for global pose estimation with multiple sensors

**인용 서지:** Qin T; Cao S; Pan J; Shen S. *arXiv*, 2019.

## 논문 내용 요약

**연구 질문:** 지역적으로 정밀하지만 drift하는 VO/VIO 상태를 GPS·자기계·기압계 등 전역 센서와 결합해 전역 기준으로 drift-free 추정할 수 있는가?

**방법과 평가:** 기존 VO/VIO의 local state를 global sensor 관측과 pose-graph optimization에서 정렬하고 누적 drift를 제거한다. 공개 dataset과 실제 실험에서 state-of-the-art와 비교한다.

**확인된 결과:** 저자 초록은 locally accurate 및 globally drift-free pose estimation을 얻는다고 보고하며 여러 global sensor를 통합할 수 있는 일반 프레임워크를 설명한다. 수치 개선은 초록에서 확인하지 않았다.

**SASL과의 관계:** 지역 시각/관성 항법과 GPS 기반 전역 보정은 SASL 위치추정 구조와 직접 인접하다. 구체 GPS-카메라 lever arm, 축 변환 및 적용 정확도는 확인되지 않았다.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://arxiv.org/abs/1901.03642)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 44

## 서지 링크

- [10.48550/arxiv.1901.03642](https://doi.org/10.48550/arxiv.1901.03642)

## 검토 범위

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

