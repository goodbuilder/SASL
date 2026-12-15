---
색상그룹: "참고문헌보강"
paper_id: "WS-194"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "Official conference material confirms the paper citation, but the author-uploaded paper source and review scope could not be verified in this review; retained as unclassified."
review_stage: unclassified
zotero_match_status: no_match
year: 2014
venue_year: "Proceedings of the 2014 American Control Conference, 2014"
title: "A new approach for solving the Five-Point Relative Pose Problem for vision-based estimation and control"
author_hint: "Fathian, K.; Gans, N.R."
doi: "10.1109/acc.2014.6859364"
source_url: "https://doi.org/10.1109/ACC.2014.6859364"
citation_sources:
  - "SIM-055 refs 22"
summary_access_level: "author-uploaded conference-paper link; content access not verified"
summary_source_url: "https://www.researchgate.net/publication/265551697_A_New_Approach_for_Solving_the_Five-Point_Relative_Pose_Problem_for_Vision-Based_Estimation_and_Control"
summary_source_locator: "https://www.researchgate.net/publication/265551697_A_New_Approach_for_Solving_the_Five-Point_Relative_Pose_Problem_for_Vision-Based_Estimation_and_Control"
summary_coordinate_frames: "The source describes scaled point depths and relative translation with respect to two camera frames; their axis conventions are not specified."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# A new approach for solving the Five-Point Relative Pose Problem for vision-based estimation and control

**인용 서지:** Fathian, K.; Gans, N.R. *Proceedings of the 2014 American Control Conference*, 2014.

## 논문 내용 요약

**연구 질문:** Can five-point relative pose be estimated without the essential-matrix formulation’s failure cases, including coplanar points and zero camera translation?

**방법과 평가:** Represents the pose problem directly in quaternion space, estimating rotation, scaled translation, and scaled point depths relative to both camera frames together. Noise simulations evaluate performance and control use in position-based visual servoing is discussed.

**확인된 결과:** The paper reports robustness to noise and applicability to coplanar points and zero-translation cases; simulation results support the proposed method and the abstract notes use in visual servoing.

**SASL과의 관계:** Relative pose estimation is relevant to SASL stereo geometry, but the method’s monocular scale ambiguity and camera-frame assumptions require separate comparison with SASL metric stereo.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.researchgate.net/publication/265551697_A_New_Approach_for_Solving_the_Five-Point_Relative_Pose_Problem_for_Vision-Based_Estimation_and_Control)

## 인용 관계

- [[A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems|Wang et al. (2023; SIM-055)]] — reference 22

## 서지 링크

- [10.1109/acc.2014.6859364](https://doi.org/10.1109/acc.2014.6859364)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

