---
색상그룹: "참고문헌보강"
paper_id: "WS-121"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2008
venue_year: "IEEE Trans Rob., 2008"
title: "iSAM: incremental smoothing and mapping"
author_hint: "Kaess M; Ranganathan A; Dellaert F"
doi: "10.1109/tro.2008.2006706"
source_url: "https://doi.org/10.1109/TRO.2008.2006706"
citation_sources:
  - "WS-101 refs 12, 23"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/document/4682731/"
summary_source_locator: "https://ieeexplore.ieee.org/document/4682731/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# iSAM: incremental smoothing and mapping

**인용 서지:** Kaess M; Ranganathan A; Dellaert F. *IEEE Trans Rob.*, 2008.

## 논문 내용 요약

**연구 질문:** SLAM에서 경로 루프가 많아져도 희소한 정보 행렬을 활용해 정확한 추정을 증분 갱신할 수 있는가?

**방법과 평가:** iSAM은 희소 smoothing information matrix의 QR factorization을 증분 갱신해 바뀐 항만 재계산하고, fill-in을 줄이기 위한 주기적 변수 재정렬과 실시간 불확실도 질의를 제공한다. landmark 및 pose-only 설정의 시뮬레이션·실세계 자료로 구성요소와 전체 알고리즘을 평가한다.

**확인된 결과:** 초록은 loop가 많은 궤적에서도 효율적이라고 설명하고 다양한 데이터에서 평가했다고 보고한다. 정량 성능은 초록에 없다.

**SASL과의 관계:** 그래프 기반 증분 상태추정은 SASL 로그/궤적 융합에 알고리즘 배경으로 관련된다. 이 논문은 SASL 자료에서의 정확도나 좌표축 계약을 검증하지 않는다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/document/4682731/)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 12, 23

## 서지 링크

- [10.1109/tro.2008.2006706](https://doi.org/10.1109/tro.2008.2006706)

## 검토 범위

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

