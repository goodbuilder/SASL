---
색상그룹: "위성항법기준선비교"
paper_id: "WS-101"
type: literature-paper-node
track: "Workstation"
list_status: "focused-comparator"
review_status: "publisher metadata, abstract, baseline initialization, sensor setup, and evaluation sections checked"
review_stage: selected_sections
zotero_match_status: no_match
year: 2026
venue_year: "Discover Vehicles, 2026, 2(2), Article 2"
title: "Localization for car-like vehicles using loosely coupled dual-GNSS integration"
author_hint: "Souza, Gaspar, Fernandes & Bernardino"
doi: "10.1007/s44465-026-00004-5"
source_url: "https://link.springer.com/article/10.1007/s44465-026-00004-5"
tags:
  - literature-paper
  - workstation
  - focused-comparator
  - gps-baseline-yaw
  - direct
  - graph-overview
---

# Localization for car-like vehicles using loosely coupled dual-GNSS integration

**저자·출판:** Vinicius Souza, José Gaspar, João F. P. Fernandes, Alexandre Bernardino. *Discover Vehicles*, 2, Article 2 (2026). [DOI](https://doi.org/10.1007/s44465-026-00004-5)

## 연구 질문과 방법

이 연구의 질문은 raw carrier-phase에 접근할 수 없는 저가 GNSS 수신기 두 대와 camera–IMU를 느슨하게 결합해 차량의 global pose를 초기화하고 추정할 수 있는가이다. 두 receiver의 위치 차에서 baseline 방향을 얻고, 차량 body frame에서 survey된 receiver 간 장착각을 빼 초기 yaw를 계산한다. Baseline은 IMU의 수직축과 평행하지 않고 차량이 upright하다는 기하 조건에서 yaw가 유일하게 정해진다 (§4.3.2).

그 yaw 초기값과 두 안테나 위치의 평균으로 초기 vehicle pose를 만들고, 이후 camera feature, IMU pre-integration, 두 개의 processed GNSS position factor를 Ceres 기반 factor graph에서 결합한다 (§4.2–4.3.2). 따라서 dual-GNSS baseline은 초기화에 쓰일 뿐 아니라 각 receiver의 lever arm을 포함한 위치 factor를 통해 전체 pose estimation에도 참여한다. 논문은 carrier-phase integer ambiguity를 직접 풀지 않는 loosely coupled 설계를 선택한다.

## 실험과 주요 결과

센서 구성은 차량 좌우에 둔 약 1.0 m baseline의 두 receiver와 전방 camera–IMU다. 시뮬레이션은 CARLA에서 수행했으며, 실제 300 m 주차장 loop 주행은 평균 약 10 km/h, RTK-GNSS ground truth와 비교했다. CARLA 구성에서는 receiver baseline을 차량 종축에 두어 실차 좌우 배치와 90° 차이가 나도록 했다 (§3, §5–6).

CARLA의 2분 주행에서 위치 noise 표준편차를 0.5 m로 두었을 때 dual-GNSS는 single-GNSS 대비 peak 2D position error를 약 9 m에서 5 m로, peak orientation error를 0.10 rad에서 0.05 rad로 줄였다. 별도 baseline/noise sweep에서는 짧은 baseline과 높은 noise에서 dual-GNSS가 오히려 나빠질 수 있었고, 2 m baseline 및 높은 noise 예에서는 orientation RMSE가 single 약 1.02 rad, dual 약 0.72 rad였다 (§5.1–5.2). 이는 dual receiver의 이점이 baseline/noise 비에 좌우된다는 저자 결과다.

실차에서는 dual-GNSS의 전체 orientation RMSE가 가장 좋은 single-GNSS 설정보다 약 33% 낮았지만, 초기 약 20초 이후에는 single/dual 오차가 비슷해졌다. GNSS receiver별 오차가 서로 다른 구간이 있어 두 번째 안테나가 큰 일부 위치 오차를 완화했지만, 해당 한 번의 주행이 다양한 도시·속도·수신 조건을 검증하지는 않는다 (§6.1–6.2).

## SASL 방법과의 직접 비교

**공통점:** 두 방법 모두 antenna baseline 위치 차에서 yaw 방향 정보를 얻고, baseline geometry가 충분히 길고 정확해야 한다는 점을 다룬다. 특히 Souza et al.은 단일 GNSS 이동 방향으로 초기 heading을 계산할 때 생기는 정차·저속·회전 문제를 dual baseline으로 보완하려 한다.

**차이:** Souza et al.은 알려진 안테나 장착 offset을 빼 하나의 차량 yaw 초기값을 정한 뒤 vehicle localization factor graph에 넣는다. SASL은 P1→P2 azimuth에서 카메라 전방의 두 수직 후보를 만들고 사용 가능한 P1/P2 Pixhawk yaw의 평균 wrapped angular error가 작은 branch를 고른다. 이는 GNSS baseline의 carrier phase 처리나 yaw 자체의 연속 추정이 아니라, stereo measurement pose를 구성하기 위한 branch 선택이다. Souza의 output도 차량 global pose이지 stereo 표적 위치가 아니다.

**이 note로 뒷받침할 수 있는 점:** dual-GNSS heading 초기화가 visual–inertial–GNSS localization의 초기 조건으로 쓰일 수 있고, 정확도는 baseline 길이와 receiver noise에 민감하다는 방법 비교 근거다. 이를 SASL의 90° 장착 가정 정확도, Pixhawk yaw branch 성능, stereo target-position accuracy의 검증으로 인용할 수는 없다. 해당 항목은 SASL의 baseline 잡음·장착각 오차·P1/P2 yaw disagreement를 별도 시험해야 한다.

## 주제 관계

- [[Workstation - GNSS baseline yaw and camera geometry|Workstation — GNSS baseline yaw and camera geometry]]


## Workstation 참고문헌 네트워크

이 기존 논문 노드는 [[Workstation - Wang and Souza reference network]]에서 재사용하며 중복 노트를 만들지 않았다.
