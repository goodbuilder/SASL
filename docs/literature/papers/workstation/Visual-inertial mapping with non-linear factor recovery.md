---
색상그룹: "참고문헌보강"
paper_id: "WS-151"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "arXiv v3: abstract, Visual-Inertial Mapping (Section V), and Evaluation (Section VI) checked; full text not comprehensively reviewed."
review_stage: selected_sections
zotero_match_status: no_match
year: 2020
venue_year: "IEEE Robot Autom Lett., 2020"
title: "Visual-inertial mapping with non-linear factor recovery"
author_hint: "Usenko V; Demmel N; Schubert D; Stuckler J; Cremers D"
doi: "10.1109/lra.2019.2961227"
source_url: "https://doi.org/10.1109/LRA.2019.2961227"
citation_sources:
  - "WS-101 refs 46"
summary_access_level: "author paper (arXiv); selected sections"
summary_source_url: "https://arxiv.org/abs/1904.06504"
summary_source_locator: "https://arxiv.org/abs/1904.06504"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Visual-inertial mapping with non-linear factor recovery

**인용 서지:** Usenko V; Demmel N; Schubert D; Stuckler J; Cremers D. *IEEE Robot Autom Lett.*, 2020.

## 논문 내용 요약

**연구 질문:** VIO-local trajectory estimates and global bundle adjustment can be reconciled by extracting nonlinear information from marginalized VIO factors?

**방법과 평가:** VIO marginalization prior is converted into nonlinear factors and combined with loop-closing constraints in bundle adjustment, creating a two-layer local odometry/global mapping approach. Evaluated on public benchmarks.

**확인된 결과:** Author abstract reports more accurate mapping and more robust, accurate results than state-of-the-art approaches; recovered VIO factors also make global-map roll and pitch observable.

**SASL과의 관계:** VIO-to-global-map factor recovery is relevant to SASL trajectory optimization and sensor fusion. The paper does not validate SASL camera/GNSS calibration or axis conversion.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://arxiv.org/abs/1904.06504)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 46

## 서지 링크

- [10.1109/lra.2019.2961227](https://doi.org/10.1109/lra.2019.2961227)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

