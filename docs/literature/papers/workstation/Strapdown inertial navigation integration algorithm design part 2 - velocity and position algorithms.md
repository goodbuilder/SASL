---
색상그룹: "참고문헌보강"
paper_id: "WS-171"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher page blocked; abstract/text excerpt from mirror consulted; full text not independently verified"
review_stage: source_limited
zotero_match_status: no_match
year: 1998
venue_year: "J Guid Control Dyn., 1998"
title: "Strapdown inertial navigation integration algorithm design part 2: velocity and position algorithms"
author_hint: "Savage P"
doi: "10.2514/2.4242"
source_url: "https://doi.org/10.2514/2.4242"
citation_sources:
  - "WS-101 refs 70"
summary_access_level: "publisher page blocked; abstract/full-text excerpt from document mirror"
summary_source_url: "https://arc.aiaa.org/doi/10.2514/2.4242"
summary_source_locator: "https://doi.org/10.2514/2.4242"
summary_coordinate_frames: "A reproduced Part 1 excerpt defines E (Earth-fixed), N (navigation, Z upward local vertical), L (locally level with Z downward and X/Y exchanged relative to N), B (strapdown sensor/body), and I (nonrotating inertial) frames. Axis directions are reported here only as stated in that excerpt; official version was not accessible."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Strapdown inertial navigation integration algorithm design part 2: velocity and position algorithms

**인용 서지:** Savage P. *J Guid Control Dyn.*, 1998.

## 논문 내용 요약

**연구 질문:** How should strapdown INS software integrate angular rate into attitude, transform specific force into velocity, and integrate velocity into position while preserving high-rate motion effects?

**방법과 평가:** The two-part design uses two-speed updates: a moderate-rate analytically exact parameter update plus a high-rate algorithm for angular-rate/acceleration effects within the interval. Part 2 develops velocity and position algorithms, including sculling and high-resolution position-update corrections; the work is algorithm design rather than a new field benchmark.

**확인된 결과:** The available abstract describes a systematic practitioner-oriented design method; it does not report empirical performance results.

**SASL과의 관계:** Strapdown integration is directly relevant as INS algorithm background for SASL. The article’s implementation details and coordinate conventions must be checked against the version of record before applying them.

**검토 근거:** 출판사 페이지가 막혀 색인·문서 미러에 공개된 초록/발췌를 확인했다. 전문 전체의 완전성을 확인하지 못했다. [출처](https://arc.aiaa.org/doi/10.2514/2.4242) — https://doi.org/10.2514/2.4242

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 70

## 서지 링크

- [10.2514/2.4242](https://doi.org/10.2514/2.4242)

## 검토 범위

- 출판사 페이지가 막혀 색인·문서 미러에 공개된 초록/발췌를 확인했다. 전문 전체의 완전성을 확인하지 못했다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

