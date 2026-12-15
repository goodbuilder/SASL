---
색상그룹: "참고문헌보강"
paper_id: "WS-156"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2020
venue_year: "2020 IEEE/RSJ international conference on intelligent robots and systems (IROS), 2020"
title: "Tightly-coupled fusion of global positional measurements in optimization-based visual-inertial odometry"
author_hint: "Cioffi G; Scaramuzza D"
doi: "10.1109/iros45743.2020.9341697"
source_url: "https://doi.org/10.1109/IROS45743.2020.9341697"
citation_sources:
  - "WS-101 refs 51"
summary_access_level: "author repository abstract and full text"
summary_source_url: "https://arxiv.org/abs/2003.04159"
summary_source_locator: "https://arxiv.org/abs/2003.04159"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Tightly-coupled fusion of global positional measurements in optimization-based visual-inertial odometry

**인용 서지:** Cioffi G; Scaramuzza D. *2020 IEEE/RSJ international conference on intelligent robots and systems (IROS)*, 2020.

## 논문 내용 요약

**연구 질문:** GNSS 등 global position measurements를 VIO optimization에 loosely coupled 후처리하지 않고 시각·관성 측정과 함께 직접 결합할 수 있는가?

**방법과 평가:** 최근 상태의 sliding window에서 visual reprojection, relative inertial, global positional residual을 함께 최소화한다. IMU preintegration을 사용해 global-position factor를 효율적으로 구성하고, UAV 야외 자료에서 loosely coupled 방법과 비교했다.

**확인된 결과:** 초록은 최적화 추가 비용이 무시할 정도이며 global consistency가 향상되고, UAV 야외 GPS 자료에서 loosely-coupled 방식 대비 평균 위치 오차가 최대 50% 줄었다고 보고한다.

**SASL과의 관계:** UAV GPS와 VIO의 tightly coupled 결합은 SASL 위치·영상·IMU 융합에 직접 인접하다. 공개 결과가 SASL의 GNSS 품질·frame transform 검증은 아니다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://arxiv.org/abs/2003.04159)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 51

## 서지 링크

- [10.1109/iros45743.2020.9341697](https://doi.org/10.1109/iros45743.2020.9341697)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

