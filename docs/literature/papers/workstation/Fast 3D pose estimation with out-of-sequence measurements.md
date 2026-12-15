---
색상그룹: "참고문헌보강"
paper_id: "WS-129"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "Author-hosted IROS 2007 paper: abstract, Section V (out-of-sequence measurements), and Section VII (results) checked; full text not comprehensively reviewed."
review_stage: selected_sections
zotero_match_status: no_match
year: 2007
venue_year: "2007 IEEE/RSJ international conference on intelligent robots and systems, 2007"
title: "Fast 3D pose estimation with out-of-sequence measurements"
author_hint: "Ranganathan A; Kaess M; Dellaert F"
doi: "10.1109/iros.2007.4399318"
source_url: "https://doi.org/10.1109/IROS.2007.4399318"
citation_sources:
  - "WS-101 refs 22"
summary_access_level: "author-hosted conference paper; selected sections"
summary_source_url: "https://publications.ri.cmu.edu/fast-3d-pose-estimation-with-out-of-sequence-measurements"
summary_source_locator: "https://publications.ri.cmu.edu/fast-3d-pose-estimation-with-out-of-sequence-measurements"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Fast 3D pose estimation with out-of-sequence measurements

**인용 서지:** Ranganathan A; Kaess M; Dellaert F. *2007 IEEE/RSJ international conference on intelligent robots and systems*, 2007.

## 논문 내용 요약

**연구 질문:** 서로 비동기이고 지연되어 도착하는 센서 측정을 필터 기반 추정보다 정확하게 통합해 3D 자세를 추정할 수 있는가?

**방법과 평가:** fixed-lag smoothing으로 여러 센서의 지연 측정을 최적으로 반영하고 square-root smoothing 및 희소 행렬 인수분해로 계산한다. 야외 로봇의 wheel encoder, visual odometry, GPS 자료를 수백 시간 테스트했다.

**확인된 결과:** 저자 기관 페이지는 알고리즘이 20 Hz를 넘게 실행되고 장시간 야외 로봇 시험이 주장을 검증했다고 보고한다.

**SASL과의 관계:** 비동기 센서 자료와 지연 보정은 SASL의 영상·텔레메트리 타임라인 분석과 직접 인접하다. 구체적 처리 주기와 정확도는 SASL 장치에서 검증되지 않았다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://publications.ri.cmu.edu/fast-3d-pose-estimation-with-out-of-sequence-measurements)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 22

## 서지 링크

- [10.1109/iros.2007.4399318](https://doi.org/10.1109/iros.2007.4399318)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

