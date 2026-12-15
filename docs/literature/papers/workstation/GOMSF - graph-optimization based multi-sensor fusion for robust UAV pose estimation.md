---
색상그룹: "참고문헌보강"
paper_id: "WS-155"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2018
venue_year: "2018 IEEE international conference on robotics and automation (ICRA), 2018"
title: "GOMSF: graph-optimization based multi-sensor fusion for robust UAV pose estimation"
author_hint: "Mascaro R; Teixeira L; Hinzmann T; Siegwart R; Chli M"
doi: "10.1109/icra.2018.8460193"
source_url: "https://doi.org/10.1109/ICRA.2018.8460193"
citation_sources:
  - "WS-101 refs 50"
summary_access_level: "author institutional abstract and accepted full text"
summary_source_url: "https://www.research-collection.ethz.ch/items/da06b712-2318-42bd-a612-1674f7a8f97e"
summary_source_locator: "https://www.research-collection.ethz.ch/items/da06b712-2318-42bd-a612-1674f7a8f97e"
summary_coordinate_frames: "초록은 VIO local base frame과 global base frame 사이 정렬을 명시한다. 두 프레임의 축·원점 세부사항은 not checked."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# GOMSF: graph-optimization based multi-sensor fusion for robust UAV pose estimation

**인용 서지:** Mascaro R; Teixeira L; Hinzmann T; Siegwart R; Chli M. *2018 IEEE international conference on robotics and automation (ICRA)*, 2018.

## 논문 내용 요약

**연구 질문:** 실시간 UAV의 local VI-Odometry pose와 global reference position을 합쳐 고속이면서 drift-free인 global 6-DoF pose를 어떻게 산출할 수 있는가?

**방법과 평가:** GOMSF는 generic 6-DoF VIO pose와 3-DoF global position을 실시간 alignment problem으로 정식화하고, local base와 global base 사이 변환을 sliding-window pose graph에서 계속 최적화한다. 시뮬레이션과 onboard 소형 UAV의 야외 실험을 수행했다.

**확인된 결과:** ETH 페이지 초록은 다른 decoupled fusion 접근보다 상당히 정확하고 tightly coupled EKF와 비슷한 결과를 보였다고 보고한다.

**SASL과의 관계:** UAV에서 local VIO와 전역 위치를 결합하는 연구로 SASL 항법과 직접 인접하다. SASL의 frame alignment·센서 계약은 별도 검증이 필요하다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.research-collection.ethz.ch/items/da06b712-2318-42bd-a612-1674f7a8f97e)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 50

## 서지 링크

- [10.1109/icra.2018.8460193](https://doi.org/10.1109/icra.2018.8460193)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

