---
색상그룹: "위성항법기준선비교"
type: literature-comparison
track: "Workstation"
comparator_count: 12
checked: 2026-10-29
tags:
  - workstation
  - gps-baseline-yaw
  - graph-overview
---

# Workstation — GPS baseline yaw 90°와 가까운 논문 12편

비교 기준은 Workstation 측정 방법인 **PIXHAWK_RP_GPS_BASELINE_YAW**다. 이 12편은 GNSS baseline yaw·카메라 geometry라는 방법 요소의 유사성으로 고른 비교군이며, 열두 편 모두 지상 카메라로 표적 위치를 측정하는 응용 논문이라는 뜻은 아니다. 기본 Workstation 30편·발견 후보 70편 목록에 더한 별도 묶음으로, 새 Workstation 논문 노드 11개와 기존 Simulation 노드 SIM-055를 연결했다.

## 먼저 구분할 SASL의 90°

P1→P2 GNSS 위치 차이는 local NED의 [north, east, down], 단위 m로 다룬다. 수평 baseline 방위각은 $θ_b=wrap360(deg(atan2(east,north)))$이며, North가 0°이고 시계 방향으로 증가한다. 카메라 전방 yaw 후보는 $θ_b−90°$와 $θ_b+90°$다. 두 후보 중 P1/P2에서 얻은 Pixhawk yaw 기준과 평균 wrapped angular error가 더 작은 쪽을 고른다. Reverse는 자동 선택된 branch를 뒤집는다. Roll/Pitch 입력과 GPS 위치의 좌표 계약은 분리되어 있다.

따라서 이 90°는 **P1→P2 baseline과 카메라 전방 사이가 수직이라는 장착 가정**이다. 전역 방위각이 90°라는 뜻은 아니다. body FRD, camera optical RDF, public baseline_center_frd도 서로 같은 필드로 간주하지 않는다.

SASL 구현: [baseline_yaw.py](../../apps/Workstation/workstation_core/baseline_yaw.py), [measurement_methods.py](../../apps/Workstation/workstation_core/measurement_methods.py), [geometry_resolver.py](../../apps/Workstation/measurement/geometry_resolver.py).

### 실제 설치·광학 정렬 절차

운영자는 Telemetry Radio로 연결된 `Drone` Pixhawk의 GNSS를 사용해 **카메라를 한 대씩 순서대로 정렬**한다.

1. Drone GNSS를 `∠Dr–P1–P2 = 90°`가 되도록 배치하고 정지시킨다. 꼭짓점은 P1이다. 왼쪽 카메라를 조정해 Drone GNSS가 영상 중앙 라인에 오도록 맞춘다.
2. 왼쪽 정렬을 유지하고 Drone을 옮겨 `∠Dr–P2–P1 = 90°`가 되도록 배치한다. 꼭짓점은 P2다. 오른쪽 카메라를 같은 방식으로 조준한다.
3. 양쪽 모두 baseline의 같은 편을 바라보도록 확인한다. 이상적인 기준점·장착 가정에서 두 수평 시선은 평행하고 공통 yaw 사용과 일치한다.

