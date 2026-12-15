---
색상그룹: "시뮬레이션"
theme_id: "SIM-CAL"
type: literature-theme
track: "Simulation"
tags:
  - literature-theme
  - simulation-theme
  - graph-overview
---

# Simulation — Calibration and geometry

**범위:** 카메라 model, intrinsic/extrinsic calibration, systematic parameter error, camera motion, trajectory observability.

## 이 주제가 답하려는 질문

어떤 calibration parameters와 trajectory conditions가 stereo reconstruction 오차와 보정 안정성을 지배하는가?

## 아직 충분히 검토하지 않은 하위 주제

Camera–IMU self-calibration observability와 degenerate-motion에 대해 focused 비교 논문 3편을 추가했다. 이 묶음은 VINS/IMU-camera 변환의 observability를 다루며, **stereo camera geometry와 GNSS/RTK pose constraint를 함께 쓰는 calibration 연구는 아직 별도 탐색이 필요하다.** [[Simulation - Calibration observability]]에 확인 범위와 남은 공백을 기록했다. Baseline sensitivity나 systematic-error 논문을 observability 이론 검토의 대체물로 보지 않는다.

## 연결된 SASL 후보

- [[Simulation - Calibration observability]]

## 문헌에서 드러나는 비교 축

이 묶음에는 세 가지 서로 다른 질문이 들어 있다.

- Intrinsic·distortion·extrinsic을 어떤 관측으로 추정하는가: [[A Flexible New Technique for Camera Calibration]], [[Camera Calibration with Distortion Models and Accuracy Evaluation]], [[A Cross-Target-Based Accurate Calibration Method of Binocular Stereo Systems with Large-Scale Field-of-View]]가 대표적인 모델·보정 계열이다.
- 추정한 parameter 오차가 실제 3D 측정에 얼마나 전달되는가: [[Effects of Camera Alignment Errors on Stereoscopic Depth Estimates]], [[Error analysis of a stereo-vision-based tube measurement system]], [[VDI - VDE 2634-1 Performance Evaluation Tests and Systematic Errors in Passive Stereo Vision Systems]]는 민감도·오차 전파·길이 검사 관점의 근거를 제공한다.
- 장착 변화나 운용 중 decalibration을 어떻게 복구하는가: [[Online extrinsic parameters calibration of on-board stereo cameras based on certifiable optimization]]과 [[Correcting Decalibration of Stereo Cameras in Self-Driving Vehicles]]는 정적 초기 calibration 이후 상태 변화를 다룬다.

논문마다 최적화 residual, 재투영 오차, calibration artifact, 길이·좌표 오차가 다르다. 작은 reprojection residual만으로 원거리 3D 거리 정확도를 보장할 수 없고, 한 실험의 보정 성능을 다른 카메라·거리·자세로 일반화할 수도 없다.

## SASL 비교와 남은 검증

[[Simulation - Multi-burst stereo]]의 ray-scale 보정은 camera intrinsic/extrinsic을 재추정하는 calibration과 처리 단계가 다르다. 따라서 논문 비교에서는 보정 전 기하, triangulation 이후의 residual correction, 그리고 calibration parameter 자체의 변경을 분리해야 한다. calibration-time truth를 사용해 보정 계수를 만들더라도 runtime에는 실제 운용에서 관측 가능한 값만 입력되는지 확인해야 한다.

현재 후보를 평가할 때는 동일한 calibration과 장면에서 raw와 corrected 출력을 짝지어 비교하고, 학습에 쓰지 않은 range·표적 위치·자세를 held-out 조건으로 남긴다. 길이 기준 또는 독립 측량 좌표와 반복 촬영 결과를 함께 기록해야 correction이 calibration 편향을 우연히 상쇄한 것인지 실제 측정 범위에서 개선한 것인지 구분할 수 있다. 새 VINS 문헌은 motion observability의 비교 근거이며, 이 correction candidate의 stereo geometry나 측정 성능을 직접 검증하지 않는다.

## 대표 근거 표

