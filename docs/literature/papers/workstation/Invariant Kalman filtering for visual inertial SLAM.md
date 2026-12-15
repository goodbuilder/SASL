---
색상그룹: "참고문헌보강"
paper_id: "WS-144"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2018
venue_year: "2018 21st international conference on information fusion (FUSION). IEEE, Cambridge, 2018"
title: "Invariant Kalman filtering for visual inertial SLAM"
author_hint: "Brossard M; Bonnabel S; Barrau A"
doi: "10.23919/icif.2018.8455807"
source_url: "https://doi.org/10.23919/ICIF.2018.8455807"
citation_sources:
  - "WS-101 refs 39"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/document/8455807/"
summary_source_locator: "https://ieeexplore.ieee.org/document/8455807/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Invariant Kalman filtering for visual inertial SLAM

**인용 서지:** Brossard M; Bonnabel S; Barrau A. *2018 21st international conference on information fusion (FUSION). IEEE, Cambridge*, 2018.

## 논문 내용 요약

**연구 질문:** GPS 거부 환경의 단안 visual-inertial SLAM에서 자세·속도·랜드마크·IMU bias를 하나의 기하 일관된 상태로 추정할 수 있는가?

**방법과 평가:** Lie group UKF와 invariant Kalman filtering을 결합해 UKF를 monocular VI-SLAM에 유도한다. body pose, velocity, 3D landmark position을 SE_{2+p}(3) 상태로 취급하고 accelerometer/gyrometer bias도 추정한다. 시뮬레이션 및 실제 5개 데이터셋에서 평가했다.

**확인된 결과:** IEEE 초록은 해당 접근의 효율성을 시뮬레이션과 다섯 실제 데이터셋으로 검증했다고 보고하지만, 초록에는 구체 오차 비교가 없다.

**SASL과의 관계:** Lie group 기반 시각-관성 상태추정은 SASL 자세·항법 융합과 개념상 인접하지만, 자세 축이나 PX4 변환 계약은 확인되지 않았다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/document/8455807/)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 39

## 서지 링크

- [10.23919/icif.2018.8455807](https://doi.org/10.23919/icif.2018.8455807)

## 검토 범위

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

