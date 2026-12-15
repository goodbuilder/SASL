---
색상그룹: "시뮬레이션"
theme_id: "SIM-RANGE"
type: literature-theme
track: "Simulation"
tags:
  - literature-theme
  - simulation-theme
  - graph-overview
---

# Simulation — Long-range and UAV stereo

**범위:** 낮은 disparity·짧은 baseline·원거리 target·UAV photogrammetry와 range estimation.

## 이 주제가 답하려는 질문

거리와 촬영 geometry가 달라질 때 range error가 어떻게 증폭되고 어떤 범위에서 검증되는가?

## 연결된 SASL 후보

- [[Simulation - Multi-burst stereo]]
- [[Revisiting Stereo Triangulation in UAV Distance Estimation]]

## 문헌에서 드러나는 범위 차이

장거리 stereo에서는 disparity가 작아져 같은 pixel 오차가 더 큰 깊이 오차로 전달된다. 이상적인 rectified parallel stereo에서 z=fB/d이면 작은 disparity 변화의 깊이 민감도 크기는 z²/(fB)에 비례한다. 이는 거리만 바꾸어도 오차 규모가 달라질 수 있음을 설명하지만, 실제 데이터의 오차를 disparity 하나로 귀속하지는 않는다. calibration, attitude, baseline, matching, motion blur와 기준 측량도 함께 확인해야 한다.

이 paper pool은 서로 다른 출력 문제를 포함한다. [[Camera Calibration for Long-Distance Photogrammetry Using Unmanned Aerial Vehicles]]와 [[Highly Accurate Three-Dimensional Measurement of Large Structures Using Multiple Stereo Vision]]은 원거리 계측·기준 장비 비교에 가깝다. [[Long-range stereo visual odometry for extended altitude flight of unmanned aerial vehicles]]와 UAV mapping 논문들은 이동체의 localization·mapping 성능을 다룬다. 후자의 성공을 고정 표적의 절대 3D 위치 정확도 증거로 간주하면 안 된다.

## SASL 후보와 필요한 대조

[[Revisiting Stereo Triangulation in UAV Distance Estimation]]은 range estimation의 가장 가까운 비교 후보로 선정되어 있다. 이 논문은 UAV/UWB 자료에서 Position Correction Module로 image-center offset을 triangulation 전에 보정하고, Causal Feature Selection을 추가한다. SASL Simulation 후보는 burst fusion 뒤 disparity를 입력으로 post-triangulation ray-scale residual을 적용한다. 차이를 주장할 때는 대상 거리, baseline/FOV, 보정 단계, 학습에 쓴 거리, 독립 기준, held-out 범위를 맞춰 비교한다.

Simulation 평가에서는 동일한 장비·표적에 대해 가까운 거리와 먼 거리를 함께 시험하고, 각 구간에서 raw/corrected 3D position error와 반복성을 보고해야 한다. Optical RDF [right, down, forward] 출력과 외부 기준 좌표 변환은 별도 단계로 기록한다. 연구 대상이 UAV의 이동 추정인지 지상 카메라의 표적 계측인지도 분명히 유지한다.

## 대표 근거 표

| 논문 | 측정·검증 근거와 원문 확인 범위 | SASL에서의 쓰임과 한계 |
|---|---|---|
| [[Revisiting Stereo Triangulation in UAV Distance Estimation]] | Position Correction Module로 image-center offset을 triangulation 전에 보정하고 Causal Feature Selection을 평가한다. Real UAV distance data의 UWB truth를 사용했고, 12 mm training lens에서 16 mm test subset으로 옮길 때 성능 저하도 보고한다. Abs Rel은 baseline 0.494, PCM 0.121, PCM+CFS 0.086이다. Publisher abstract와 method/results/ablation 절을 확인했다. | 가장 가까운 range comparator다. SASL은 synthetic burst fusion 뒤 disparity-conditioned ray-scale residual을 적용하므로 보정 위치와 데이터 근거가 다르다. |
| [[Camera Calibration for Long-Distance Photogrammetry Using Unmanned Aerial Vehicles]] | 다섯 camera/lens 조합의 telephoto calibration과 500–1000 m distance-marker reconstruction 시험이 note에 기록돼 있다. 독립 metrology reference와 정량 결과는 요약에서 확인되지 않았고, selected methods/experiments만 확인됐다. | 장거리 calibration transfer 시험을 참고한다. 표적 좌표 correction의 직접 성능 비교는 아니다. |

