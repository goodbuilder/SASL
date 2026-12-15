---
색상그룹: "참고문헌보강"
paper_id: "WS-159"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2022
venue_year: "IEEE Trans Intell Transp Syst., 2022"
title: "G-VIDO: a vehicle dynamics and intermittent GNSS-aided visual-inertial state estimator for autonomous driving"
author_hint: "Xiong L; Kang R; Zhao J; Zhang P; Xu M; Ju R; et al."
doi: "10.1109/tits.2021.3107873"
source_url: "https://doi.org/10.1109/TITS.2021.3107873"
citation_sources:
  - "WS-101 refs 54"
summary_access_level: "official abstract index (TRID)"
summary_source_url: "https://trid.trb.org/View/2005899"
summary_source_locator: "https://trid.trb.org/View/2005899"
summary_coordinate_frames: "global coordinate system을 명시하지만 frame의 축·원점은 not checked."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# G-VIDO: a vehicle dynamics and intermittent GNSS-aided visual-inertial state estimator for autonomous driving

**인용 서지:** Xiong L; Kang R; Zhao J; Zhang P; Xu M; Ju R; et al. *IEEE Trans Intell Transp Syst.*, 2022.

## 논문 내용 요약

**연구 질문:** GNSS 상태가 변하는 자율주행차에서 monocular VIO의 퇴화 운동과 누적 drift를 차량 동역학 및 간헐 GNSS로 완화할 수 있는가?

**방법과 평가:** 2-DoF 차량 동역학 preintegration과 optimization constraint를 추가하고, GNSS를 frame transform 및 sliding-window 제약에 사용한다. GNSS anomaly detection을 넣고 여러 GNSS 상태의 실험으로 평가한다.

**확인된 결과:** TRID에 실린 초록은 GNSS가 있을 때 RMSE 30 cm 미만의 위치를 보고하고, 초기화·local odometry가 여러 최신 VIO보다 나았다고 서술한다.

**SASL과의 관계:** 차량 동역학+간헐 GNSS+VIO 결합은 SASL의 항법 융합과 주제상 관련되나 차량 운동 가정은 항공기와 다르다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://trid.trb.org/View/2005899)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 54

## 서지 링크

- [10.1109/tits.2021.3107873](https://doi.org/10.1109/tits.2021.3107873)

## 검토 범위

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

