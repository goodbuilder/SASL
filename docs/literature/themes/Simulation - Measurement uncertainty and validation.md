---
색상그룹: "시뮬레이션"
theme_id: "SIM-MET"
type: literature-theme
track: "Simulation"
tags:
  - literature-theme
  - simulation-theme
  - graph-overview
---

# Simulation — Measurement uncertainty and validation

**범위:** error propagation, measurement uncertainty, traceability, reference instruments, stereo-DIC and independent validation.

## 이 주제가 답하려는 질문

어떤 실험 설계가 stereo 3D measurement의 불확실도와 systematic error를 드러내는가?

## 연결된 SASL 후보

- [[Simulation - Multi-burst stereo]]

## 문헌에서 드러나는 검증 요소

검증 문헌은 서로 다른 수준을 다룬다. [[VDI - VDE 2634-1 Performance Evaluation Tests and Systematic Errors in Passive Stereo Vision Systems]]와 [[Factorial-Design-Based Uncertainty Analysis for Stereo-Vision Photogrammetry]]는 parameter 변화와 측정 결과의 연결을 분석한다. [[Estimation of measurement uncertainty in stereo vision system]]과 [[Uncertainty model for a traceable stereo-photogrammetry system]]은 3D 측정 불확실도 및 traceable scale/reference 관점을 보탠다. [[Stereo-DIC Challenge 1.0 – Rigid Body Motion of a Complex Shape]]는 여러 구현을 공통 데이터와 기준 측정으로 비교하는 평가 자원이다.

논문에서 말하는 accuracy, precision, repeatability, uncertainty, coverage는 서로 바꿔 쓸 수 없다. 반복 측정의 좁은 분산만으로 기준값에 대한 편향을 배제할 수 없고, 단일 reference 비교도 장비·배치·거리 범위 전체의 불확실도를 증명하지 않는다. 선택한 reference의 좌표계, 교정 상태, 단위와 불확실도가 주장하려는 측정값과 맞아야 한다.

## SASL 후보에서 필요한 증거

[[Simulation - Multi-burst stereo]]를 검증할 때는 학습 또는 보정에 사용한 truth와 최종 평가 truth를 분리하고, held-out 조건에서 원시 측정과 보정 측정을 같은 표적·같은 run으로 짝지어 비교한다. 거리별 편향, 3D position error, 반복성, 기준 좌표의 불확실도를 함께 보고해야 한다. STRICT_PASS 같은 내부 gate는 그 실험의 사전 기준 통과를 뜻하며, 문헌의 표준 적합성이나 실제 카메라 정확도를 대신하지 않는다.

## 대표 근거 표

| 논문 | 측정·검증 근거와 원문 확인 범위 | SASL에서의 쓰임과 한계 |
|---|---|---|
| [[Estimation of measurement uncertainty in stereo vision system]] | 여러 위치·거리의 checkerboard corner를 재구성하고 이웃 corner 간 거리를 board의 알려진 간격과 비교한다. 반복 checkerboard 측정이 note에 설명되어 있고, 전문 확인 범위는 별도로 기록되지 않았다. | 축별 measurement uncertainty와 calibration 상태 점검의 예다. 논문 XYZ를 SASL의 RDF/FRD 출력과 같은 축으로 읽지 않는다. |
| [[Factorial-Design-Based Uncertainty Analysis for Stereo-Vision Photogrammetry]] | Factorial-design uncertainty를 Monte Carlo와 비교하고 spatial uncertainty 및 parameter 영향도를 분석한다. Abstract 요약에는 물리 데이터/reference가 명시되지 않았다. | SASL stress 요인을 조합하는 설계에 참고한다. 적용 가능성은 abstract 수준에서만 보장된다. |

## 연결 논문 노드

