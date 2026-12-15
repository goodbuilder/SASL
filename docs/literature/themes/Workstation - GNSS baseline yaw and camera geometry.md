---
색상그룹: "위성항법기준선비교"
theme_id: "WS-GNSS-BASELINE-YAW"
type: literature-theme
track: "Workstation"
tags:
  - literature-theme
  - workstation-theme
  - gps-baseline-yaw
  - graph-overview
---

# Workstation — GNSS baseline yaw와 카메라 기하

**범위:** GNSS baseline 위치·방위와 안테나 장착각으로 vehicle/camera yaw를 정하거나, GNSS/INS 정보를 camera pose 또는 stereo extrinsic calibration에 결합하는 연구. SASL Workstation의 PIXHAWK_RP_GPS_BASELINE_YAW 방법과 12편 focused comparison을 묶는다.

## SASL 측정 방법의 좌표 계약

- GNSS 위치 차이 P1→P2는 local NED [north, east, down], 단위 m다.
- 수평 baseline 방위각은 wrap360(deg(atan2(east,north)))이며 North=0°, 시계 방향이 양수다.
- 카메라 전방 yaw 후보는 baseline azimuth ±90°다. P1/P2 Pixhawk yaw 기준까지의 wrapped angular error 평균이 작은 branch를 고르고, Reverse는 자동 branch를 뒤집는다.
- P1/P2 위치 프레임과 attitude 입력은 다른 계약이다. Pixhawk roll/pitch, body FRD, camera optical RDF, public baseline_center_frd를 서로 같은 축이나 필드로 취급하지 않는다.
- 90°는 P1→P2 GNSS baseline과 카메라 전방이 수직이라는 장착 가정이다. North 기준 절대 yaw가 90°라는 뜻이 아니다.

구현 근거: [baseline_yaw.py](../../apps/Workstation/workstation_core/baseline_yaw.py), [measurement_methods.py](../../apps/Workstation/workstation_core/measurement_methods.py), [geometry_resolver.py](../../apps/Workstation/measurement/geometry_resolver.py).

## 비교 문헌

[[Workstation - GPS baseline yaw 90 comparison]]에서 12편을 비교한다. 새 Workstation 논문 노드는 11개이며, 기존 Cross-track SIM-055 노트는 그대로 연결해 재사용한다.

## 비교 해석 경계

Dual-antenna GNSS 논문은 안테나 geometry로 navigation/body attitude를 구할 수 있고, 일부 stereo calibration 논문은 camera-to-camera 또는 camera-to-IMU transform을 추정한다. 어느 값도 자동으로 SASL의 camera-forward yaw branch와 같지 않다. 수치 각도를 직접 대조하기 전에 각 원문의 위치·자세 프레임, baseline 방향과 안테나 순서, body·camera 축, 단위 및 부호 convention을 확인한다.

## 논문 12편을 묶어 읽는 방법

[[Workstation - GPS baseline yaw 90 comparison]]의 12편은 동일한 응용 논문 10개가 아니라 세 방법 계열의 비교군이다.

- Baseline으로 플랫폼 heading/attitude를 구함: [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al.]], [[Real-Time Single-Frequency GPS - MEMS-IMU Attitude Determination of Lightweight UAVs|Eling et al.]], [[Low-cost dual-antenna GNSS-based heading and pitch angles estimation considering baseline length constraint|Ding et al.]], [[Research on Tightly Coupled Multi-Antenna GNSS - MEMS Single-Frequency Single-Epoch Attitude Determination in Urban Environment|Gao et al.]], [[Analysis of Attitude Determination Methods Using GPS Carrier Phase Measurements|Baroni & Kuga]]. 이들은 carrier-phase baseline이나 multi-antenna geometry를 이용해 플랫폼 attitude를 추정한다.
- 센서 기준축 또는 camera extrinsic을 추정: [[Angular Misalignment Calibration for Dual-Antenna GNSS - IMU Navigation Sensor|Kozlov & Kapralov]], [[Camera auto-calibration in GPS - INS - stereo camera integrated kinematic positioning and navigation system|Gopaul et al.]], [[A Two-Stage Scheme for Motion-based Extrinsic Calibration Between Monocular Cameras and GNSS - INS|Choe & Min]]. 이들의 출력은 GNSS/IMU와 camera 사이의 misalignment 또는 extrinsic calibration이다.
- GNSS와 지상 camera geometry를 연결: [[A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems|Wang et al.]]와 [[GNSS Aided Long-Range 3D Displacement Sensing for High-Rise Structures with Two Non-Overlapping Cameras|Zhang et al.]]. 이들은 outdoor stereo calibration 또는 비중첩 카메라의 구조물 변위 geometry를 다룬다. 실험 출력과 camera configuration은 각각의 비교 표에서 다시 확인한다.

가장 가까운 방법 요소는 Souza et al.의 dual-GNSS baseline heading 초기화다. 그러나 그 논문도 차량 global localization을 위한 요인 그래프의 한 입력이고, SASL의 ±90° camera-forward branch 선택이나 stereo 표적 위치 정확도를 검증하지 않는다. Zhang et al.은 지상 비중첩 카메라의 구조물 변위라는 적용 맥락이 가깝지만 stereo triangulation과 baseline–camera yaw branch는 다르다. Gao et al.과 Baroni & Kuga의 90°는 두 GNSS baseline 사이의 배치각이지 SASL의 baseline–camera 장착각이 아니다.

## SASL 방법이 실제로 정하는 것

