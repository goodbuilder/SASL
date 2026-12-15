---
색상그룹: "참고문헌보강"
paper_id: "WS-148"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2018
venue_year: "2018 IEEE/CVF conference on computer vision and pattern recognition, 2018"
title: "ICE-BA: Incremental, consistent and efficient bundle adjustment for visual-inertial SLAM"
author_hint: "Liu H; Chen M; Zhang G; Bao H; Bao Y"
doi: "10.1109/cvpr.2018.00211"
source_url: "https://doi.org/10.1109/CVPR.2018.00211"
citation_sources:
  - "WS-101 refs 43"
summary_access_level: "official proceedings abstract and full text"
summary_source_url: "https://openaccess.thecvf.com/content_cvpr_2018/html/Liu_ICE-BA_Incremental_Consistent_CVPR_2018_paper.html"
summary_source_locator: "https://openaccess.thecvf.com/content_cvpr_2018/html/Liu_ICE-BA_Incremental_Consistent_CVPR_2018_paper.html"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# ICE-BA: Incremental, consistent and efficient bundle adjustment for visual-inertial SLAM

**인용 서지:** Liu H; Chen M; Zhang G; Bao H; Bao Y. *2018 IEEE/CVF conference on computer vision and pattern recognition*, 2018.

## 논문 내용 요약

**연구 질문:** VI-SLAM에서 짧은 슬라이딩 윈도우의 계산 병목을 줄이고, loop closure 시 visual·IMU 제약이 전역적으로 일관되게 최적화되도록 할 수 있는가?

**방법과 평가:** ICE-BA는 이전 최적화 중간 결과를 증분 재사용하는 solver를 만들고, 윈도우 marginalization bias와 loop constraint 간 충돌을 해결한다. 기존 방법과 정확도·계산 효율을 비교한다.

**확인된 결과:** CVF 초록은 다른 방법보다 위치 오차가 낮고 10배 넘는 속도 향상을 실험에서 얻었다고 보고한다.

**SASL과의 관계:** 시각-관성 SLAM의 실시간 최적화는 SASL 항법과 직접 인접하다. 논문 평가자료가 SASL의 계산 플랫폼·센서 특성을 재현하지는 않는다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://openaccess.thecvf.com/content_cvpr_2018/html/Liu_ICE-BA_Incremental_Consistent_CVPR_2018_paper.html)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 43

## 서지 링크

- [10.1109/cvpr.2018.00211](https://doi.org/10.1109/cvpr.2018.00211)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

