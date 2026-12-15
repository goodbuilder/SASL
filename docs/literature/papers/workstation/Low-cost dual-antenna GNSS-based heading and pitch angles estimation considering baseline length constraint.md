---
색상그룹: "위성항법기준선비교"
paper_id: "WS-107"
type: literature-paper-node
track: "Workstation"
list_status: "focused-comparator"
review_status: "publisher metadata, abstract, baseline-length model, and vehicle-test excerpts checked; full text not fully reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2025
venue_year: "Measurement, 2025, 239, Article 115492"
title: "Low-cost dual-antenna GNSS-based heading and pitch angles estimation considering baseline length constraint"
author_hint: "Ding et al."
doi: "10.1016/j.measurement.2024.115492"
source_url: "https://www.sciencedirect.com/science/article/pii/S0263224124013770"
tags:
  - literature-paper
  - workstation
  - focused-comparator
  - gps-baseline-yaw
  - direct
---

# Low-cost dual-antenna GNSS-based heading and pitch angles estimation considering baseline length constraint

**저자·출판:** Wei Ding, Wei Sun, Huifang Yan, Wanqiu Li, Yang Jiang, Yang Gao. *Measurement*, 239, Article 115492 (2025). [DOI](https://doi.org/10.1016/j.measurement.2024.115492)

## 연구 질문과 방법

Ding et al.은 저가 dual-antenna GNSS로 차량 heading과 pitch를 추정할 때, survey 또는 기구 설계로 아는 두 안테나 간 baseline length를 integer ambiguity resolution의 nonlinear prior로 사용하면 해가 개선되는지를 시험한다. 차량 전진 방향과 정렬한 rigid baseline의 carrier-phase coordinates를 먼저 추정하고, 그 길이 제약으로 ambiguity 후보를 강화한 다음 baseline attitude angles를 산출한다. 논문 highlights에 따르면 별도의 stationary base station이나 보조 attitude sensor가 필요하지 않다.

## 실험과 주요 결과

평가는 off-the-shelf 저가 GNSS receiver와 antenna를 단 실차 주행 실험으로 이루어졌다. 궤적에는 정차와 동적 구간, open-sky와 dense-community 환경이 포함된다. Publisher abstract는 기존 baseline-length constraint 미사용 classical method 대비 attitude-angle accuracy가 조건에 따라 16.7%–84.0% 개선됐고, ambiguity-fixed 해의 attitude error는 대부분 5° 미만이었다고 보고한다. 해당 성능 요약은 abstract와 차량 실험 발췌에서 확인했으며, 전문 전체의 상세 조건·통계는 별도 검토가 필요하다.

## SASL 방법과의 직접 비교

**공통점:** 두 방법 모두 GNSS baseline으로부터 vehicle/camera yaw에 관련된 방향을 얻으며, baseline geometry와 measurement noise가 결과에 중요하다.

**핵심 차이:** Ding et al.의 알려진 baseline length는 carrier-phase integer ambiguity를 해결하기 위한 제약이다. 안테나 baseline은 차량 종축으로 놓여 그 벡터에서 heading/pitch를 계산한다. SASL은 baseline 길이를 ambiguity prior로 사용하지 않고, 수평 GNSS position delta의 azimuth에서 카메라 전방에 직각인 두 yaw 후보를 만든 다음 Pixhawk yaw로 branch를 택한다. 따라서 SASL의 ±90°는 baseline 길이 제약이 아니라 baseline-to-camera 장착 가정이다.

이 논문은 SASL의 GPS 위치 잡음, baseline 길이 변화, P1/P2 attitude branch disagreement가 성능에 미치는 영향을 설명하는 주변 근거다. Carrier-phase precision 결과나 5° 미만 attitude error를 SASL position error에 직접 대입할 수는 없다.

## 주제 관계

- [[Workstation - GNSS baseline yaw and camera geometry|Workstation — GNSS baseline yaw and camera geometry]]
