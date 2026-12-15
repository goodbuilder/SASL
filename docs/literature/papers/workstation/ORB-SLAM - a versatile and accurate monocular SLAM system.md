---
색상그룹: "참고문헌보강"
paper_id: "WS-134"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2015
venue_year: "IEEE Trans Rob., 2015"
title: "ORB-SLAM: a versatile and accurate monocular SLAM system"
author_hint: "Mur-Artal R; Montiel JMM; Tardós JD"
doi: "10.1109/tro.2015.2463671"
source_url: "https://doi.org/10.1109/TRO.2015.2463671"
citation_sources:
  - "WS-101 refs 28"
summary_access_level: "publisher abstract and selected full text"
summary_source_url: "https://doi.org/10.1109/TRO.2015.2463671"
summary_source_locator: "https://doi.org/10.1109/TRO.2015.2463671"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# ORB-SLAM: a versatile and accurate monocular SLAM system

**인용 서지:** Mur-Artal R; Montiel JMM; Tardós JD. *IEEE Trans Rob.*, 2015.

## 논문 내용 요약

**연구 질문:** 단안 SLAM 시스템 하나로 실내외 다양한 규모의 장면에서 실시간 추적, 지도작성, relocalization, loop closing을 지원할 수 있는가?

**방법과 평가:** ORB 특징을 tracking·mapping·relocalization·loop closure에 공통 사용하고 자동 초기화, covisibility graph, pose-graph 최적화와 keyframe 생존/제거 정책을 적용한다. NewCollege, TUM RGB-D, KITTI의 27 시퀀스로 평가했다.

**확인된 결과:** IEEE 초록은 27개 공개 시퀀스에서 기존 monocular SLAM보다 높은 성능을 보고한다. 본문 결론은 소형 실내에서 오차가 통상 1 cm 미만, 대형 야외 정합에서는 수 m 규모라고 기술한다.

**SASL과의 관계:** 단안 시각 SLAM, loop closure, 야외 KITTI 결과는 SASL 시각 항법 분석과 인접하지만 SASL의 스테레오 거리·GNSS 기준점 정확도를 입증하지 않는다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.1109/TRO.2015.2463671)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 28

## 서지 링크

- [10.1109/tro.2015.2463671](https://doi.org/10.1109/tro.2015.2463671)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