중앙점 기준 선각은 참고 정보이며 이 순차 정렬의 목표각이 아니다. 중앙점 수직선 위의 한 공통 표적을 동시에 조준할 때 생기는 `atan(B/(2D))` 수렴각은 이 운영 절차에 적용되지 않는다. GNSS 기준점·클릭점 차이와 명목 장착 관계는 유지하는 가정으로 기록한다. Drone GNSS는 설치 기준이고 runtime yaw selector의 필수 입력이나 독립 정답은 아니다. 자세한 절차는 [운영 문서](../../apps/Workstation/docs/ui/01_USER_WORKFLOW.md#baseline-yaw90-physical-alignment-procedure)를 따른다.

Drone Rotation/Multi-view는 다양한 위치에서 충분히 정지·안정화한 표적을 Capture하는 조건이다. 따라서 이동 표적의 시간 불일치를 이 운영의 주요 결함으로 보지 않는다. 배치 다양화는 이미 수행하며, 별도 평가 위치 제외 및 outlier 제외는 기록 가능한 분석 선택지다. 카메라–Pixhawk 장착 관계는 명목값과 같다고 가정한다.

### 실제 branch selector가 하는 일

입력은 P1→P2 baseline의 horizontal NED 성분과 P1/P2에서 이용 가능한 Pixhawk yaw reference다. 수평 baseline 방위각에서 −90°와 +90°를 각각 더해 camera-forward 후보를 만들고, 각 후보와 사용 가능한 yaw reference 사이의 absolute wrapped angular error를 계산한다. 기준값이 둘 다 있으면 같은 가중치로 평균해 더 작은 쪽을 고른다. 한쪽만 있으면 그 기준 하나로 선택한다.

Auto mode는 yaw reference가 전혀 없으면 준비되지 않는다. Reverse는 reference가 있으면 Auto가 고른 branch를 뒤집고, reference가 없을 때는 +90° branch를 명시적으로 강제한다. 두 reference의 선호 branch가 다르면 disagreement를 남기며, 두 branch score 차이가 5° 미만이면 low-margin으로 표시한다. 한 reference만 있을 때 기록되는 consensus=true는 두 yaw source의 합의를 뜻하지 않는다.

따라서 이 절차의 결과는 **가정된 수직 장착에서 두 camera-yaw branch 중 선택된 방향**이다. 실제 mount angle 오차, camera–Pixhawk boresight, GNSS carrier-phase integer ambiguity를 추정하지 않는다. Branch score는 yaw 선택 근거이며, 그 자체로 yaw 불확실도나 표적 위치 정확도를 나타내지 않는다.

## 12편의 유사성은 세 가지 문제에 나뉜다

| 연구 묶음 | 추정하는 값과 baseline의 역할 | 검증 근거 | SASL과의 관계 |
|---|---|---|---|
| Platform heading/attitude — [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza]], [[Real-Time Single-Frequency GPS - MEMS-IMU Attitude Determination of Lightweight UAVs|Eling]], [[Low-cost dual-antenna GNSS-based heading and pitch angles estimation considering baseline length constraint|Ding]], [[Research on Tightly Coupled Multi-Antenna GNSS - MEMS Single-Frequency Single-Epoch Attitude Determination in Urban Environment|Gao]], [[Analysis of Attitude Determination Methods Using GPS Carrier Phase Measurements|Baroni & Kuga]] | GNSS baseline 또는 여러 carrier-phase baselines를 이용해 차량·UAV·platform의 heading/attitude를 추정한다. Souza는 위치 baseline과 알려진 mount angle을 초기 yaw로 변환하고, 나머지 네 편은 carrier-phase baseline/ambiguity를 attitude estimation에 사용한다. | CARLA와 road test, UAV flight, 차량 baseline-length/urban test, 3-antenna attitude rig 등. 기준과 조건은 개별 논문별로 다르며 아래 상세 note를 따른다. | 이 중 Souza가 baseline-derived yaw라는 방법 조각에 가장 가깝다. 다섯 편 모두 출력은 platform attitude/pose이며 SASL target 3D location은 아니다. |
| Sensor alignment/extrinsic calibration — [[Angular Misalignment Calibration for Dual-Antenna GNSS - IMU Navigation Sensor|Kozlov & Kapralov]], [[Camera auto-calibration in GPS - INS - stereo camera integrated kinematic positioning and navigation system|Gopaul]], [[A Two-Stage Scheme for Motion-based Extrinsic Calibration Between Monocular Cameras and GNSS - INS|Choe & Min]] | GNSS antenna baseline과 IMU 사이 misalignment 또는 camera–IMU/GNSS·stereo camera 사이 extrinsic parameters를 추정한다. 일부 방법은 센서 운동과 반복 영상 관측을 이용한다. | 특수 회전, simulated/road trajectories, GPS/INS-stereo calibration data 등. 추정 파라미터와 reference availability는 각 paper note에 분리해 기록한다. | 이들은 6-DoF alignment/calibration 문제다. SASL의 yaw branch selector는 이 변환 전체를 최적화하거나 mount angle 오차를 추정하지 않는다. |
| Ground stereo/target displacement — [[A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems|Wang]], [[GNSS Aided Long-Range 3D Displacement Sensing for High-Rise Structures with Two Non-Overlapping Cameras|Zhang]] | Wang은 inclinometer와 거리/GNSS scale을 사용해 outdoor stereo relative extrinsic을 구하고 target movement/blade motion으로 검증한다. Zhang은 서로 다른 면을 보는 두 카메라와 E-N-H 공통 방위 기준으로 구조물 변위를 결합한다. | Wang은 micrometer translation target와 회전 blade, Zhang은 simulation 및 GNSS-surveyed camera/target geometry를 이용한 고층 구조물 displacement experiment를 포함한다. | 측정 장면과 표적 motion이 SASL에 가장 가까운 묶음이다. Wang의 주 기여는 calibration이고 Zhang은 non-overlapping geometry다. 두 논문 모두 SASL의 GNSS baseline-to-camera ±90° branch를 쓰지 않는다. |

### 어느 축에서 누가 가장 가까운가

