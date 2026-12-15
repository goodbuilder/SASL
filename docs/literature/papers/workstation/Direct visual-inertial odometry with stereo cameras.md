---
색상그룹: "참고문헌보강"
paper_id: "WS-147"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "TUM institutional record abstract checked; the complete ICRA paper was not reviewed."
review_stage: abstract
zotero_match_status: no_match
year: 2016
venue_year: "2016 IEEE international conference on robotics and automation (ICRA), 2016"
title: "Direct visual-inertial odometry with stereo cameras"
author_hint: "Usenko V; Engel J; Stückler J; Cremers D"
doi: "10.1109/icra.2016.7487335"
source_url: "https://doi.org/10.1109/ICRA.2016.7487335"
citation_sources:
  - "WS-101 refs 42"
summary_access_level: "institutional publication-record abstract"
summary_source_url: "https://portal.fis.tum.de/en/publications/direct-visual-inertial-odometry-with-stereo-cameras/"
summary_source_locator: "https://portal.fis.tum.de/en/publications/direct-visual-inertial-odometry-with-stereo-cameras/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Direct visual-inertial odometry with stereo cameras

**인용 서지:** Usenko V; Engel J; Stückler J; Cremers D. *2016 IEEE international conference on robotics and automation (ICRA)*, 2016.

## 논문 내용 요약

**연구 질문:** 스테레오 카메라와 IMU를 단안/특징 기반이 아닌 직접 광도 방식으로 결합해 빠른 운동에서도 metric VIO를 할 수 있는가?

**방법과 평가:** 카메라 pose·velocity·IMU bias를 photometric 및 inertial energy를 최소화해 함께 추정한다. semi-dense depth는 고정 baseline stereo와 시간 다중시점 stereo 단서를 결합한다. 여러 benchmark 자료에서 vision-only·loosely coupled·keypoint 방법과 비교한다.

**확인된 결과:** 기관 페이지 초록은 빠른 운동·조도 변화 자료에서 당시 keypoint 기반 기법보다 더 정확할 수 있고 semi-dense metric 재구성을 CPU 실시간으로 수행한다고 보고한다.

**SASL과의 관계:** 스테레오-IMU 직접 VIO는 SASL UAV 항법과 직접 인접하지만 SASL 카메라·동기 조건에서 성능을 입증한 것은 아니다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://portal.fis.tum.de/en/publications/direct-visual-inertial-odometry-with-stereo-cameras/)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 42

## 서지 링크

- [10.1109/icra.2016.7487335](https://doi.org/10.1109/icra.2016.7487335)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