## 연결 논문 노드

- [[Geometric Principles of Stereo Vision - A Quantitative Evaluation and Physical Validation of the Classical Pipeline|Geometric Principles of Stereo Vision: A Quantitative Evaluation and Physical Validation of the Classical Pipeline]] — Applied Sciences, 2026; 전통 stereo pipeline의 실물 target 검증 — 직접
- [[Triangulation|Triangulation]] — Computer Vision and Image Understanding, 1997; 대응점 오차가 있을 때 두-view 3D 교차점을 구하는 triangulation 기준.
- [[Uncertainty Quantification Framework for Aerial and UAV Photogrammetry Through Error Propagation|Uncertainty Quantification Framework for Aerial and UAV Photogrammetry Through Error Propagation]] — ISPRS Journal of Photogrammetry and Remote Sensing, 2026; SfM/BA와 MVS 오차를 point covariance로 연결하고 disparity 불확실도를 추정한다.
- [[Ground Stereo Vision-Based Navigation for Autonomous Take-off and Landing of UAVs|Ground Stereo Vision-Based Navigation for Autonomous Take-off and Landing of UAVs]] — International Journal of Advanced Robotic Systems, 2016; ground stereo를 UAV landing/navigation에 적용한 응용 범위 참고.
- [[Camera Calibration for Long-Distance Photogrammetry Using Unmanned Aerial Vehicles|Camera Calibration for Long-Distance Photogrammetry Using Unmanned Aerial Vehicles]] — Journal of Sensors, 2022; 500–1000 m 관측거리의 camera calibration과 RTK 비교 — 직접
- [[Long-Range Depth Estimation Using Learning-Based Hybrid Distortion Model for CCTV Cameras|Long-Range Depth Estimation Using Learning-Based Hybrid Distortion Model for CCTV Cameras]] — Journal of Sensors, 2026; telephoto CCTV의 장거리 depth와 distortion 모델 — 직접
- [[Stereo Camera Calibration for Large Field of View Digital Image Correlation Using Zoom Lens|Stereo Camera Calibration for Large Field of View Digital Image Correlation Using Zoom Lens]] — Measurement, 2021; 넓은 FOV에서 zoom lens와 calibration board를 조합한 calibration, 약 6×6 m 장면 검증.
- [[Highly Accurate Three-Dimensional Measurement of Large Structures Using Multiple Stereo Vision|Highly Accurate Three-Dimensional Measurement of Large Structures Using Multiple Stereo Vision]] — Measurement, 2024; 여러 stereo rig와 향상된 two-step calibration을 대형 구조물 실측 및 total station과 비교.
- [[Online extrinsic parameters calibration of on-board stereo cameras based on certifiable optimization|Online extrinsic parameters calibration of on-board stereo cameras based on certifiable optimization]] — Measurement, 2025; 진동·온도 변화 이후 on-board stereo extrinsic 복구 — 직접
- [[A telecentric-perspective heterogeneous stereo vision system and its calibration|A telecentric-perspective heterogeneous stereo vision system and its calibration]] — Optics & Laser Technology, 2025; 서로 다른 광학 모델의 heterogeneous stereo calibration — 인접
- [[Modeling of binocular stereo vision for remote coordinate measurement and fast calibration|Modeling of binocular stereo vision for remote coordinate measurement and fast calibration]] — Optics and Lasers in Engineering, 2014; 원거리 target 좌표 측정과 빠른 calibration — 직접
- [[Camera calibration method through multivariate quadratic regression for depth estimation on a stereo vision system|Camera calibration method through multivariate quadratic regression for depth estimation on a stereo vision system]] — Optics and Lasers in Engineering, 2024; calibration 계수 회귀와 depth error 개선 — 직접
- [[The Impact of the Calibration Method on the Accuracy of Point Clouds Derived Using Unmanned Aerial Vehicle Multi-View Stereopsis|The Impact of the Calibration Method on the Accuracy of Point Clouds Derived Using Unmanned Aerial Vehicle Multi-View Stereopsis]] — Remote Sensing, 2015; UAV-MVS calibration strategy와 point-cloud accuracy — 인접
- [[A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems|A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems]] — Remote Sensing, 2023; 넓은 outdoor FOV에서 센서 보조 extrinsic calibration — 직접
- [[Vision-Aided Localization and Mapping in Forested Environments Using Stereo Images|Vision-Aided Localization and Mapping in Forested Environments Using Stereo Images]] — Remote Sensing, 2023; 저질감 outdoor 환경의 stereo localization — 인접
- [[Long-Range 3D Reconstruction Based on Flexible Configuration Stereo Vision Using Multiple Aerial Robots|Long-Range 3D Reconstruction Based on Flexible Configuration Stereo Vision Using Multiple Aerial Robots]] — Remote Sensing, 2024; 가변 baseline·다중 aerial robot의 장거리 stereo — 직접
- [[Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling|Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling]] — Sensors, 2015; UAV imaging chain의 calibration·exposure timestamp 특성 — 인접
- [[Detection, Location and Grasping Objects Using a Stereo Sensor on UAV in Outdoor Environments|Detection, Location and Grasping Objects Using a Stereo Sensor on UAV in Outdoor Environments]] — Sensors, 2017; 야외 UAV stereo 인식·위치 추정 적용 사례 — 인접
- [[Localization Framework for Real-Time UAV Autonomous Landing|Localization Framework for Real-Time UAV Autonomous Landing]] — Sensors, 2017; on-ground visual localization을 UAV landing에 적용한 시스템 맥락.
- [[ReS2tAC—UAV-Borne Real-Time SGM Stereo Optimized for Embedded ARM and CUDA Devices|ReS2tAC—UAV-Borne Real-Time SGM Stereo Optimized for Embedded ARM and CUDA Devices]] — Sensors, 2021; 실제 UAV embedded stereo 처리 baseline — 인접
- [[Sensing Range Extension for Short-Baseline Stereo Camera Using Monocular Depth Estimation|Sensing Range Extension for Short-Baseline Stereo Camera Using Monocular Depth Estimation]] — Sensors, 2022; short-baseline stereo의 range 확장과 depth fusion — 인접
- [[FaSS-MVS - Fast Multi-View Stereo with Surface-Aware Semi-Global Matching from UAV-Borne Monocular Imagery|FaSS-MVS: Fast Multi-View Stereo with Surface-Aware Semi-Global Matching from UAV-Borne Monocular Imagery]] — Sensors, 2024; UAV imagery의 다중시점 matching과 3D reconstruction — 인접
- [[UAV-Borne Mapping Algorithms for Low-Altitude and High-Speed Drone Applications|UAV-Borne Mapping Algorithms for Low-Altitude and High-Speed Drone Applications]] — Sensors, 2024; UAV 이동 조건에서 stereo reconstruction과 mapping 비교 — 인접
- [[Revisiting Stereo Triangulation in UAV Distance Estimation|Revisiting Stereo Triangulation in UAV Distance Estimation]] — Sensors, 2026; UAV/UWB 거리자료에서 triangulation 전 image-center offset 보정(PCM)과 Causal Feature Selection을 평가한 가장 가까운 range-estimation 비교 후보.
- [[Long-range stereo visual odometry for extended altitude flight of unmanned aerial vehicles|Long-range stereo visual odometry for extended altitude flight of unmanned aerial vehicles]] — The International Journal of Robotics Research, 2016; 30–120 m 고도에서 triangulation bias와 baseline observability — 직접

## 읽기 주의

이 주제 노드는 문헌 관계를 탐색하기 위한 분류다. 개별 논문의 전문 검토, 결과 재현, novelty 판단을 대신하지 않는다. 측정·좌표·시간 비교는 각 원문의 frame, unit, time base를 확인한 뒤 진행한다.
## 상위 관계도

- [[Research relationship map|문헌 관계 지도]]
