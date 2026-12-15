---
색상그룹: "참고문헌보강"
paper_id: "WS-146"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2013
venue_year: "Robotics: Science and Systems IX. Robotics: science and systems foundation, Berlin, Germany, 2013"
title: "Keyframe-based visual-inertial SLAM using nonlinear optimization"
author_hint: "Leutenegger S; Furgale P; Rabaud V; Chli M; Konolige K; Siegwart R"
doi: "10.15607/rss.2013.ix.037"
source_url: "https://doi.org/10.15607/RSS.2013.IX.037"
citation_sources:
  - "WS-101 refs 41"
summary_access_level: "official proceedings full text"
summary_source_url: "https://www.roboticsproceedings.org/rss09/p37.pdf"
summary_source_locator: "https://www.roboticsproceedings.org/rss09/p37.pdf"
summary_coordinate_frames: "본문은 두 스테레오 카메라 프레임 C0/C1, IMU frame S, world frame W를 명시한다. 축 방향/handedness는 이 요약에서 확인되지 않았다."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Keyframe-based visual-inertial SLAM using nonlinear optimization

**인용 서지:** Leutenegger S; Furgale P; Rabaud V; Chli M; Konolige K; Siegwart R. *Robotics: Science and Systems IX. Robotics: science and systems foundation, Berlin, Germany*, 2013.

## 논문 내용 요약

**연구 질문:** 시각·관성 원시 측정을 tightly coupled 비선형 최적화로 융합해 정확도와 강건성을 높이면서 실시간 SLAM을 유지할 수 있는가?

**방법과 평가:** IMU error term과 landmark reprojection error로 joint probabilistic cost를 만들고 keyframe을 사용해 오래된 상태를 부분 marginalize, 최적화 창을 제한한다. vision-only 및 loosely coupled VI 방식과 accuracy·robustness를 비교한다.

**확인된 결과:** RSS 초록은 tightly coupled 방식이 비교 대상보다 정확도와 강건성에 이점이 있다고 보고한다.

**SASL과의 관계:** 스테레오-IMU SLAM은 SASL의 영상·관성 항법과 직접 인접하다. 논문 좌표 프레임을 SASL frame contract로 바로 전용할 수는 없다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.roboticsproceedings.org/rss09/p37.pdf)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 41

## 서지 링크

- [10.15607/rss.2013.ix.037](https://doi.org/10.15607/rss.2013.ix.037)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

