---
색상그룹: "참고문헌보강"
paper_id: "WS-192"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2004
venue_year: "IEEE Trans. Pattern Anal. Mach. Intell., 2004"
title: "An efficient solution to the five-point relative pose problem"
author_hint: "Nistér, D."
doi: "10.1109/tpami.2004.17"
source_url: "https://doi.org/10.1109/TPAMI.2004.17"
citation_sources:
  - "SIM-055 refs 20"
summary_access_level: "publisher abstract indexed in PubMed"
summary_source_url: "https://pubmed.ncbi.nlm.nih.gov/18579936/"
summary_source_locator: "https://pubmed.ncbi.nlm.nih.gov/18579936/"
summary_coordinate_frames: "The abstract refers to relative pose between two calibrated camera views; axis and origin conventions are not specified."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# An efficient solution to the five-point relative pose problem

**인용 서지:** Nistér, D. *IEEE Trans. Pattern Anal. Mach. Intell.*, 2004.

## 논문 내용 요약

**연구 질문:** Given five matched points in two calibrated views, how can all feasible relative camera poses be computed efficiently and robustly?

**방법과 평가:** Computes coefficients of a tenth-degree polynomial in closed form and finds its roots. Numerical precision and sensitivity to noise are examined for minimal/overdetermined cases; performance is compared with 7-/8-point methods and a 6-point scheme, and embedded in robust hypothesis testing.

**확인된 결과:** The indexed abstract describes a numerically implementable solution matching the problem’s inherent complexity and real-time low-delay structure/motion estimation; it reports evaluation under point noise.

**SASL과의 관계:** Relative camera pose is a core geometric primitive for SASL stereo triangulation, but five-point monocular pose does not itself provide metric scale or validate a stereo rig.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://pubmed.ncbi.nlm.nih.gov/18579936/)

## 인용 관계

- [[A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems|Wang et al. (2023; SIM-055)]] — reference 20

## 서지 링크

- [10.1109/tpami.2004.17](https://doi.org/10.1109/tpami.2004.17)

## 검토 범위

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

