---
색상그룹: "참고문헌보강"
paper_id: "WS-172"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher page blocked; abstract/text excerpt from mirror consulted; full text not independently verified"
review_stage: source_limited
zotero_match_status: no_match
year: 1998
venue_year: "J Guid Control Dyn., 1998"
title: "Strapdown inertial navigation integration algorithm design part 1: attitude algorithms"
author_hint: "Savage P"
doi: "10.2514/2.4228"
source_url: "https://doi.org/10.2514/2.4228"
citation_sources:
  - "WS-101 refs 71"
summary_access_level: "publisher page blocked; abstract/full-text excerpt from document mirror"
summary_source_url: "https://arc.aiaa.org/doi/10.2514/2.4228"
summary_source_locator: "https://doi.org/10.2514/2.4228"
summary_coordinate_frames: "The reproduced article excerpt defines E (Earth-fixed), N (navigation, Z upward local vertical), L (locally level with Z downward and X/Y exchanged relative to N), B (strapdown sensor/body), and I (nonrotating inertial) frames. Official version not accessible, so confirm before reusing these conventions."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Strapdown inertial navigation integration algorithm design part 1: attitude algorithms

**인용 서지:** Savage P. *J Guid Control Dyn.*, 1998.

## 논문 내용 요약

**연구 질문:** How can strapdown attitude integration account for high-frequency coning motion while maintaining an accurate attitude update?

**방법과 평가:** Part 1 specifies the strapdown integration requirements and develops direction-cosine-matrix and quaternion attitude updates under a two-speed scheme: exact moderate-rate updates with high-rate angular-motion corrections (coning). The article develops algorithms rather than reporting a new empirical benchmark.

**확인된 결과:** The abstract describes comprehensive algorithm design and the derivation of DCM/quaternion attitude updates; no measured result is stated.

**SASL과의 관계:** Attitude integration theory is directly relevant to SASL INS/PX4 orientation handling, but the paper’s conventions must not be assumed identical to SASL frames.

**검토 근거:** 출판사 페이지가 막혀 색인·문서 미러에 공개된 초록/발췌를 확인했다. 전문 전체의 완전성을 확인하지 못했다. [출처](https://arc.aiaa.org/doi/10.2514/2.4228) — https://doi.org/10.2514/2.4228

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 71

## 서지 링크

- [10.2514/2.4228](https://doi.org/10.2514/2.4228)

## 검토 범위

- 출판사 페이지가 막혀 색인·문서 미러에 공개된 초록/발췌를 확인했다. 전문 전체의 완전성을 확인하지 못했다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

