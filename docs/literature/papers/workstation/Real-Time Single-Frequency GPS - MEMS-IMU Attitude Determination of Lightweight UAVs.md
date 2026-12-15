---
색상그룹: "위성항법기준선비교"
paper_id: "WS-103"
type: literature-paper-node
track: "Workstation"
list_status: "focused-comparator"
review_status: "publisher metadata, abstract, GPS attitude baseline method, and evaluation sections checked"
review_stage: selected_sections
zotero_match_status: no_match
year: 2015
venue_year: "Sensors, 2015, 15(10), 26212–26235"
title: "Real-Time Single-Frequency GPS/MEMS-IMU Attitude Determination of Lightweight UAVs"
author_hint: "Eling, Klingbeil & Kuhlmann"
doi: "10.3390/s151026212"
source_url: "https://www.mdpi.com/1424-8220/15/10/26212"
tags:
  - literature-paper
  - workstation
  - focused-comparator
  - gps-baseline-yaw
  - direct
---

# Real-Time Single-Frequency GPS/MEMS-IMU Attitude Determination of Lightweight UAVs

**저자·출판:** Christian Eling, Lasse Klingbeil, Heiner Kuhlmann. *Sensors*, 15(10), 26212–26235 (2015). [DOI](https://doi.org/10.3390/s151026212)

## 연구 질문과 방법

이 논문은 무게 5 kg 이하·크기 1.5 m 이하의 lightweight UAV에서 direct georeferencing과 real-time attitude heading reference를 저가 센서 조합으로 제공할 수 있는지를 다룬다. 주된 추정량은 UAV의 roll/pitch/yaw 및 position이다. 두 onboard GPS receiver의 단일 주파수 L1 carrier phase로 baseline을 만들고, MEMS IMU, calibrated magnetometer, 3D GPS position을 16-state error-state Kalman filter에서 결합한다.

처리 순서는 SASL의 단순 baseline-azimuth 방식과 다르다. Position/IMU/magnetometer filter가 근사 attitude를 먼저 내고, 이 값을 baseline carrier-phase float ambiguity와 integer ambiguity resolution의 prior로 사용한다. Modified LAMBDA 탐색과 ambiguity-function 검사로 fixed baseline을 얻은 뒤 다시 attitude filter에 넣는다. GPS loss가 길어지면 position/velocity 출력을 멈추고 IMU/magnetometer attitude-only 모드로 바꾼다 (§2–4).

## 실험과 주요 결과

작은 UAV에 허용되는 약 1 m baseline을 전제로, sub-centimeter baseline 좌표와 신속한 integer ambiguity resolution이 sub-degree attitude에 중요하다고 설명한다. Flight tests에서 navigation-grade INS와 attitude를 비교했으며, 저자 초록은 roll/pitch 약 0.05°, yaw 약 0.2° 오차와 single-frequency baseline ambiguity의 순간 해결률 90% 초과를 보고한다. 이 값은 논문이 사용한 센서 구성·비행 시험 조건의 결과이지 다른 GPS 수신기나 장착 상태의 보장값이 아니다.

## SASL 방법과의 직접 비교

**공통점:** 두 연구 모두 P1/P2에 해당하는 GNSS receiver baseline에서 yaw 관련 정보를 얻고, camera/vehicle heading과 관계를 이용한다.

**차이:** Eling et al.은 carrier-phase raw observable과 integer ambiguity를 사용해 baseline vector를 자세 측정치로 추정하고, 그것을 IMU/magnetometer 및 position 측정과 계속 융합한다. SASL의 PIXHAWK_RP_GPS_BASELINE_YAW는 GNSS 위치 차에서 horizontal azimuth를 계산해 카메라 전방 ±90° 후보를 만든 뒤 Pixhawk yaw로 branch를 선택한다. 이 SASL method stage는 carrier-phase ambiguity를 풀거나 roll/pitch/magnetometer를 EKF에 융합하지 않으며, stereo target triangulation을 이 논문이 검증하지도 않는다.

Eling의 성능 수치는 “GPS baseline yaw가 잘 될 수 있다”는 배경 사례로 인용할 수 있지만, SASL의 baseline–camera 직각 장착 편차나 branch-selection 정확도 근거로 일반화하면 안 된다. 실제 SASL 장착 geometry와 attitude reference를 사용한 독립 측정이 필요하다.

## 주제 관계

- [[Workstation - GNSS baseline yaw and camera geometry|Workstation — GNSS baseline yaw and camera geometry]]