| 비교 축 | 가장 가까운 논문 | 가까운 이유 | 아직 다른 점 |
|---|---|---|---|
| GNSS baseline으로 초기 yaw | [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al.]] | Antenna baseline 방향에서 알려진 mount angle을 빼 vehicle yaw를 초기화한다. | 차량 pose factor graph 초기화이며, SASL의 camera-forward ±90° branch 선택은 아니다. |
| Carrier-phase baseline attitude | [[Real-Time Single-Frequency GPS - MEMS-IMU Attitude Determination of Lightweight UAVs|Eling et al.]], [[Low-cost dual-antenna GNSS-based heading and pitch angles estimation considering baseline length constraint|Ding et al.]], [[Research on Tightly Coupled Multi-Antenna GNSS - MEMS Single-Frequency Single-Epoch Attitude Determination in Urban Environment|Gao et al.]], [[Analysis of Attitude Determination Methods Using GPS Carrier Phase Measurements|Baroni & Kuga]] | Dual/multi-antenna baseline과 carrier-phase ambiguities로 platform heading 또는 full attitude를 구한다. | Platform attitude가 목적이며, stereo target location이나 SASL의 antenna-to-camera mount assumption을 평가하지 않는다. |
| Camera–navigation alignment | [[Camera auto-calibration in GPS - INS - stereo camera integrated kinematic positioning and navigation system|Gopaul et al.]], [[Angular Misalignment Calibration for Dual-Antenna GNSS - IMU Navigation Sensor|Kozlov & Kapralov]], [[A Two-Stage Scheme for Motion-based Extrinsic Calibration Between Monocular Cameras and GNSS - INS|Choe & Min]], [[A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems|Wang et al.]] | Camera/IMU/GNSS relative transform, boresight, or stereo extrinsic을 계산한다. | 이 논문들은 mount/transform을 추정·보정하지만 SASL yaw selector처럼 고정 ±90° 후보 중 하나를 고르지 않는다. |
| Ground target displacement | [[GNSS Aided Long-Range 3D Displacement Sensing for High-Rise Structures with Two Non-Overlapping Cameras|Zhang et al.]]; 실험 구성은 [[A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems|Wang et al.]] | Ground camera observations, GNSS/inclinometer geometry, micrometer/structure motion 등 target-related evidence를 사용한다. | Zhang은 non-overlapping views, Wang은 calibration validation이 주목적이다. 둘 다 absolute target world-position estimator와 동일하지 않다. |

이 표에서 말하는 90°도 같은 물리량이 아니다. SASL은 **한 GNSS baseline과 camera-forward 방향 사이**의 가정된 수평 직각이다. Gao와 Baroni & Kuga는 **두 antenna baseline 사이**의 직각을 사용한다. Souza의 CARLA 구성은 **차량에서 baseline을 놓은 방향을 simulation에서 90° 회전**한 것으로, SASL의 baseline–camera mounting offset과 다르다.

## 지상 카메라로 표적 위치를 측정한 실험인가?

엄격히 말해 **열두 편 전부가 그런 것은 아니다.** Wang et al.은 센서 보조 stereo extrinsic calibration이 주제지만, 검증에 micrometer stage의 표적 이동과 회전 turbine blade의 3D motion을 사용한다. Zhang et al.은 비중첩 지상 카메라로 고층 구조물의 lateral/vertical displacement를 추정한다. 두 논문 모두 동적 표적의 변위 실험과 연결되지만, **절대 3D world position을 산출하는 SASL 응용과 같은 문제는 아니다.** Wang은 calibration 성능이 중심 결과이고, Zhang은 변위 계측 모델이 중심 결과다.

