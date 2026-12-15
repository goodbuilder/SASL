---
색상그룹: "참고문헌보강"
paper_id: "WS-167"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2023
venue_year: "Satellite Navig., 2023"
title: "M2C-GVIO: motion manifold constraint aided GNSS-visual-inertial odometry for ground vehicles"
author_hint: "Hua T; Pei L; Li T; Yin J; Liu G; Yu W"
doi: "10.1186/s43020-023-00102-9"
source_url: "https://doi.org/10.1186/s43020-023-00102-9"
citation_sources:
  - "WS-101 refs 63"
summary_access_level: "publisher abstract and selected full text"
summary_source_url: "https://link.springer.com/article/10.1186/s43020-023-00102-9"
summary_source_locator: "https://link.springer.com/article/10.1186/s43020-023-00102-9"
summary_coordinate_frames: "논문은 IMU/body frame을 기본 동등 처리하고, GNSS ECEF position을 ENU local frame으로 변환한다. Global z축을 manifold normal과 정렬하고 vehicle forward를 IMU/camera y축으로 둔다. 이는 논문 자체 계약이며 SASL 변환으로 간주하지 않는다."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# M2C-GVIO: motion manifold constraint aided GNSS-visual-inertial odometry for ground vehicles

**인용 서지:** Hua T; Pei L; Li T; Yin J; Liu G; Yu W. *Satellite Navig.*, 2023.

## 논문 내용 요약

**연구 질문:** Ground vehicle VIO의 퇴화 운동과 GNSS 품질 저하에서 vehicle motion manifold 제약을 이용해 localization 강건성을 높일 수 있는가?

**방법과 평가:** MSCKF에서 velocity·rotation·translation manifold 제약을 추정하고 manifold noise를 실시간 추정해 adaptive measurement update를 수행한다. GNSS position을 loosely couple하며 GNSS↔VIO frame 변환도 online 최적화한다. Brno Urban·KAIST Urban 및 시뮬레이션에서 다른 VIO/GVIO와 비교했다.

**확인된 결과:** Springer 초록은 비교 방법보다 강건하고 경쟁력 있는 위치 정확도·계산 효율을 보였다고 보고한다. 자세한 결과에서는 GNSS+manifold가 위치오차 감소율이 가장 컸다고 보고한다.

**SASL과의 관계:** VIO·GNSS 및 motion constraints 융합은 SASL 항법과 관련되지만 ground vehicle 운동 가정은 UAV에 직접 이식할 수 없다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://link.springer.com/article/10.1186/s43020-023-00102-9)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 63

## 서지 링크

- [10.1186/s43020-023-00102-9](https://doi.org/10.1186/s43020-023-00102-9)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

