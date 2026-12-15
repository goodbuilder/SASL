---
색상그룹: "참고문헌보강"
paper_id: "WS-143"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2017
venue_year: "Int J Robot Res., 2017"
title: "Iterated extended Kalman filter based visual-inertial odometry using direct photometric feedback"
author_hint: "Bloesch M; Burri M; Omari S; Hutter M; Siegwart R"
doi: "10.1177/0278364917728574"
source_url: "https://doi.org/10.1177/0278364917728574"
citation_sources:
  - "WS-101 refs 38"
summary_access_level: "publisher abstract"
summary_source_url: "https://journals.sagepub.com/doi/10.1177/0278364917728574"
summary_source_locator: "https://journals.sagepub.com/doi/10.1177/0278364917728574"
summary_coordinate_frames: "초록은 상태를 fully robocentric으로 표현한다고 명시한다. 축 정의는 not checked."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Iterated extended Kalman filter based visual-inertial odometry using direct photometric feedback

**인용 서지:** Bloesch M; Burri M; Omari S; Hutter M; Siegwart R. *Int J Robot Res.*, 2017.

## 논문 내용 요약

**연구 질문:** 약한 질감·motion blur가 있는 장면에서 특징 추출 없이 카메라와 IMU를 단단히 결합하는 VIO를 구현할 수 있는가?

**방법과 평가:** Iterated EKF에서 영상 patch photometric error를 innovation으로 직접 사용해 data association을 추정에 포함한다. corner 이외의 line 특징도 허용하고 bearing vector와 distance로 landmark를 나눈 robocentric 상태를 사용한다. 실제 데이터셋에서 최신 VIO와 비교했다.

**확인된 결과:** SAGE 초록은 두 번째 프레임부터 초기화 절차 없이 pose를 제공하고 저텍스처·motion blur에 강하며 높은 정확도의 강건 localization을 보였다고 보고한다.

**SASL과의 관계:** 다중카메라 visual-inertial 추정은 SASL 영상·IMU 결합과 직접 인접하다. robocentric 필터의 좌표와 SASL/NED/PX4 좌표 사이 변환은 이 초록에서 확인되지 않는다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://journals.sagepub.com/doi/10.1177/0278364917728574)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 38

## 서지 링크

- [10.1177/0278364917728574](https://doi.org/10.1177/0278364917728574)

## 검토 범위

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