| 논문 | 측정·검증 근거와 원문 확인 범위 | SASL에서의 쓰임과 한계 |
|---|---|---|
| [[Camera Calibration with Distortion Models and Accuracy Evaluation]] | Radial, decentering, thin-prism distortion model을 두고 closed-form initialization 뒤 nonlinear optimization을 적용한다. 접근 가능한 method/evaluation 내용은 확인했지만 노트 요약에는 정량 reference 결과가 기록되지 않았다. | Calibration model 비교의 근거다. 이 결과를 SASL의 triangulation 이후 residual correction 성능으로 옮겨 읽지 않는다. |
| [[VDI - VDE 2634-1 Performance Evaluation Tests and Systematic Errors in Passive Stereo Vision Systems]] | 26개 camera parameter perturbation과 민감한 line test를 simulation 및 Cartesian CMM length reference로 비교한다. 전문 확인 범위는 노트에 명시되지 않았다. | controlled geometry-error test를 설계하는 데 참고한다. 카메라 조건·계측 지표가 SASL과 같은지 별도로 맞춰야 한다. |
| [[Online Self-Calibration for Visual-Inertial Navigation - Models, Analysis, and Degeneracy]] | Full-calibration VINS observability와 여러 degenerate motion을 분석한다. Abstract, observability/degeneracy analysis, 선택된 simulation 및 real-world evaluation 절을 확인했다. | Fully excited motion과 underactuated motion의 차이를 보는 직접 비교점이다. VINS의 state/measurement model은 SASL stereo/RTK pose calibration과 다르다. |
| [[A Kalman Filter-Based Algorithm for IMU-Camera Calibration - Observability Analysis and Performance Evaluation]] | IMU 측정 시간 상관을 포함하는 EKF와 Lie-derivative observability 분석을 사용한다. Abstract와 method/observability/experiment 절을 확인했다. | Camera–IMU extrinsic 관측성의 기반 비교점이다. 단일 camera와 calibration target 기반 V-INS 결과로 stereo 거리 오차를 검증하지 않는다. |
| [[Degenerate Motion Analysis for Aided INS With Online Spatial and Temporal Sensor Calibration]] | 출판사 초록은 global/local aiding에서 spatial·temporal calibration의 퇴화 움직임 네 가지와 Monte Carlo/real-world 확인을 보고한다. | Abstract 수준 확인이다. RTK/global pose가 모든 퇴화를 없애지 않는다는 비교점이며, 세부 frame·axis·실험 조건은 원문 확인 전까지 미정이다. |

## 연결 논문 노드