| 논문 | 카메라·실험 구성 | 주로 구하는 값 | SASL 표적 측정과의 관계 |
|---|---|---|---|
| 1 Souza et al. | 지상 차량의 카메라·IMU·dual-GNSS | 차량의 global pose | 카메라로 바깥 표적 위치를 구하는 연구가 아니다. |
| 2 Eling et al. | UAV의 GPS/IMU flight test | 항공기 attitude·직접 georeferencing | 지상 카메라 표적 측정이 아니다. |
| 3 Ding et al. | 차량 dual-GNSS 주행·정차 시험 | 차량 heading·pitch | 카메라와 표적 위치를 다루지 않는다. |
| 4 Kozlov & Kapralov | dual-GNSS/IMU misalignment 실험 | 센서 기준축 간 각도 | camera target measurement가 아니다. |
| 5 Gopaul et al. | land vehicle stereo/GPS/INS road test | 카메라 내부·외부 calibration | stereo 시스템은 있지만 연구 출력은 표적 위치가 아니라 calibration 파라미터다. |
| 6 Wang et al. | 지상 stereo 카메라; micrometer stage 표적 이동과 outdoor rotating blade | 주 기여는 stereo relative extrinsic calibration; 검증에는 grid 길이·reprojection 및 3D target motion | ground-camera stereo 계측이지만 calibration 방법 검증이 중심이다. 절대 target world position 산출은 아니다. |
| 7 Choe & Min | 차량 monocular camera와 GNSS/INS motion test | camera–GNSS/INS extrinsic | 차량 camera calibration이지 표적 위치 측정이 아니다. |
| 8 Zhang et al. | 건물 양쪽 지상의 비중첩 카메라 | 고층 구조물의 lateral·vertical displacement | 직접 관련. 카메라·표적을 GNSS로 측량하고 E-N-H 공통 기준에서 변위를 결합하지만 stereo triangulation은 아니다. |
| 9 Gao et al. | 차량 multi-antenna GNSS/MEMS 시험 | 차량 attitude·carrier ambiguity | camera target measurement가 아니다. |
| 10 Baroni & Kuga | 고정 3-GPS 안테나 attitude rig | GNSS carrier phase 기반 platform attitude | camera target measurement가 아니다. |
| 11 Happ et al. | 고정된 두 열화상 카메라와 UAV GPS 비행 | 각 카메라 R,t 및 삼각측량 3D 궤적 | GNSS 표적으로 보정하고 별도 비행을 평가. 단일 표적 중앙선 조준은 아니다. |
| 12 Bottalico et al. | IMU·레이저와 두 실험실 구조물 시험 | 상대 R,t 및 3D 변위·동적 응답 | 센서 기반 구성은 가깝지만 GNSS 조준 방식과 야외 검증은 아니다. |

따라서 아래의 “가까운 논문 12편”은 **방법 요소 비교군**으로 읽어야 한다. Baseline에서 yaw를 초기화한다는 방법 조각은 Souza et al.이 가장 가깝다. Ground-camera stereo 실험 구성은 Wang et al.이 가깝지만 주 초점은 calibration이고, target-displacement 응용은 비중첩 geometry의 Zhang et al.이 가깝다. 기존 비교군의 다른 일곱 편은 platform attitude·sensor misalignment·extrinsic calibration의 일부 원리를 비교하는 보조 문헌이다.

## 유사 논문 12편

### GNSS 안테나 baseline으로 yaw·자세를 구하는 연구

