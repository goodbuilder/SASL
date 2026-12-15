---
색상그룹: "참고문헌보강"
paper_id: "WS-123"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2021
venue_year: "IEEE Trans Rob., 2021"
title: "ORB-SLAM3: an accurate open-source library for visual, visual-inertial, and multimap SLAM"
author_hint: "Campos C; Elvira R; Rodriguez J; Montiel J; Tardos J"
doi: "10.1109/tro.2021.3075644"
source_url: "https://doi.org/10.1109/TRO.2021.3075644"
citation_sources:
  - "WS-101 refs 15"
summary_access_level: "publisher abstract and selected full text"
summary_source_url: "https://ieeexplore.ieee.org/document/9376816/"
summary_source_locator: "https://ieeexplore.ieee.org/document/9376816/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# ORB-SLAM3: an accurate open-source library for visual, visual-inertial, and multimap SLAM

**인용 서지:** Campos C; Elvira R; Rodriguez J; Montiel J; Tardos J. *IEEE Trans Rob.*, 2021.

## 논문 내용 요약

**연구 질문:** 단안·스테레오·RGB-D 입력에서 시각, 시각-관성, 다중지도 SLAM을 하나의 실시간 오픈 라이브러리로 구성하고 과거 지도 정보를 재사용할 수 있는가?

**방법과 평가:** ORB-SLAM3는 핀홀·fisheye 모델에서 MAP 기반 시각-관성 초기화, 개선된 place recognition, atlas 다중지도 병합을 결합한다. 공개 데이터에서 센서 구성별 최신 방법과 비교했다.

**확인된 결과:** IEEE 초록은 기존 방법보다 2–10배 정확한 운용과 다양한 센서 설정에서 높은 강건성·정확도를 보고한다. stereo-inertial은 EuRoC 평균 3.5 cm, TUM-VI 빠른 실내 손동작에서 9 mm 평균 정확도를 제시한다.

**SASL과의 관계:** 스테레오·IMU SLAM과 MAV 데이터 평가는 SASL 영상·관성 항법에 직접 인접하다. 공개 benchmark 결과가 SASL 카메라 교정이나 NED 출력 계약을 대신 검증하지 않는다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://ieeexplore.ieee.org/document/9376816/)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 15

## 서지 링크

- [10.1109/tro.2021.3075644](https://doi.org/10.1109/tro.2021.3075644)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