- [[Stereo-DIC Challenge 1.0 – Rigid Body Motion of a Complex Shape|Stereo-DIC Challenge 1.0 – Rigid Body Motion of a Complex Shape]] — Experimental Mechanics, 2024; stereo-DIC 3D 재구성과 calibration uncertainty 평가 — 인접
- [[A Versatile Camera Calibration Technique for High-Accuracy 3-D Machine Vision Metrology|A Versatile Camera Calibration Technique for High-Accuracy 3-D Machine Vision Metrology]] — IEEE Journal of Robotics and Automation, 1987; off-the-shelf camera의 intrinsic/extrinsic을 두 단계로 계산한 고전 metrology 방법.
- [[Factorial-Design-Based Uncertainty Analysis for Stereo-Vision Photogrammetry|Factorial-Design-Based Uncertainty Analysis for Stereo-Vision Photogrammetry]] — IEEE TIM, 2023; factorial design으로 triangulation 불확실도를 계산하고 Monte Carlo와 비교한다.
- [[Techniques for Calibration of the Scale Factor and Image Center|Techniques for Calibration of the Scale Factor and Image Center]] — IEEE TPAMI, 1988; scale factor와 image center 보정이 실제 3D measurement에 미치는 영향.
- [[Camera Calibration with Distortion Models and Accuracy Evaluation|Camera Calibration with Distortion Models and Accuracy Evaluation]] — IEEE TPAMI, 1992; radial/decentering/thin-prism distortion을 포함한 calibration과 오차 평가.
- [[A Flexible New Technique for Camera Calibration|A Flexible New Technique for Camera Calibration]] — IEEE TPAMI, 2000; 평면 패턴 기반 intrinsic/extrinsic calibration의 기본 비교점.
- [[A Survey of Calibration Methods for Optical See-Through Head-Mounted Displays|A Survey of Calibration Methods for Optical See-Through Head-Mounted Displays]] — IEEE, 2017; stereo calibration 평가 지표의 인접 사례 — 인접
- [[An integrated bundle adjustment approach to range camera geometric self-calibration|An integrated bundle adjustment approach to range camera geometric self-calibration]] — ISPRS Journal of Photogrammetry and Remote Sensing, 2010; in-situ extrinsic calibration과 gauge-length 검증 — 직접
- [[Uncertainty Quantification Framework for Aerial and UAV Photogrammetry Through Error Propagation|Uncertainty Quantification Framework for Aerial and UAV Photogrammetry Through Error Propagation]] — ISPRS Journal of Photogrammetry and Remote Sensing, 2026; SfM/BA와 MVS 오차를 point covariance로 연결하고 disparity 불확실도를 추정한다.
- [[Camera Calibration for Long-Distance Photogrammetry Using Unmanned Aerial Vehicles|Camera Calibration for Long-Distance Photogrammetry Using Unmanned Aerial Vehicles]] — Journal of Sensors, 2022; 500–1000 m 관측거리의 camera calibration과 RTK 비교 — 직접
- [[A Compact Algorithm for Rectification of Stereo Pairs|A Compact Algorithm for Rectification of Stereo Pairs]] — Machine Vision and Applications, 2000; 임의 stereo rig의 rectification과 rectified image 기반 reconstruction 비교.
- [[A Cross-Target-Based Accurate Calibration Method of Binocular Stereo Systems with Large-Scale Field-of-View|A Cross-Target-Based Accurate Calibration Method of Binocular Stereo Systems with Large-Scale Field-of-View]] — Measurement, 2010; cross target, distortion model, bundle adjustment를 사용한 large-FOV binocular calibration과 CMM 검증.
- [[Error analysis of a stereo-vision-based tube measurement system|Error analysis of a stereo-vision-based tube measurement system]] — Measurement, 2020; calibration·matching·reconstruction 오차 전파 모델 — 직접
- [[Stereo Camera Calibration for Large Field of View Digital Image Correlation Using Zoom Lens|Stereo Camera Calibration for Large Field of View Digital Image Correlation Using Zoom Lens]] — Measurement, 2021; 넓은 FOV에서 zoom lens와 calibration board를 조합한 calibration, 약 6×6 m 장면 검증.
- [[Calibration Accuracy Evaluation Method for Multi-Camera Measurement Systems|Calibration Accuracy Evaluation Method for Multi-Camera Measurement Systems]] — Measurement, 2025; multi-camera extrinsic registration의 residual 기반 calibration quality 지표.
- [[Online extrinsic parameters calibration of on-board stereo cameras based on certifiable optimization|Online extrinsic parameters calibration of on-board stereo cameras based on certifiable optimization]] — Measurement, 2025; 진동·온도 변화 이후 on-board stereo extrinsic 복구 — 직접
- [[A telecentric-perspective heterogeneous stereo vision system and its calibration|A telecentric-perspective heterogeneous stereo vision system and its calibration]] — Optics & Laser Technology, 2025; 서로 다른 광학 모델의 heterogeneous stereo calibration — 인접
- [[Modeling of binocular stereo vision for remote coordinate measurement and fast calibration|Modeling of binocular stereo vision for remote coordinate measurement and fast calibration]] — Optics and Lasers in Engineering, 2014; 원거리 target 좌표 측정과 빠른 calibration — 직접
- [[Telecentric Stereo Micro-Vision System - Calibration Method and Experiments|Telecentric Stereo Micro-Vision System: Calibration Method and Experiments]] — Optics and Lasers in Engineering, 2014; telecentric stereo의 planar calibration 및 affine-camera 확장 사례.
- [[Camera calibration method through multivariate quadratic regression for depth estimation on a stereo vision system|Camera calibration method through multivariate quadratic regression for depth estimation on a stereo vision system]] — Optics and Lasers in Engineering, 2024; calibration 계수 회귀와 depth error 개선 — 직접
- [[Research on Evaluation Method of Stereo Vision Measurement System Based on Parameter-Driven|Research on Evaluation Method of Stereo Vision Measurement System Based on Parameter-Driven]] — Optik, 2021; camera parameter와 stereo layout이 measurement error에 미치는 영향을 모델링하고 parameter 선택을 안내한다.
- [[Effects of Camera Alignment Errors on Stereoscopic Depth Estimates|Effects of Camera Alignment Errors on Stereoscopic Depth Estimates]] — Pattern Recognition, 1996; calibration/alignment 파라미터 오차와 3D depth 오차의 민감도 관계.
- [[A Comparative Review of Camera Calibrating Methods with Accuracy Evaluation|A Comparative Review of Camera Calibrating Methods with Accuracy Evaluation]] — Pattern Recognition, 2002; calibration 방식별 정확도 평가를 같은 표기법으로 비교하는 배경 문헌.
- [[Uncertainty model for a traceable stereo-photogrammetry system|Uncertainty model for a traceable stereo-photogrammetry system]] — Precision Engineering, 2020; traceable scale calibration과 Monte Carlo uncertainty model 비교.
- [[VDI - VDE 2634-1 Performance Evaluation Tests and Systematic Errors in Passive Stereo Vision Systems|VDI/VDE 2634-1 Performance Evaluation Tests and Systematic Errors in Passive Stereo Vision Systems]] — Precision Engineering, 2023; 26개 camera parameter systematic error가 length test에 미치는 영향을 시뮬레이션과 CMM 조건에서 분석한다.
- [[The Impact of the Calibration Method on the Accuracy of Point Clouds Derived Using Unmanned Aerial Vehicle Multi-View Stereopsis|The Impact of the Calibration Method on the Accuracy of Point Clouds Derived Using Unmanned Aerial Vehicle Multi-View Stereopsis]] — Remote Sensing, 2015; UAV-MVS calibration strategy와 point-cloud accuracy — 인접
- [[Impact of Stereo Camera Calibration to Object Accuracy in Multimedia Photogrammetry|Impact of Stereo Camera Calibration to Object Accuracy in Multimedia Photogrammetry]] — Remote Sensing, 2020; 수중·근거리 사진측량에서 calibration과 3D 정확도 — 인접
- [[A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems|A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems]] — Remote Sensing, 2023; 넓은 outdoor FOV에서 센서 보조 extrinsic calibration — 직접
- [[Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling|Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling]] — Sensors, 2015; UAV imaging chain의 calibration·exposure timestamp 특성 — 인접
- [[Correcting Decalibration of Stereo Cameras in Self-Driving Vehicles|Correcting Decalibration of Stereo Cameras in Self-Driving Vehicles]] — Sensors, 2020; decalibration 뒤 상대 깊이와 거리 scale 복원 — 직접
- [[Calibration of Stereo Pairs Using Speckle Metrology|Calibration of Stereo Pairs Using Speckle Metrology]] — Sensors, 2022; speckle 기반 calibration 및 재구성 오차 검증 — 직접
- [[Influence of Pitch Angle Errors in 3D Scene Reconstruction Based on U-V Disparity - A Sensitivity Study|Influence of Pitch Angle Errors in 3D Scene Reconstruction Based on U-V Disparity: A Sensitivity Study]] — Sensors, 2022; 자세 오차 민감도와 disparity 기반 재구성 — 직접
- [[Calibration of a Stereoscopic Vision System in the Presence of Errors in Pitch Angle|Calibration of a Stereoscopic Vision System in the Presence of Errors in Pitch Angle]] — Sensors, 2023; pitch 오차가 stereo calibration에 미치는 영향 — 직접

## 읽기 주의

이 주제 노드는 문헌 관계를 탐색하기 위한 분류다. 개별 논문의 전문 검토, 결과 재현, novelty 판단을 대신하지 않는다. 측정·좌표·시간 비교는 각 원문의 frame, unit, time base를 확인한 뒤 진행한다.
## 상위 관계도

- [[Research relationship map|문헌 관계 지도]]