1. **가장 가까운 기하 비교 — [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026), Localization for car-like vehicles using loosely coupled dual-GNSS integration]]**, *Discover Vehicles* 2, Article 2. [출판사 원문](https://link.springer.com/article/10.1007/s44465-026-00004-5). 측정된 두 GNSS 위치 사이 각도에서 안테나 장착각을 빼 초기 yaw를 구하고, 카메라·IMU와 함께 요인 그래프 기반 차량 localization에 사용한다. 실차 baseline은 좌우 1 m, CARLA baseline은 종방향으로 배치해 실차 기하를 90° 회전했다.

   **SASL과 다른 점:** 이 논문은 차량 뒤쪽 좌우에 둔 두 GNSS 안테나의 상대 위치를 알고, GNSS 측정 baseline의 방위에서 그 장착 오프셋을 빼 차량 yaw를 초기화한다. 그 초기값은 monocular camera·IMU·GNSS를 결합하는 global localization 요인 그래프의 일부가 된다. SASL의 90°는 안테나 baseline과 카메라 전방이 수직이라는 사전 장착 가정이고, P1/P2 Pixhawk yaw의 오차를 비교해 두 카메라 yaw 후보 중 하나를 선택한다. 즉 두 방법은 baseline을 yaw에 쓰지만, Souza는 실제 안테나 장착각으로 차량 heading을 산출하고 SASL은 직각 장착 관계에서 남는 branch를 고른다. 또한 이 논문의 주 출력은 차량 global pose이며 stereo 측정 pose 보정이 아니다.

2. **GPS baseline yaw를 직접 관측 — [[Real-Time Single-Frequency GPS - MEMS-IMU Attitude Determination of Lightweight UAVs|Eling et al. (2015), Real-Time Single-Frequency GPS/MEMS-IMU Attitude Determination of Lightweight UAVs]]**, *Sensors* 15(10), 26212–26235. [출판사 원문](https://www.mdpi.com/1424-8220/15/10/26212). 두 수신기의 carrier-phase baseline을 GPS 위치, MEMS IMU, 자기장 관측과 결합해 경량 UAV 자세를 추정한다.

   **SASL과 다른 점:** Eling은 두 GPS 수신기의 carrier-phase baseline을 직접 자세 관측으로 삼고 GPS 위치, MEMS 관성센서, 자기장 관측을 함께 사용해 UAV attitude를 연속 추정한다. 따라서 baseline은 항공기 body attitude를 관측하는 구성요소다. SASL에서는 baseline 자체를 카메라 자세로 해석하지 않고, baseline에 직각인 카메라 전방 yaw 두 후보를 만든 다음 Pixhawk yaw로 부호(branch)를 정한다. Eling의 관심은 비행체의 실시간 자세·직접 지오레퍼런싱이고, SASL의 관심은 그 자세 입력으로 stereo 측정용 카메라 pose를 구성하는 데 있다.

3. **Baseline 길이로 heading/pitch 추정 강화 — [[Low-cost dual-antenna GNSS-based heading and pitch angles estimation considering baseline length constraint|Ding et al. (2025), Low-cost dual-antenna GNSS-based heading and pitch angles estimation considering baseline length constraint]]**, *Measurement* 239, Article 115492. [출판사 원문](https://www.sciencedirect.com/science/article/pii/S0263224124013770). 차량 진행 방향을 따라 놓인 dual-GNSS baseline의 길이를 비선형 사전 제약으로 사용해 carrier-phase ambiguity를 풀고 heading/pitch를 계산한다.

   **SASL과 다른 점:** Ding은 위치 좌표만으로 yaw를 고르는 방법이 아니라 carrier-phase 정수 모호정수를 풀어 baseline 벡터를 정밀하게 추정하는 문제를 다룬다. 알려진 baseline 길이를 비선형 제약으로 ambiguity resolution에 넣고, 차량 진행 방향의 baseline에서 heading과 pitch를 계산한다. SASL은 원시 carrier-phase ambiguity를 푸는 것이 아니라 사용 가능한 P1/P2 GNSS 위치 차이로 수평 방위각을 얻고, 그 뒤 ±90° 두 yaw 해 중 하나를 Pixhawk 기준으로 고른다. 또한 Ding의 baseline은 차량 종축 방향이고, SASL의 기준 baseline은 카메라 전방에 직각인 횡방향 장착 관계다.

4. **GNSS와 IMU 사이 misalignment 보정 — [[Angular Misalignment Calibration for Dual-Antenna GNSS - IMU Navigation Sensor|Kozlov & Kapralov (2023), Angular Misalignment Calibration for Dual-Antenna GNSS/IMU Navigation Sensor]]**, *Sensors* 23(1), 77. [출판사 원문](https://www.mdpi.com/1424-8220/23/1/77). 두 안테나의 body-frame lever arm과 GNSS carrier-phase baseline, IMU를 결합해 GNSS 기준과 IMU 사이 3D 각도 misalignment를 추정한다. 실험에서는 conical rotation이 보정 파라미터를 더 잘 관측하게 했다.

   **SASL과 다른 점:** Kozlov와 Kapralov는 안테나의 body-frame 위치와 GNSS baseline을 기준으로 IMU 기준축의 3D misalignment를 추정하는 calibration 방법을 제안한다. 오차각을 식별하려면 센서를 충분히 움직여야 하며, 논문의 실험에서는 conical rotation이 misalignment를 더 잘 관측하게 했다. SASL의 이 yaw 방법은 그런 보정 파라미터를 추정하지 않는다. 카메라 전방이 baseline에 수직이라는 관계를 고정해 두고 두 수평 yaw branch만 고르므로, 실제 장착각이 그 가정에서 벗어난 정도를 이 단계에서 스스로 추정·보정하지 않는다.

### GNSS/INS를 카메라 자세·외부 파라미터에 결합하는 연구

5. **GPS/INS와 stereo auto-calibration — [[Camera auto-calibration in GPS - INS - stereo camera integrated kinematic positioning and navigation system|Gopaul et al. (2016), Camera auto-calibration in GPS/INS/stereo camera integrated kinematic positioning and navigation system]]**, *Journal of Global Positioning Systems* 14, Article 3. [출판사 원문](https://link.springer.com/article/10.1186/s41445-016-0003-7). 먼저 영상으로 렌즈 왜곡, stereo 상대 방향과 scale이 정해지지 않은 baseline을 구하고, GPS/INS 항법해로 절대 scale·lever arm·boresight를 복원한다.

   **SASL과 다른 점:** Gopaul은 먼저 여러 시점의 stereo 영상으로 렌즈 왜곡, 카메라 간 상대 회전·이동, scale이 정해지지 않은 baseline을 추정하고, 그 뒤 GPS/INS 항법해로 절대 scale·lever arm·IMU boresight를 복원한다. 따라서 추정 대상은 카메라 시스템의 calibration 파라미터 전반이며, 영상과 navigation 측정이 함께 들어간다. SASL의 PIXHAWK_RP_GPS_BASELINE_YAW는 이 파라미터들을 재추정하는 calibration 절차가 아니라, 이미 구성된 카메라 측정 geometry에서 yaw 방향을 정하는 pose 입력 방법이다. 둘은 GPS/INS와 stereo가 함께 등장하지만 추정 대상과 처리 단계가 다르다.

6. **센서 보조 outdoor stereo 보정 — [[A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems|Wang et al. (2023), A Sensor-Aided Calibration of Relative Extrinsic Parameters for Outdoor Stereo Vision Systems]]**, *Remote Sensing* 15(5), 1300. [출판사 원문](https://www.mdpi.com/2072-4292/15/5/1300). Inclinometer로 카메라 기울기 정보를 얻고, rangefinder 또는 GNSS로 두 촬영 지점 사이 scale을 정한 다음 stereo 상대 회전·이동을 최적화한다.

   **SASL과 다른 점:** Wang은 outdoor stereo 시스템의 상대 회전·이동 자체를 보정한다. 각 카메라의 inclinometer로 기울기 정보를 얻고, rangefinder 또는 GNSS로 카메라 촬영 지점 사이 거리를 정해 metric scale을 부여한 뒤 inverse-depth 최적화로 상대 extrinsic을 구한다. 여기서 GNSS가 보태는 핵심 정보는 두 카메라 사이 거리·scale이지, 두 안테나 baseline의 yaw 방향이 아니다. SASL은 P1/P2 GNSS 위치로 baseline 방위각을 계산하고 Pixhawk yaw로 ±90° 후보를 선택하지만, 이 단계에서 stereo extrinsic을 최적화하지 않는다.

7. **움직임 기반 camera–GNSS/INS 외부 보정 — [[A Two-Stage Scheme for Motion-based Extrinsic Calibration Between Monocular Cameras and GNSS - INS|Choe & Min (2025), A Two-Stage Scheme for Motion-based Extrinsic Calibration Between Monocular Cameras and GNSS/INS]]**, *International Journal of Control, Automation, and Systems* 23, 3714–3726. [출판사 원문](https://link.springer.com/article/10.1007/s12555-025-0540-5). sensor motion 비교로 coarse transform을 초기화하고, 다중 시점 reprojection error를 최소화해 camera–GNSS/INS 외부 파라미터를 세밀화한다.

   **SASL과 다른 점:** Choe와 Min은 차량 움직임으로 monocular camera와 GNSS/INS 사이의 상대 변환을 coarse하게 구한 뒤, 여러 시점의 영상 reprojection error를 직접 줄여 extrinsic을 세밀화한다. 즉 calibration을 위해 카메라와 항법센서의 운동이 관측되어야 하고, 최종 목적은 두 센서 좌표계 간 변환이다. SASL 방법은 dual-GNSS baseline을 이용해 yaw 방향을 정하는 측정 pose 경로이며, motion-based extrinsic 최적화나 재투영 오차 최소화를 수행하지 않는다. 이 논문에는 두 GNSS 안테나 baseline에서 나오는 yaw 관측도, baseline–camera 90° 가정도 없다.

8. **GNSS로 두 비중첩 카메라의 3D 변위 계산 — [[GNSS Aided Long-Range 3D Displacement Sensing for High-Rise Structures with Two Non-Overlapping Cameras|Zhang et al. (2022), GNSS Aided Long-Range 3D Displacement Sensing for High-Rise Structures with Two Non-Overlapping Cameras]]**, *Remote Sensing* 14(2), 379. [출판사 원문](https://www.mdpi.com/2072-4292/14/2/379). 각 카메라의 inclinometer와 GNSS 위치 또는 range로 카메라–표적 시선 geometry를 정하고, 공통 방위 기준에서 두 비중첩 시야의 변위를 결합한다.

   **SASL과 다른 점:** Zhang은 서로 겹치지 않는 두 카메라가 고층 구조물의 서로 다른 표적을 관측하고, GNSS 위치·거리·각 카메라의 inclinometer 정보로 카메라–표적 시선 geometry를 계산한다. 영상에서 얻은 변위 성분을 공통 E-N-H 방위 기준에 결합하며, 논문은 이 접근이 전통적인 stereo geometry에 의존하지 않는다고 명시한다. SASL은 stereo 상대 기하를 사용해 측정 pose를 구성한다. 따라서 두 연구 모두 GNSS와 camera geometry를 연결하지만, Zhang의 GNSS는 각 카메라의 표적까지 위치·거리·yaw를 정하는 데 쓰이고 SASL은 P1/P2 안테나 위치 차이로 camera-forward yaw 후보를 만든다. Zhang에는 baseline azimuth에서 ±90° branch를 고르는 과정이 없다.

### 90°가 다른 baseline 기하를 가리키는 연구

9. **수직인 두 GNSS baseline — [[Research on Tightly Coupled Multi-Antenna GNSS - MEMS Single-Frequency Single-Epoch Attitude Determination in Urban Environment|Gao et al. (2021), Research on Tightly Coupled Multi-Antenna GNSS/MEMS Single-Frequency Single-Epoch Attitude Determination in Urban Environment]]**, *Remote Sensing* 13(14), 2710. [출판사 원문](https://www.mdpi.com/2072-4292/13/14/2710). 차량 roof의 안테나 3개가 진행 방향 1.12 m baseline과 그에 직각인 0.99 m baseline을 이룬다. MEMS와 GNSS 관측을 tight-couple해 도심의 attitude 및 ambiguity를 추정한다.

   **SASL과 다른 점:** Gao는 안테나 3개로 두 개의 독립적인 baseline을 구성해 전체 플랫폼 attitude와 carrier-phase ambiguity를 풀고, MEMS gyro를 tight-coupled해 도심의 관측 저하에 대응한다. 그 구성에서 90°는 주행 방향 baseline과 횡방향 baseline 사이의 각도이며, 두 벡터가 별도의 attitude 제약을 제공한다. SASL은 이처럼 두 GNSS baseline을 사용하지 않는다. P1→P2 하나의 baseline과 카메라 전방 사이에 90° 관계를 가정하고, 별도 Pixhawk yaw 입력으로 두 카메라 yaw 후보 중 하나를 선택한다. 따라서 Gao의 다중-baseline attitude 결과를 SASL의 baseline–camera 장착 오차 성능으로 바로 해석할 수 없다.

10. **Carrier phase로 플랫폼 attitude 분석 — [[Analysis of Attitude Determination Methods Using GPS Carrier Phase Measurements|Baroni & Kuga (2012), Analysis of Attitude Determination Methods Using GPS Carrier Phase Measurements]]**, *Mathematical Problems in Engineering*, Article 596396. [출판사 원문](https://onlinelibrary.wiley.com/doi/10.1155/2012/596396). 3개 안테나가 길이 1 m인 baseline 두 개를 이루고 그 사이 각은 90°다. carrier-phase double difference와 LAMBDA/LSAST ambiguity resolution으로 플랫폼 attitude를 구한다.

   **SASL과 다른 점:** Baroni와 Kuga는 3개 GPS 안테나가 이루는 길이 1 m의 두 baseline과 그 사이 90° 고정각을 이용해 플랫폼 attitude를 계산하고, carrier-phase double difference에서 정수 모호정수를 푸는 LSAST와 LAMBDA 방법을 비교한다. 여기의 90°는 안테나 네트워크를 구성하는 baseline 대 baseline 각도이며 ambiguity 검색을 돕는 알려진 기하 조건이다. SASL의 90°는 baseline과 카메라 전방 간 장착 오프셋이다. 이 논문에서 다루는 모호성은 carrier phase의 정수 모호정수이고, SASL에서 고르는 모호성은 Pixhawk yaw로 판별하는 두 개의 camera-yaw branch다. 같은 90°·ambiguity 용어가 나와도 물리적 관계와 계산 대상이 다르다.

### GNSS 표적 및 직접 센서 기반 스테레오 외부 파라미터

11. **GNSS 표적 기반 보정·삼각측량 — [[UAV-Based 3D-Calibration of Thermal Cameras for Bat Flight Monitoring in Large Outdoor Environments|Happ, Sutor & Hochradel (2024), UAV-Based 3D-Calibration of Thermal Cameras for Bat Flight Monitoring in Large Outdoor Environments]]**, *Remote Sensing* 16(24), 4682. [출판사 원문](https://www.mdpi.com/2072-4292/16/24/4682). UAV GPS 궤적과 영상 대응점으로 각 카메라 R,t를 구하고 다른 비행을 삼각측량해 GPS와 비교한다 (§§3.2–3.4, 4–6).

   **SASL과 다른 점:** 공간에 분포한 다수 표적 위치로 PnP를 수행한다. SASL의 단일 Drone GNSS 표적·중앙선 조준·공통 수직 yaw와 다르다. 보정과 평가 비행을 나누지만 GPS 오차의 독립성은 별도로 평가해야 한다.

12. **IMU·레이저 기반 외부 파라미터 구성 — [[Rapid 3D Camera Calibration for Large-Scale Structural Monitoring|Bottalico et al. (2025), Rapid 3D Camera Calibration for Large-Scale Structural Monitoring]]**, *Remote Sensing* 17(15), 2720. [출판사 원문](https://www.mdpi.com/2072-4292/17/15/2720). IMU와 레이저로 상대 R,t를 구성하고 광학 중심 오프셋을 보정하며, 실험실 3D 변위를 영상 기반 보정과 비교한다 (§§2.2, 3–5).

   **SASL과 다른 점:** GNSS 수직 표적 조준 대신 센서·기구 변환을 사용한다. 빠른 외부 파라미터 구성의 비교군이며, 시험 범위를 넘는 야외 정확도나 SASL 정확도를 입증하지 않는다.

## 연구상 가장 가까운 연결과 남은 질문

실제 설치 절차와 비교하면 GNSS 표적과 영상으로 외부 파라미터를 구하는 Happ, 센서로 상대 기하를 구성하는 Wang·Bottalico가 핵심 비교군이다. GNSS 표적을 기준으로 카메라 yaw를 정하는 요소는 Zhang과 연결되지만 Zhang은 비중첩 변위 모델이다.

방법 조각별로는 Souza et al.이 GNSS baseline에서 yaw를 직접 초기화한다는 점에서 가장 가깝고, Eling·Ding·Kozlov는 GNSS baseline의 attitude 또는 기준축 관계를 다룬다. Gopaul·Wang·Choe는 camera extrinsic/calibration, Zhang은 GNSS와 camera geometry를 연결한다. Gao·Baroni의 90°는 baseline 간 각도라 SASL의 baseline-camera 직각 가정과 구분해야 한다.

이 비교만으로 연구의 새로움이나 정확도가 입증되지는 않는다. 추가 분석 가치가 있는 질문은 **P1/P2 yaw 평균 오차로 ±90° branch를 고르는 규칙이 baseline 잡음, 안테나 장착 오차, P1/P2 yaw 불일치, 카메라–Pixhawk misalignment에서 얼마나 안정적인가**다. 이 질문은 문헌의 GNSS yaw나 90° geometry 일반론과 구분해 SASL 측정 방법 자체에 대해 검증할 수 있다.

### 판별 실험에서 기록할 결과

1. 독립 측량한 실제 baseline 방향과 baseline–camera 장착각을 기준으로 각 시험의 참 camera-forward yaw를 만든다. P1/P2 attitude가 둘 다 있는 조건, 한쪽만 있는 조건, 둘 다 없는 조건을 분리하고 Reverse는 별도 operator override로 시험한다.
2. Baseline 길이와 position noise, 장착각 편차, 두 Pixhawk yaw의 오차·불일치를 계획적으로 바꾼다. 입력·선택된 branch·두 score·score margin·consensus·readiness를 한 attempt 단위로 저장하고, 참 branch 대비 선택률 및 false-ready/low-margin 행동을 평가한다.
3. 최종 표적 3D 위치를 survey truth와 비교할 때는 각 attempt의 baseline_center_frd 위치 성분 [Forward, Right, Down]만 해당 attempt의 camera pose/origin 변환으로 world frame에 옮긴다. Range는 attempt-local baseline-center 원점에서의 scalar distance이며 네 번째 좌표축으로 회전시키지 않는다. 출력 frame은 attempt마다 고정되므로 변환 전 서로 다른 attempt의 local coordinates를 직접 빼지 않는다.

사전 pass/fail 기준은 본 시험 전에 정해야 한다. 문헌의 platform yaw RMSE, extrinsic residual, target displacement error는 서로 다른 estimand라 하나의 공통 accuracy 숫자로 비교하지 않는다. 이 문헌군은 대조 방법과 실험 설계 근거이며 SASL의 통과 기준이나 성능 결과를 대신하지 않는다.

## 검토 범위

추가한 Happ 2024와 Bottalico 2025는 출판사 서지정보와 방법·실험·한계의 해당 절을 확인했다. 단일 GNSS 표적의 90° 배치와 중앙선 조준이라는 전체 절차가 동일한 선행 방법으로 확인된 것은 아니다.

열두 편 모두 출판사 서지정보와 초록을 확인했다. 접근 가능한 논문은 방법·실험 결과도 대조했다. Ding et al.은 출판사 초록과 접근 가능한 방법·차량 실험 발췌만 확인했고, Choe & Min은 서지정보와 초록만 확인했다. SIM-055는 비교에 필요한 초록·방법·평가 발췌를 확인했으나 전문 전체를 검토한 것은 아니다. 전문 검토 상태는 각 논문 노트의 review_status를 따른다.


## 두 원 논문의 참고문헌

[[Workstation - Wang and Souza reference network]]에서 Souza와 Wang의 출판사 참고문헌에 실린 모든 고유 인용 논문을 Workstation 노드로 연결했다. 기존 노드는 재사용했다.
