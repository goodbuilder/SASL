---
색상그룹: "참고문헌보강"
paper_id: "WS-193"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 1997
venue_year: "IEEE Trans. Pattern Anal. Mach. Intell., 1997"
title: "In defense of the eight-point algorithm"
author_hint: "Hartley, R."
doi: "10.1109/34.601246"
source_url: "https://doi.org/10.1109/34.601246"
citation_sources:
  - "SIM-055 refs 21"
summary_access_level: "author manuscript/full text"
summary_source_url: "https://www.cs.ucf.edu/courses/cap6938-02/refs/hartley.pdf"
summary_source_locator: "https://www.cs.ucf.edu/courses/cap6938-02/refs/hartley.pdf"
summary_coordinate_frames: "The paper explicitly discusses changing image-coordinate origins and normalizing image coordinates; no SASL or world-frame convention is defined."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# In defense of the eight-point algorithm

**인용 서지:** Hartley, R. *IEEE Trans. Pattern Anal. Mach. Intell.*, 1997.

## 논문 내용 요약

**연구 질문:** Is the eight-point fundamental-matrix algorithm intrinsically inferior, or is its poor behavior caused by numerical conditioning when image coordinates are not normalized?

**방법과 평가:** Translates and scales matched image points before solving the linear system, then enforces rank two with SVD. Thousands of image experiments compare normalized and unnormalized eight-point methods with iterative and optimal algorithms.

**확인된 결과:** The paper reports normalized eight-point results close to the best iterative method, running about 20× faster and being easier to implement. Without normalization, errors can reach roughly 10 pixels; normalization particularly helps noisy matches.

**SASL과의 관계:** Numerically stable two-view geometry matters for SASL stereo/relative-pose calculations. The paper does not test SASL camera intrinsics or triangulation range accuracy.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.cs.ucf.edu/courses/cap6938-02/refs/hartley.pdf)

## 인용 관계

- [[A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems|Wang et al. (2023; SIM-055)]] — reference 21

## 서지 링크

- [10.1109/34.601246](https://doi.org/10.1109/34.601246)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

