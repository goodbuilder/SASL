---
색상그룹: "위성항법기준선비교"
paper_id: "WS-105"
type: literature-paper-node
track: "Workstation"
list_status: "focused-comparator"
review_status: "publisher metadata, abstract, misalignment model, simulation, and experimental results checked"
review_stage: selected_sections
zotero_match_status: no_match
year: 2023
venue_year: "Sensors, 2023, 23(1), 77"
title: "Angular Misalignment Calibration for Dual-Antenna GNSS/IMU Navigation Sensor"
author_hint: "Kozlov & Kapralov"
doi: "10.3390/s23010077"
source_url: "https://www.mdpi.com/1424-8220/23/1/77"
tags:
  - literature-paper
  - workstation
  - focused-comparator
  - gps-baseline-yaw
  - direct
---

# Angular Misalignment Calibration for Dual-Antenna GNSS/IMU Navigation Sensor

**저자·출판:** Alexander Kozlov, Fedor Kapralov. *Sensors*, 23(1), 77 (2023). [DOI](https://doi.org/10.3390/s23010077)

## 연구 질문과 추정량

저가 MEMS IMU의 계측축과 dual-antenna GNSS baseline이 설치된 차량 body 기준 사이에 남는 소각도 misalignment를, 기준 장비를 이용한 장시간 정렬 없이 추정할 수 있는가? 저자들은 세 성분의 3D 회전 misalignment를 navigation error-state 추정에 포함하고, 설치 후에도 GNSS/IMU 운용 중 이를 더 세밀하게 추정할 가능성을 제안한다.

## 방법과 관측 조건

- 두 GNSS 안테나의 lever arm은 carrier body frame에서 알려져 있다고 가정한다. 서론은 dual-antenna carrier-phase baseline이 자세 관측을 줄 수 있다는 일반 원리를 설명하지만, 이 논문의 실제 loosely coupled estimator는 **GNSS position solution과 Doppler-derived velocity**를 사용한다. 저자들은 raw carrier-phase ambiguity processing을 이 작업의 구현으로 제시하지 않고 향후 확장 가능성으로 남긴다. IMU는 baseline geometry만으로 관측되지 않는 회전 성분과 연속 운동 정보를 보완한다.
- 저자들은 GNSS 위치와 Doppler 기반 속도 잔차를 사용하는 loosely coupled GNSS/INS Kalman 추정식을 확장한다. 상태는 위치·속도·자세와 관성 오차, GNSS/IMU timing delay, 세 개의 misalignment angles를 포함하는 23차원 벡터다. 각 안테나의 위치·속도 timing offset과 gyro 적분 지연이 작아도 이를 추정 모델에서 다뤄야 한다고 설명한다.
- 안테나 lever arm 두 개가 서로 비례하는 배치이면 세 misalignment 성분을 모두 식별하기 어렵다. 저자들은 두 안테나 위치, 회전 궤적의 excitation, attitude integration 정확도를 observability 조건으로 다룬다.
- 수치 실험의 대표 조건은 약 1 m lever arm, 약 3° misalignment, 초기 자세 오차 약 1°, GNSS velocity bias 1 cm/s 및 timing delay 약 10 ms다. 이는 실험 결과가 아니라 알고리즘을 시험하기 위해 설정한 시뮬레이션 값이다.

## 실험과 주요 결과

실험 장치는 두 GNSS 안테나와 6-DoF MEMS IMU를 한 판에 고정해 손으로 회전시킨다. Javad Prego 수신기는 10 Hz, iSense AIST-350 IMU는 250 Hz로 기록했다. 두 시험 각각 4분 initial alignment 뒤 세 종류의 회전 구간을 약 6분씩 수행하고, 구간 사이에는 약 4분 정지했다. 저자들은 일정한 90° 회전 네 번을 반복하는 maytagging과 두 수직축을 위상차를 두고 동시에 움직이는 conical rotation을 비교했다. 수치 결과에서 conical motion은 추정오차 공분산을 지속적으로 낮췄지만 maytagging은 같은 수렴 특성을 보이지 않았다.

두 실제 시험의 결과는 시뮬레이션과 일치했고 최종 추정 misalignment 표준편차는 0.25° 이하로 보고됐다. 다만 lever arm이 한 직선 위에 있어 third misalignment parameter κ₃는 식별되지 않았고, 실제 misalignment의 독립 ground truth도 없어 이 값은 외부 각도 기준에 대한 실제 오차가 아니라 추정된 불확실도다. 출처 범위: [publisher article](https://www.mdpi.com/1424-8220/23/1/77), [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC9824128/), §§2.4, 3.4, 4–5.

## SASL Workstation 방법과의 차이

공통점은 dual-GNSS antenna baseline과 IMU attitude를 이용한다는 점이다. Kozlov & Kapralov는 알려진 antenna-to-body geometry와 반복적인 3D 회전으로 GNSS reference/body와 IMU instrumental axes 사이의 full 3D misalignment를 추정한다. SASL의 PIXHAWK_RP_GPS_BASELINE_YAW는 P1→P2 수평 azimuth에서 camera-forward yaw 후보 azimuth ±90°를 만들고, 사용 가능한 P1/P2 Pixhawk yaw와의 wrapped error로 branch 하나를 선택한다. SASL 단계는 3D boresight나 baseline-to-camera 장착각을 추정하지 않으며, 이 논문도 stereo 카메라 pose나 target triangulation을 검증하지 않는다.

## 적용 범위와 한계

이 방법은 GNSS가 양호하고 안테나 lever arm이 알려진 환경에서, misalignment를 관측할 만큼 다양한 회전이 가능한 GNSS/INS 플랫폼을 대상으로 한다. 저자들은 millisecond-level timing, gyro phase delay, INS error-equation에 부합하는 적분을 중요 조건으로 들며, 실제 misalignment ground truth 확보와 더 많은 시험이 후속 과제라고 밝힌다. 따라서 논문은 SASL의 branch 선택 성능을 입증하는 자료가 아니라, baseline-attitude와 별도의 3D sensor alignment 문제를 구분하는 비교 근거다.

## 주제 관계

- [[Workstation - GNSS baseline yaw and camera geometry|Workstation — GNSS baseline yaw and camera geometry]]