- [[Geometric Principles of Stereo Vision - A Quantitative Evaluation and Physical Validation of the Classical Pipeline|Geometric Principles of Stereo Vision: A Quantitative Evaluation and Physical Validation of the Classical Pipeline]] — Applied Sciences, 2026; 전통 stereo pipeline의 실물 target 검증 — 직접
- [[Improving Optical Flow and Stereo Depth Estimation by Leveraging Uncertainty-Based Learning Difficulties|Improving Optical Flow and Stereo Depth Estimation by Leveraging Uncertainty-Based Learning Difficulties]] — CVPR Workshops, 2025; uncertainty-aware stereo loss와 depth metrics — 기준선
- [[Hierarchical Discrete Distribution Decomposition for Match Density Estimation|Hierarchical Discrete Distribution Decomposition for Match Density Estimation]] — CVPR, 2019; probabilistic correspondence와 uncertainty — 기준선
- [[CFNet - Cascade and Fused Cost Volume for Robust Stereo Matching|CFNet: Cascade and Fused Cost Volume for Robust Stereo Matching]] — CVPR, 2021; uncertainty 기반 adaptive disparity range — 기준선
- [[Error Evaluation in a Stereovision-Based 3D Reconstruction System|Error Evaluation in a Stereovision-Based 3D Reconstruction System]] — EURASIP Journal on Image and Video Processing, 2010; 영상 특징 오차를 3D 재구성까지 전파 — 직접
- [[Stereo-DIC Challenge 1.0 – Rigid Body Motion of a Complex Shape|Stereo-DIC Challenge 1.0 – Rigid Body Motion of a Complex Shape]] — Experimental Mechanics, 2024; stereo-DIC 3D 재구성과 calibration uncertainty 평가 — 인접
- [[UASNet - Uncertainty Adaptive Sampling Network for Deep Stereo Matching|UASNet: Uncertainty Adaptive Sampling Network for Deep Stereo Matching]] — ICCV, 2021; disparity search와 uncertainty 추정 — 기준선
- [[Uncertainty Guided Adaptive Warping for Robust and Efficient Stereo Matching|Uncertainty Guided Adaptive Warping for Robust and Efficient Stereo Matching]] — ICCV, 2023; 불확실도 기반 dynamic correlation — 기준선
- [[Factorial-Design-Based Uncertainty Analysis for Stereo-Vision Photogrammetry|Factorial-Design-Based Uncertainty Analysis for Stereo-Vision Photogrammetry]] — IEEE TIM, 2023; factorial design으로 triangulation 불확실도를 계산하고 Monte Carlo와 비교한다.
- [[Error analysis in stereo determination of 3-D point positions|Error analysis in stereo determination of 3-D point positions]] — IEEE TPAMI, 1987; triangulation 기하와 위치 오차 분포 — 직접
- [[A Survey of Calibration Methods for Optical See-Through Head-Mounted Displays|A Survey of Calibration Methods for Optical See-Through Head-Mounted Displays]] — IEEE, 2017; stereo calibration 평가 지표의 인접 사례 — 인접
- [[An integrated bundle adjustment approach to range camera geometric self-calibration|An integrated bundle adjustment approach to range camera geometric self-calibration]] — ISPRS Journal of Photogrammetry and Remote Sensing, 2010; in-situ extrinsic calibration과 gauge-length 검증 — 직접
- [[Digital stereo photogrammetry for grain-scale monitoring of fluvial surfaces - Error evaluation and workflow optimisation|Digital stereo photogrammetry for grain-scale monitoring of fluvial surfaces: Error evaluation and workflow optimisation]] — ISPRS Journal of Photogrammetry and Remote Sensing, 2015; stereo photogrammetry workflow와 오차 평가 — 인접
- [[Uncertainty Quantification Framework for Aerial and UAV Photogrammetry Through Error Propagation|Uncertainty Quantification Framework for Aerial and UAV Photogrammetry Through Error Propagation]] — ISPRS Journal of Photogrammetry and Remote Sensing, 2026; SfM/BA와 MVS 오차를 point covariance로 연결하고 disparity 불확실도를 추정한다.
- [[Uncertainty analysis of 3D reconstruction from uncalibrated views|Uncertainty analysis of 3D reconstruction from uncalibrated views]] — Image and Vision Computing, 2000; intrinsic 가정과 카메라·3D 점 추정 분산 — 인접
- [[Estimation of measurement uncertainty in stereo vision system|Estimation of Measurement Uncertainty in Stereo Vision System]] — Image and Vision Computing, 2017; checkerboard 측정으로 XYZ 불확실도와 recalibration 필요성을 점검하는 절차.
- [[Stereo Vision for 3D Measurement - Accuracy Analysis, Calibration and Industrial Applications|Stereo Vision for 3D Measurement: Accuracy Analysis, Calibration and Industrial Applications]] — Measurement, 1996; CMM 및 calibration object로 stereo measurement의 error limit를 검증한 산업 계측 사례.
- [[Error analysis of a stereo-vision-based tube measurement system|Error analysis of a stereo-vision-based tube measurement system]] — Measurement, 2020; calibration·matching·reconstruction 오차 전파 모델 — 직접
- [[Stereo Camera Calibration for Large Field of View Digital Image Correlation Using Zoom Lens|Stereo Camera Calibration for Large Field of View Digital Image Correlation Using Zoom Lens]] — Measurement, 2021; 넓은 FOV에서 zoom lens와 calibration board를 조합한 calibration, 약 6×6 m 장면 검증.
- [[Highly Accurate Three-Dimensional Measurement of Large Structures Using Multiple Stereo Vision|Highly Accurate Three-Dimensional Measurement of Large Structures Using Multiple Stereo Vision]] — Measurement, 2024; 여러 stereo rig와 향상된 two-step calibration을 대형 구조물 실측 및 total station과 비교.
- [[Calibration Accuracy Evaluation Method for Multi-Camera Measurement Systems|Calibration Accuracy Evaluation Method for Multi-Camera Measurement Systems]] — Measurement, 2025; multi-camera extrinsic registration의 residual 기반 calibration quality 지표.
- [[DRVEM-Net - A Deep Residual Volume Error Modeling Network for Stereo Vision System|DRVEM-Net: A Deep Residual Volume Error Modeling Network for Stereo Vision System]] — Measurement, 2026; calibrated stereo의 잔류 volumetric error를 simulated/real data에서 보정하는 최근 비교 방법.
- [[Error analysis and modeling of binocular measurement systems with a focusing mechanism - application to deep space exploration|Error analysis and modeling of binocular measurement systems with a focusing mechanism: application to deep space exploration]] — Measurement, 2026; 장거리에서 초점·주점·baseline 오차 영향 — 직접
- [[Analytical solution of uncertainty with the GUM method for a dynamic stereo vision measurement system|Analytical solution of uncertainty with the GUM method for a dynamic stereo vision measurement system]] — Optics Express, 2021; 동적 stereo 측정의 GUM 불확실도 — 직접
- [[Modeling of binocular stereo vision for remote coordinate measurement and fast calibration|Modeling of binocular stereo vision for remote coordinate measurement and fast calibration]] — Optics and Lasers in Engineering, 2014; 원거리 target 좌표 측정과 빠른 calibration — 직접
- [[Camera calibration method through multivariate quadratic regression for depth estimation on a stereo vision system|Camera calibration method through multivariate quadratic regression for depth estimation on a stereo vision system]] — Optics and Lasers in Engineering, 2024; calibration 계수 회귀와 depth error 개선 — 직접
- [[Integrative evaluation of the optimal configuration for the measurement of line segments using stereo vision|Integrative evaluation of the optimal configuration for the measurement of line segments using stereo vision]] — Optik, 2013; baseline·거리·타깃 방향에 따른 측정 오차 — 직접
- [[Effects of Camera Alignment Errors on Stereoscopic Depth Estimates|Effects of Camera Alignment Errors on Stereoscopic Depth Estimates]] — Pattern Recognition, 1996; calibration/alignment 파라미터 오차와 3D depth 오차의 민감도 관계.
- [[Investigation on the traceability of three-dimensional scanning electron microscope measurements based on the stereo-pair technique|Investigation on the traceability of three-dimensional scanning electron microscope measurements based on the stereo-pair technique]] — Precision Engineering, 2005; stereo-pair surface metrology의 traceability와 vertical uncertainty — 인접
- [[Uncertainty model for a traceable stereo-photogrammetry system|Uncertainty model for a traceable stereo-photogrammetry system]] — Precision Engineering, 2020; traceable scale calibration과 Monte Carlo uncertainty model 비교.
- [[Volumetric error modelling of a stereo vision system for error correction in photogrammetric three-dimensional coordinate metrology|Volumetric error modelling of a stereo vision system for error correction in photogrammetric three-dimensional coordinate metrology]] — Precision Engineering, 2020; 3D 체적 오차 모델과 계측 보정 — 직접
- [[VDI - VDE 2634-1 Performance Evaluation Tests and Systematic Errors in Passive Stereo Vision Systems|VDI/VDE 2634-1 Performance Evaluation Tests and Systematic Errors in Passive Stereo Vision Systems]] — Precision Engineering, 2023; 26개 camera parameter systematic error가 length test에 미치는 영향을 시뮬레이션과 CMM 조건에서 분석한다.
- [[Impact of Stereo Camera Calibration to Object Accuracy in Multimedia Photogrammetry|Impact of Stereo Camera Calibration to Object Accuracy in Multimedia Photogrammetry]] — Remote Sensing, 2020; 수중·근거리 사진측량에서 calibration과 3D 정확도 — 인접
- [[Error Analysis in a Stereo Vision-Based Pedestrian Detection Sensor for Collision Avoidance Applications|Error Analysis in a Stereo Vision-Based Pedestrian Detection Sensor for Collision Avoidance Applications]] — Sensors, 2010; passive stereo depth error와 RTK 기반 field validation — 직접
- [[Development of a Stereo Vision Measurement System for a 3D Three-Axial Pneumatic Parallel Mechanism Robot Arm|Development of a Stereo Vision Measurement System for a 3D Three-Axial Pneumatic Parallel Mechanism Robot Arm]] — Sensors, 2011; stereo 3D position measurement와 로봇 end-effector 경로 검증 — 직접
- [[Statistical Analysis-Based Error Models for the Microsoft Kinect Depth Sensor|Statistical Analysis-Based Error Models for the Microsoft Kinect Depth Sensor]] — Sensors, 2014; active RGB-D 깊이 오차의 공간·거리별 모델 — 인접
- [[Depth Errors Analysis and Correction for Time-of-Flight (ToF) Cameras|Depth Errors Analysis and Correction for Time-of-Flight (ToF) Cameras]] — Sensors, 2017; stereo와 다른 depth modality에서 error correction 평가 — 인접
- [[A Versatile Method for Depth Data Error Estimation in RGB-D Sensors|A Versatile Method for Depth Data Error Estimation in RGB-D Sensors]] — Sensors, 2018; RGB-D 깊이 오차 추정·보정 절차 — 인접
- [[Correcting Decalibration of Stereo Cameras in Self-Driving Vehicles|Correcting Decalibration of Stereo Cameras in Self-Driving Vehicles]] — Sensors, 2020; decalibration 뒤 상대 깊이와 거리 scale 복원 — 직접
- [[Calibration of Stereo Pairs Using Speckle Metrology|Calibration of Stereo Pairs Using Speckle Metrology]] — Sensors, 2022; speckle 기반 calibration 및 재구성 오차 검증 — 직접
- [[Influence of Pitch Angle Errors in 3D Scene Reconstruction Based on U-V Disparity - A Sensitivity Study|Influence of Pitch Angle Errors in 3D Scene Reconstruction Based on U-V Disparity: A Sensitivity Study]] — Sensors, 2022; 자세 오차 민감도와 disparity 기반 재구성 — 직접
- [[An Error Estimation System for Close-Range Photogrammetric Systems and Algorithms|An Error Estimation System for Close-Range Photogrammetric Systems and Algorithms]] — Sensors, 2023; close-range photogrammetry 오차 산정과 실험 검증 — 인접
- [[Calibration of a Stereoscopic Vision System in the Presence of Errors in Pitch Angle|Calibration of a Stereoscopic Vision System in the Presence of Errors in Pitch Angle]] — Sensors, 2023; pitch 오차가 stereo calibration에 미치는 영향 — 직접
- [[Outdoor Characterization and Geometry-Aware Error Modelling of an RGB-D Stereo Camera for Safety-Related Obstacle Detection|Outdoor Characterization and Geometry-Aware Error Modelling of an RGB-D Stereo Camera for Safety-Related Obstacle Detection]] — Sensors, 2025; 거리·시야각 조건을 포함한 depth error 모델 — 인접
- [[Reducing Depth Measurement Uncertainty in Industrial Robot Stereo Vision Through Error-Aware Disparity Refinement|Reducing Depth Measurement Uncertainty in Industrial Robot Stereo Vision Through Error-Aware Disparity Refinement]] — Sensors, 2026; disparity 후처리와 계측 불확실도 연결 — 직접

## 읽기 주의

이 주제 노드는 문헌 관계를 탐색하기 위한 분류다. 개별 논문의 전문 검토, 결과 재현, novelty 판단을 대신하지 않는다. 측정·좌표·시간 비교는 각 원문의 frame, unit, time base를 확인한 뒤 진행한다.
## 상위 관계도

- [[Research relationship map|문헌 관계 지도]]
