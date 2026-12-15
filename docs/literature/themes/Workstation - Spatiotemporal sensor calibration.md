---
색상그룹: "워크스테이션"
theme_id: "WS-SENSOR"
type: literature-theme
track: "Workstation"
tags:
  - literature-theme
  - workstation-theme
  - graph-overview
---

# Workstation — Spatiotemporal sensor calibration

**범위:** camera–IMU/GNSS/LiDAR/radar time offsets, exposure delays, trajectory alignment and joint calibration.

## 이 주제가 답하려는 질문

서로 다른 sensor clock과 measurement-validity time을 어떤 reference로 정렬할 것인가?

## 연결된 SASL 후보

- [[Workstation - Camera clock drift]]
- [[GNSS-based Time synchronisation of Stereo Images]]

## 문헌에서 함께 추정하는 변수

Spatiotemporal calibration 연구는 sensor 사이의 spatial transform과 temporal offset을 함께 또는 순차적으로 추정한다. [[A General Approach to Spatiotemporal Calibration in Multisensor Systems]]와 [[Unified Temporal and Spatial Calibration for Multi-Sensor Systems]]는 여러 센서의 pose·time 관계를 묶는 계열이고, [[Online Temporal Calibration for Camera-IMU Systems - Theory and Algorithms]]와 [[Modeling Varying Camera-IMU Time Offset in Optimization-Based Visual-Inertial Odometry]]는 offset의 시간 변화와 관측 가능 조건에 초점을 둔다. [[Targetless Spatiotemporal Calibration for Multiple Heterogeneous Cameras and IMUs Based on Continuous-Time Trajectory Estimation]]은 연속 시간 궤적을 이용한 camera/IMU calibration의 비교점이다.

공동 최적화가 자동으로 모든 변수를 식별하지는 않는다. 움직임의 회전·가속 부족, 시간 offset이 거의 일정한 장면, 관측 중복, 초기값과 trajectory model에 따라 서로 다른 공간·시간 오차가 비슷한 residual을 만들 수 있다. 논문 비교에서는 어떤 운동 조건이 필요한지, 어떤 parameter를 고정했는지, 독립 기준과 퇴화 조건을 보고했는지 확인한다.

## SASL 방법과의 경계

PIXHAWK_RP_GPS_BASELINE_YAW는 GNSS baseline에서 camera-forward yaw 두 후보를 만들고 Pixhawk yaw 기준으로 branch를 고르는 방식이다. 이는 camera–IMU/GNSS 전체 6-DoF 외부 파라미터와 시간 offset을 joint optimization으로 추정하는 spatiotemporal calibration과 다른 문제다. 관련 논문은 frame·좌표·관측 조건을 구분해 방법 요소를 참고하되, 그 결과가 SASL의 baseline 장착 오차나 stereo timing 성능을 검증한다고 해석하지 않는다.

비교 실험을 설계한다면 공간 오차와 시간 오차의 추정·보정 전후를 따로 보고하고, 한쪽을 고정한 대조군과 excitation이 약한 조건을 포함해야 두 효과를 구분할 수 있다.

## 대표 근거 표

| 논문 | 추정량·평가 조건 | 확인 범위와 SASL 관계 |
|---|---|---|
| [[A General Approach to Spatiotemporal Calibration in Multisensor Systems]] | Continuous-time batch maximum-likelihood로 sensor extrinsics와 time offsets를 함께 추정하고 camera–IMU 및 stereo-camera/laser-rangefinder 사례에 적용한다. Abstract 요약에는 independent reference가 특정되지 않았다. | Publisher abstract only. Joint spatial-temporal calibration의 방법 비교지만 SASL branch selector와 hardware 검증은 아니다. |
| [[Online Temporal Calibration for Camera-IMU Systems - Theory and Algorithms]] | Online state로 camera–IMU time offset을 추정하고 local identifiability·degenerate motion을 분석한다. Simulation과 experiments를 보고하지만 abstract 요약에는 dataset/reference 세부가 없다. | Publisher abstract only. 필요한 excitation을 설계하는 근거이지 SASL 전용 보정 성능의 증거가 아니다. |
| [[Degenerate Motion Analysis for Aided INS With Online Spatial and Temporal Sensor Calibration]] | 출판사 초록은 global/local aiding이 있는 INS에서 spatial·temporal calibration을 분석하고, global pose가 있어도 퇴화 motion이 남을 수 있다고 보고한다. | Abstract-only cross-track comparator. Sensor offset을 exposure time이나 RTCP/RTP timestamp로 해석하지 않는다. |

## 연결 논문 노드