현재 구현은 P1→P2 local NED 위치차 [north, east, down] m에서 수평 방위각을 계산하고, 그 방위각에 −90°와 +90°를 더한 두 yaw 후보를 만든다. P1/P2 Pixhawk yaw와의 wrapped absolute error를 각각 구해, 사용 가능한 기준값들의 평균 오차가 작은 후보를 자동 선택한다. 둘 중 하나의 yaw만 있으면 그 하나로 고르고, 둘 다 없으면 Auto는 준비되지 않는다. Reverse는 Auto 선택 뒤 branch를 뒤집는 명시적 override이며, 기준값이 모두 없을 때도 Reverse branch를 강제할 수 있다. 구현은 두 기준이 서로 다른 branch를 지지하는지와 두 점수 차이가 5°보다 작은지를 별도 표시한다.

이 절차는 **baseline과 camera-forward yaw 사이의 수평 90° 장착 관계를 가정하고 두 방향 중 branch를 고른다.** 장착각이 실제로 90°에서 벗어난 양을 추정하거나 camera–Pixhawk boresight를 보정하지 않는다. P1/P2 yaw가 모두 있으면 서로 다른 branch를 지지하는 불일치를 탐지할 수 있다. 한쪽만 있으면 그 한 표의 consensus 값은 true로 기록되므로 두 센서의 일치를 입증하지 않는다. Baseline 잡음은 선택 점수와 low-margin 여부에 영향을 줄 수 있다. Auto mode readiness는 유효 baseline과 사용 가능한 yaw reference가 필요하며, Reverse는 reference가 없어도 +90° branch를 강제할 수 있다. 선택 점수는 branch 선택 근거이지 선택 yaw의 불확실도나 표적 위치 정확도 자체가 아니다.

## 연구 질문과 판별 실험

문헌에서 이미 알려진 GNSS heading이나 multi-sensor extrinsic calibration 일반론만으로 이 방법의 기여를 설명하기 어렵다. SASL에서 분석할 고유 질문은 baseline 측정 잡음, P1/P2 yaw의 disagreement, 실제 baseline–camera 장착각 편차가 branch 선택·점수 여유와 최종 camera pose/표적 3D 위치에 어떤 영향을 주는가이다. Readiness는 baseline validity와 Auto/Reverse mode별 yaw-reference 조건으로 별도 보고한다.

시험에서는 알려진 baseline·camera 장착각을 따로 측정하고, baseline 길이와 P1/P2 yaw 품질을 바꾸며 Auto 선택·low-margin·consensus 상태를 기록해야 한다. 표적 위치를 독립 측량값과 비교할 때는 각 MeasurementAttempt의 baseline_center_frd 위치 성분 [forward, right, down]만 해당 시도의 camera pose/origin 변환으로 survey/world frame에 옮긴다. Range는 baseline-center 원점에서의 scalar norm이므로 별도 거리값으로 유지한다. 이 frame은 시도마다 고정되므로 여러 attempt의 출력값을 같은 world origin처럼 직접 빼지 않는다. P1/P2 attitude frame, body FRD, camera optical RDF, baseline-center FRD는 실험 로그와 분석에서 구분한다. 이 비교 문헌만으로 해당 성능이나 novelty가 입증되지는 않는다.

## 대표 근거 표

| 논문 | 방법·실험 및 확인 범위 | SASL과의 차이 |
|---|---|---|
| [[Localization for car-like vehicles using loosely coupled dual-GNSS integration]] | GNSS baseline azimuth와 알려진 antenna mounting angle로 vehicle yaw를 초기화하고 camera/IMU/GNSS factor graph에 넣는다. Real vehicle baseline은 1.0 m lateral; CARLA baseline은 longitudinal이며 90° 회전한 구성이다. Baseline initialization, sensor setup, evaluation sections까지 확인했다. | Baseline heading이라는 방법 요소가 가장 가깝지만, 출력은 vehicle localization이다. SASL의 baseline-perpendicular camera-yaw branch와 표적 위치를 검증하지 않는다. |
| [[GNSS Aided Long-Range 3D Displacement Sensing for High-Rise Structures with Two Non-Overlapping Cameras]] | Ground cameras의 inclinometer와 GNSS-surveyed position 또는 range를 사용해 비중첩 영상의 구조물 3D displacement를 결합한다. Method와 experiment sections를 확인했으며, 독립 reference instrument는 노트에 특정되지 않았다. | Ground-camera application 맥락이 가깝다. Stereo triangulation이나 baseline–camera ±90° branch와는 다르다. |


## 직접 인용 참고문헌

[[Workstation - Wang and Souza reference network]]에는 Souza et al. (WS-101)과 Wang et al. (SIM-055)의 전체 직접 참고문헌을 연결했다.

## GNSS 표적·센서 기반 보정 추가 비교

- [[UAV-Based 3D-Calibration of Thermal Cameras for Bat Flight Monitoring in Large Outdoor Environments|Happ et al. (2024)]]: UAV GPS와 영상 대응점으로 각 카메라 R,t를 구하고 DLT 삼각측량한다. 단일 표적 조준 대신 다수 위치를 사용한다.
- [[Rapid 3D Camera Calibration for Large-Scale Structural Monitoring|Bottalico et al. (2025)]]: IMU·레이저로 상대 외부 파라미터를 구성하며 몸체–광학 중심 오프셋을 고려한다. 실험실 변위 검증으로 야외 정확도를 대신하지 않는다.

SASL은 카메라별로 순차 정렬한다. `∠Dr–P1–P2=90°`에서 왼쪽을 조준한 뒤 Drone GNSS를 옮겨 `∠Dr–P2–P1=90°`에서 오른쪽을 조준한다. 양쪽을 baseline의 같은 편으로 맞추면 이상적인 수평 시선은 평행하다. 중앙점 공통 표적 조준과 혼동하지 않는다. [[Workstation - GPS baseline yaw 90 comparison#실제 설치·광학 정렬 절차]]를 따른다.
