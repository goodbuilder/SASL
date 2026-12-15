---
색상그룹: "참고문헌보강"
paper_id: "WS-131"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2009
venue_year: "IEEE Trans Pattern Anal Mach Intell., 2009"
title: "An o(n^2) square root unscented Kalman filter for visual simultaneous localization and mapping"
author_hint: "Holmes SA; Klein G; Murray DW"
doi: "10.1109/tpami.2008.189"
source_url: "https://doi.org/10.1109/TPAMI.2008.189"
citation_sources:
  - "WS-101 refs 25"
summary_access_level: "author repository full text"
summary_source_url: "https://www.robots.ox.ac.uk/~gk/publications/HolmesKleinMurrayPAMI_SRUKF.pdf"
summary_source_locator: "https://www.robots.ox.ac.uk/~gk/publications/HolmesKleinMurrayPAMI_SRUKF.pdf"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# An o(n^2) square root unscented Kalman filter for visual simultaneous localization and mapping

**인용 서지:** Holmes SA; Klein G; Murray DW. *IEEE Trans Pattern Anal Mach Intell.*, 2009.

## 논문 내용 요약

**연구 질문:** 단안 카메라 SLAM에서 UKF의 비선형성 처리 이점을 유지하면서 장면 점 수가 커져도 비디오율 연산을 할 수 있는가?

**방법과 평가:** Square Root UKF를 시각 SLAM에 재구성해 상태 길이 N에 대해 O(N²) 복잡도를 얻는다. 라이브 영상의 비디오율 실험과 합성 자료의 EKF 대비 일관성·계산비용을 비교한다.

**확인된 결과:** 원문 초록은 UKF와 machine precision 수준에서 같은 결과, EKF보다 통상 더 나은 일관성을 보고하며, 대규모 장면 계산비용은 EKF보다 한 자릿수 배 높다고 보고한다.

**SASL과의 관계:** 단안 시각 SLAM의 계산·일관성 특성은 SASL 영상 위치추정의 이론 배경으로 인접하지만 SASL 스테레오·항법 센서 결과와 동일하지 않다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.robots.ox.ac.uk/~gk/publications/HolmesKleinMurrayPAMI_SRUKF.pdf)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 25

## 서지 링크

- [10.1109/tpami.2008.189](https://doi.org/10.1109/tpami.2008.189)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