- [[UNIPD-BPE - Synchronized RGB-D and Inertial Data for Multimodal Body Pose Estimation and Tracking|UNIPD-BPE: Synchronized RGB-D and Inertial Data for Multimodal Body Pose Estimation and Tracking]] — Data, 2022; synchronized camera–IMU dataset와 acquisition setup — 인접
- [[Modeling Varying Camera-IMU Time Offset in Optimization-Based Visual-Inertial Odometry|Modeling Varying Camera-IMU Time Offset in Optimization-Based Visual-Inertial Odometry]] — ECCV, 2018; 시간에 따라 변하는 camera–IMU offset 모델 — 인접
- [[Technical Note - Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference|Technical Note: Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference]] — Forensic Science International: Reports, 2021; frame interval·frame skipping·rolling shutter 측정 — 직접
- [[DC-VINS - Dynamic Camera Visual Inertial Navigation System With Online Calibration|DC-VINS: Dynamic Camera Visual Inertial Navigation System With Online Calibration]] — ICCV Workshops, 2021; gimbal camera와 IMU의 changing extrinsic을 online 추정 — 인접
- [[Online Temporal Calibration of Camera and IMU Using Nonlinear Optimization|Online Temporal Calibration of Camera and IMU Using Nonlinear Optimization]] — ICPR, 2018; sliding-window nonlinear optimization으로 low-cost camera/IMU timestamp delay를 추정한다.
- [[3-D Motion Estimation and Online Temporal Calibration for Camera-IMU Systems|3-D Motion Estimation and Online Temporal Calibration for Camera-IMU Systems]] — ICRA, 2013; camera–IMU time offset을 EKF state에서 pose/extrinsic과 함께 online 추정한다.
- [[Spatiotemporal LiDAR-IMU-Camera Calibration - A Targetless and IMU-Centric Approach Based on Continuous-Time Batch Optimization|Spatiotemporal LiDAR-IMU-Camera Calibration: A Targetless and IMU-Centric Approach Based on Continuous-Time Batch Optimization]] — IEEE CCDC, 2022; camera/LiDAR/IMU time offset와 extrinsic calibration — 인접
- [[Square-Root Inverse Filter-Based GNSS-Visual-Inertial Navigation|Square-Root Inverse Filter-Based GNSS-Visual-Inertial Navigation]] — IEEE ICRA, 2024; GNSS–visual–inertial calibration과 field UAV data — 인접
- [[Unleashing the Power of Discrete-Time State Representation - Ultrafast Target-Based IMU-Camera Spatial-Temporal Calibration|Unleashing the Power of Discrete-Time State Representation: Ultrafast Target-Based IMU-Camera Spatial-Temporal Calibration]] — IEEE ICRA, 2026; 빠른 camera–IMU spatial-temporal calibration — 인접
- [[MVINS - Tightly Coupled Mocap–Visual–Inertial Fusion for Global and Drift-Free Pose Estimation|MVINS: Tightly Coupled Mocap–Visual–Inertial Fusion for Global and Drift-Free Pose Estimation]] — IEEE Internet of Things Journal, 2024; online IMU–mocap spatiotemporal calibration — 인접
- [[Camera - IMU Calibration Revisited|Camera/IMU Calibration Revisited]] — IEEE Sensors Journal, 2017; motion blur로 camera exposure time과 IMU offset 추정 — 직접
- [[GNSS-Aided Online Calibration of Camera Intrinsic and Extrinsic Parameters for Visual–Inertial Navigation Systems|GNSS-Aided Online Calibration of Camera Intrinsic and Extrinsic Parameters for Visual–Inertial Navigation Systems]] — IEEE Sensors Journal, 2025; GNSS 제약을 쓰는 online camera–IMU calibration — 인접
- [[Online Temporal Calibration Based on Modified Projection Model for Visual-Inertial Odometry|Online Temporal Calibration Based on Modified Projection Model for Visual-Inertial Odometry]] — IEEE TIM, 2020; EKF state에 camera–IMU time offset을 포함하는 online calibration.
- [[Targetless Spatiotemporal Calibration for Multiple Heterogeneous Cameras and IMUs Based on Continuous-Time Trajectory Estimation|Targetless Spatiotemporal Calibration for Multiple Heterogeneous Cameras and IMUs Based on Continuous-Time Trajectory Estimation]] — IEEE Transactions on Instrumentation and Measurement, 2023; rolling/global shutter camera와 여러 IMU의 joint calibration — 인접
- [[Rotation and Temporal Calibration of Event Camera and IMU Based on Contrast Maximization|Rotation and Temporal Calibration of Event Camera and IMU Based on Contrast Maximization]] — IEEE Transactions on Instrumentation and Measurement, 2025; event-camera/IMU의 temporal calibration — 인접
- [[Precise Synchronization Between LiDAR and Multiple Cameras for Autonomous Driving - An Adaptive Approach|Precise Synchronization Between LiDAR and Multiple Cameras for Autonomous Driving: An Adaptive Approach]] — IEEE Transactions on Intelligent Vehicles, 2025; 다중 카메라와 LiDAR 간 hardware trigger delay 추정 — 인접
- [[A General Approach to Spatiotemporal Calibration in Multisensor Systems|A General Approach to Spatiotemporal Calibration in Multisensor Systems]] — IEEE Transactions on Robotics, 2016; camera–IMU 및 stereo camera–laser range finder의 spatial/temporal calibration.
- [[Robust Real-Time LiDAR-Inertial Initialization|Robust Real-Time LiDAR-Inertial Initialization]] — IEEE/RSJ IROS, 2022; LiDAR–IMU time offset의 online calibration — 인접
- [[Unified Temporal and Spatial Calibration for Multi-Sensor Systems|Unified Temporal and Spatial Calibration for Multi-Sensor Systems]] — IROS, 2013; continuous-time batch maximum-likelihood framework에서 time offset과 spatial transform을 joint 추정한다.
- [[Time Synchronization of Consumer Cameras on Micro Aerial Vehicles|Time Synchronization of Consumer Cameras on Micro Aerial Vehicles]] — ISPRS Journal of Photogrammetry and Remote Sensing, 2017; consumer camera와 GNSS/IMU의 residual time delay를 aerial control로 추정한다.
- [[A Novel Motion-Based Online Temporal Calibration Method for Multi-Rate Sensors Fusion|A Novel Motion-Based Online Temporal Calibration Method for Multi-Rate Sensors Fusion]] — Information Fusion, 2022; high-rate IMU를 기준으로 다른 sensor의 temporal offset을 online 추정한다.
- [[Research on Time Synchronization Between Video Cameras and Between Video Camera and GNSS for Person Measurement|Research on Time Synchronization Between Video Cameras and Between Video Camera and GNSS for Person Measurement]] — Journal of the Japan Society of Photogrammetry and Remote Sensing, 2021; 카메라 간 및 카메라–GNSS의 time synchronization — 직접
- [[Correcting Time Offsets and Enclosure-Induced Measurement Distortions in LiDAR–Camera Systems|Correcting Time Offsets and Enclosure-Induced Measurement Distortions in LiDAR–Camera Systems]] — Measurement, 2026; trigger 없는 LiDAR–camera temporal offset 보정 — 인접
- [[Lightweight Standalone Temporal Calibration for Visual-Inertial Odometry on Resource-Constrained Embedded Systems|Lightweight Standalone Temporal Calibration for Visual-Inertial Odometry on Resource-Constrained Embedded Systems]] — Measurement, 2026; embedded VIO용 closed-form camera–IMU time offset — 인접
- [[Sensor Calibration for Autonomous Driving - A Survey|Sensor Calibration for Autonomous Driving: A Survey]] — Measurement, 2026; camera·LiDAR·IMU spatiotemporal calibration review — 인접
- [[A Lightweight Hyperspectral Mapping System and Photogrammetric Processing Chain for Unmanned Aerial Vehicles|A Lightweight Hyperspectral Mapping System and Photogrammetric Processing Chain for Unmanned Aerial Vehicles]] — Remote Sensing, 2014; camera, spectrometer, GNSS/INS exposure timing integration — 인접
- [[A Low Cost UWB Based Solution for Direct Georeferencing UAV Photogrammetry|A Low Cost UWB Based Solution for Direct Georeferencing UAV Photogrammetry]] — Remote Sensing, 2017; UWB/GNSS 대체 reference와 camera georeferencing — 인접
- [[Testing Accuracy and Repeatability of UAV Blocks Oriented with GNSS-Supported Aerial Triangulation|Testing Accuracy and Repeatability of UAV Blocks Oriented with GNSS-Supported Aerial Triangulation]] — Remote Sensing, 2017; camera–navigation synchronization과 georeferencing calibration — 인접
- [[New Strategies for Time Delay Estimation during System Calibration for UAV-Based GNSS - INS-Assisted Imaging Systems|New Strategies for Time Delay Estimation during System Calibration for UAV-Based GNSS/INS-Assisted Imaging Systems]] — Remote Sensing, 2019; GNSS/INS event marker와 image mid-exposure delay 추정 — 직접
- [[Camera Self-Calibration with GNSS Constrained Bundle Adjustment for Weakly Structured Long Corridor UAV Images|Camera Self-Calibration with GNSS Constrained Bundle Adjustment for Weakly Structured Long Corridor UAV Images]] — Remote Sensing, 2021; long-corridor UAV imagery의 calibration observability — 인접
- [[Implementation and Validation of a High Accuracy UAV-Photogrammetry Based Rail Track Inspection System|Implementation and Validation of a High Accuracy UAV-Photogrammetry Based Rail Track Inspection System]] — Remote Sensing, 2021; exposure·motion blur 조건의 UAV inspection — 인접
- [[SST Anywhere—A Portable Solution for Wide Field Low Earth Orbit Surveillance|SST Anywhere—A Portable Solution for Wide Field Low Earth Orbit Surveillance]] — Remote Sensing, 2022; GNSS PPS 기반 camera trigger timing — 인접
- [[Influence of On-Site Camera Calibration with Sub-Block of Images on the Accuracy of Spatial Data Obtained by PPK-Based UAS Photogrammetry|Influence of On-Site Camera Calibration with Sub-Block of Images on the Accuracy of Spatial Data Obtained by PPK-Based UAS Photogrammetry]] — Remote Sensing, 2023; on-site calibration과 PPK georeferencing — 인접
- [[The Development of a UAV-Borne Direct Georeferenced Photogrammetric Platform for Ground Control Point-Free Applications|The Development of a UAV-Borne Direct Georeferenced Photogrammetric Platform for Ground Control Point-Free Applications]] — Sensors, 2012; PPS-triggered camera/GNSS time mark — 인접
- [[Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling|Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling]] — Sensors, 2015; UAV imaging chain의 calibration·exposure timestamp 특성 — 인접
- [[New Calibration Method Using Low Cost MEMS IMUs to Verify the Performance of UAV-Borne MMS Payloads|New Calibration Method Using Low Cost MEMS IMUs to Verify the Performance of UAV-Borne MMS Payloads]] — Sensors, 2015; camera exposure delay와 IMU boresight/lever-arm calibration — 인접
- [[Evaluation of the Georeferencing Accuracy of a Photogrammetric Model Using a Quadrocopter with Onboard GNSS RTK|Evaluation of the Georeferencing Accuracy of a Photogrammetric Model Using a Quadrocopter with Onboard GNSS RTK]] — Sensors, 2020; onboard GNSS-RTK와 camera image georeferencing — 인접
- [[VersaVIS—An Open Versatile Multi-Camera Visual-Inertial Sensor Suite|VersaVIS—An Open Versatile Multi-Camera Visual-Inertial Sensor Suite]] — Sensors, 2020; 다중 camera/IMU triggering, exposure compensation, host-clock translation을 가진 hardware/software suite.
- [[Development and Testing of a UAV Laser Scanner and Multispectral Camera System for Eco-Geomorphic Applications|Development and Testing of a UAV Laser Scanner and Multispectral Camera System for Eco-Geomorphic Applications]] — Sensors, 2021; event timestamp와 multisensor acquisition chain — 인접
- [[Spatio-Temporal Calibration of Multiple Kinect Cameras Using 3D Human Pose|Spatio-Temporal Calibration of Multiple Kinect Cameras Using 3D Human Pose]] — Sensors, 2022; pose 기반으로 camera stream의 time shift와 공간 관계 추정 — 직접
- [[Camera, LiDAR, and IMU Spatiotemporal Calibration - Methodological Review and Research Perspectives|Camera, LiDAR, and IMU Spatiotemporal Calibration: Methodological Review and Research Perspectives]] — Sensors, 2025; heterogeneous sensors의 offset·jitter·drift review — 인접
- [[Reference Platform for ADAS Camera System Evaluation|Reference Platform for ADAS Camera System Evaluation]] — Sensors, 2025; PTP·hardware trigger와 acquired timestamp 기반 camera–LiDAR 평가 — 인접
- [[Targetless Radar–Camera Calibration via Trajectory Alignment|Targetless Radar–Camera Calibration via Trajectory Alignment]] — Sensors, 2025; trajectory alignment로 camera–radar timing mismatch 처리 — 인접
- [[Online Temporal Calibration for Camera-IMU Systems - Theory and Algorithms|Online Temporal Calibration for Camera-IMU Systems: Theory and Algorithms]] — The International Journal of Robotics Research, 2014; offset의 식별 가능성과 degenerate motion 조건을 분석하고 constant/time-varying offset을 평가한다.

## 읽기 주의

이 주제 노드는 문헌 관계를 탐색하기 위한 분류다. 개별 논문의 전문 검토, 결과 재현, novelty 판단을 대신하지 않는다. 측정·좌표·시간 비교는 각 원문의 frame, unit, time base를 확인한 뒤 진행한다.
## 상위 관계도

- [[Research relationship map|문헌 관계 지도]]

## 센서 기반 스테레오 외부 파라미터 비교

- [[Rapid 3D Camera Calibration for Large-Scale Structural Monitoring]] — IMU·레이저로 외부 파라미터를 구성하는 공간 보정 비교군. 시간 offset 공동 추정 연구와 구분한다.
- [[UAV-Based 3D-Calibration of Thermal Cameras for Bat Flight Monitoring in Large Outdoor Environments]] — GPS 표적 대응점의 공간 보정과 영상–GPS offset 탐색을 함께 다룬다. [[Workstation - GPS baseline yaw 90 comparison]]에서도 비교한다.
