---
색상그룹: "참고문헌보강"
paper_id: "WS-153"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2022
venue_year: "IEEE Robot Autom Lett., 2022"
title: "DM-VIO: delayed marginalization visual-inertial odometry"
author_hint: "Stumberg L; Cremers D"
doi: "10.1109/lra.2021.3140129"
source_url: "https://doi.org/10.1109/LRA.2021.3140129"
citation_sources:
  - "WS-101 refs 48"
summary_access_level: "author repository full text"
summary_source_url: "https://cvg.cit.tum.de/research/vslam/dm-vio"
summary_source_locator: "https://cvg.cit.tum.de/research/vslam/dm-vio"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# DM-VIO: delayed marginalization visual-inertial odometry

**인용 서지:** Stumberg L; Cremers D. *IEEE Robot Autom Lett.*, 2022.

## 논문 내용 요약

**연구 질문:** 단안 VIO의 marginalization에서 오래된 변수의 선형화 오류와 scale 불확실성을 줄여 정확한 장거리 추정을 할 수 있는가?

**방법과 평가:** 두 번째 factor graph에서 marginalization을 지연해 더 일관된 선형화점으로 prior를 갱신하고, 이미 marginalize한 상태에 IMU 정보를 재주입하는 pose-graph bundle adjustment를 제안한다. EuRoC, TUM-VI, 4Seasons의 drone, handheld, 자동차 자료로 평가한다.

**확인된 결과:** 저자 초록은 proposed IMU initialization이 state-of-the-art VIO를 넘고, 단안 카메라+IMU만으로도 stereo-inertial 방법을 앞선다고 보고한다.

**SASL과의 관계:** 단안 visual-inertial 장거리 추정은 SASL UAV 항법과 직접 인접하나 SASL 카메라 baseline/외부 GNSS와의 결합을 검증하지 않는다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://cvg.cit.tum.de/research/vslam/dm-vio)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 48

## 서지 링크

- [10.1109/lra.2021.3140129](https://doi.org/10.1109/lra.2021.3140129)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

