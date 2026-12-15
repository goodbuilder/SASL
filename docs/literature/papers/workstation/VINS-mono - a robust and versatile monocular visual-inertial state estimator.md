---
색상그룹: "참고문헌보강"
paper_id: "WS-122"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2018
venue_year: "IEEE Trans Rob., 2018"
title: "VINS-mono: a robust and versatile monocular visual-inertial state estimator"
author_hint: "Qin T; Li P; Shen S"
doi: "10.1109/tro.2018.2853729"
source_url: "https://doi.org/10.1109/TRO.2018.2853729"
citation_sources:
  - "WS-101 refs 14"
summary_access_level: "author repository full text"
summary_source_url: "https://arxiv.org/abs/1708.03852"
summary_source_locator: "https://arxiv.org/abs/1708.03852"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# VINS-mono: a robust and versatile monocular visual-inertial state estimator

**인용 서지:** Qin T; Li P; Shen S. *IEEE Trans Rob.*, 2018.

## 논문 내용 요약

**연구 질문:** 단안 카메라와 저가 IMU만으로 다양한 환경에서 초기화·외부보정·루프 폐쇄를 포함한 안정적인 6-DoF 상태추정을 구현할 수 있는가?

**방법과 평가:** 슬라이딩 윈도우의 시각 특징과 IMU 사전적분을 tightly coupled 비선형 최적화로 결합한다. 초기화·실패 복구, 루프 검출, 4-DoF pose-graph 최적화를 포함하며 공개 데이터와 실제 실험, MAV 폐루프 비행으로 검증한다.

**확인된 결과:** 저자 초록은 공개 자료·실험에서 최신 기법과 비교하고 MAV의 폐루프 자율비행을 수행했다고 보고한다. 특정 오차 수치는 초록에서 제시하지 않는다.

**SASL과의 관계:** 단안 VIO와 MAV 비행 검증은 SASL UAV 항법과 연구 주제가 인접하다. SASL 장비에서 성능이 재현되는지는 별도 평가가 필요하다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://arxiv.org/abs/1708.03852)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 14

## 서지 링크

- [10.1109/tro.2018.2853729](https://doi.org/10.1109/tro.2018.2853729)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

