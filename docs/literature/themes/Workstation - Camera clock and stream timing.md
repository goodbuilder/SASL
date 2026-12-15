---
색상그룹: "워크스테이션"
theme_id: "WS-CLOCK"
type: literature-theme
track: "Workstation"
tags:
  - literature-theme
  - workstation-theme
  - graph-overview
---

# Workstation — Camera clock and stream timing

**범위:** camera-local clocks, rate drift, RTCP/NTP, RTP media clocks, host monotonic receipt time.

## 이 주제가 답하려는 질문

stream-clock rate와 offset을 어떻게 재현 가능하게 추정하고 exposure time과 분리할 것인가?

## 연결된 SASL 후보

- [[Workstation - Camera clock drift]]
- [[RFC 3550 - RTP and RTCP]]

## 문헌에서 분리해야 할 시간량

여기서 다루는 offset과 rate drift는 clock domain 사이의 시간 관계다. NTP/RTCP wall-clock, RTP media ticks, host monotonic receipt time, camera sensor exposure time은 같은 timestamp가 아니다. Offset이 맞거나 RTP/NTP rate가 안정적이어도 실제 frame exposure가 동기화됐다는 뜻은 아니다.

[[RFC 3550 - RTP and RTCP]]의 Sender Report는 NTP/RTP clock mapping을 제공하지만, capture sensor가 빛을 받은 시각을 보증하지 않는다. [[Cameras as Clocks]]와 clock-network 문헌은 device clock drift와 synchronization protocol을 다루며, [[GNSS-based Time synchronisation of Stereo Images]]는 GNSS trigger와 exposure latency를 실제 영상에서 확인하는 경로를 보여준다. 이 결과들은 서로 다른 계층을 검증한다.

## SASL Workstation 결과가 답하는 범위

[[Workstation - Camera clock drift]]의 현재 분석은 NTP→host monotonic과 unwrapped RTP ticks→host monotonic을 따로 회귀해 stream-clock rate 차이를 추정한다. 이 방법은 기록된 clock 관계와 관측 구간의 drift를 평가한다. 논문과 결과를 비교할 때 clock offset, rate drift, frame phase, exposure latency, inter-camera exposure skew를 별도 열로 기록해야 한다.

다음 증거 단계는 두 카메라에 보이는 공통 optical timing signal이나 독립 hardware trigger를 이용해 frame/exposure 시각을 직접 대조하고, 움직이는 표적에서 그 차이가 stereo 3D 결과를 얼마나 바꾸는지 측정하는 것이다. Clock-rate 측정만으로 해당 측정 단계가 검증된 것으로 쓰지 않는다.

## 대표 근거 표

| 논문                                                   | 측정 대상·검증 근거                                                                                                                                                   | 확인 범위와 SASL 관계                                                                            |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| [[Cameras as Clocks]]                                | 17개 consumer-camera 제조사의 clock display/drift 및 UTC calibration을 다룬다. Glacier image interpolation과 calving/seismic event 비교 사례가 note에 기록돼 있다.                  | Publisher abstract only. 장치 clock 품질 배경이며 SASL camera exposure synchronization을 검증하지 않는다. |
| [[GNSS-based Time synchronisation of Stereo Images]] | GNSS trigger와 3×7 LED board로 두 Sony ILX-LR1 카메라의 trigger-to-exposure latency를 측정하고 보정한다. 보고된 latency는 2.5 ms 미만, 보정 후 exposure-time difference RMSE는 470 μs다. | 6쪽 학회 논문을 확인했다. Stream-clock 관측에서 exposure validation으로 넘어갈 때 직접 참고할 사례다.                 |

## 연결 논문 노드

- [[Clock Synchronization in Wireless Sensor Networks Using Least Common Multiple|Clock Synchronization in Wireless Sensor Networks Using Least Common Multiple]] — AEU – International Journal of Electronics and Communications, 2017; node clock offset·skew consensus 방식 — 인접
- [[Clock Synchronization for Wireless Sensor Networks - A Survey|Clock Synchronization for Wireless Sensor Networks: A Survey]] — Ad Hoc Networks, 2005; distributed sensor clock synchronization의 기본 taxonomy — 인접
- [[High-Speed Time-Resolved Tomographic Particle Shadow Velocimetry Using Smartphones|High-Speed Time-Resolved Tomographic Particle Shadow Velocimetry Using Smartphones]] — Applied Sciences, 2020; trigger-to-frame jitter와 고속 영상 acquisition — 인접
- [[Evolution of Network Time Synchronization Towards Nanoseconds Accuracy - A Survey|Evolution of Network Time Synchronization Towards Nanoseconds Accuracy: A Survey]] — Computer Communications, 2022; network delay·clock drift·PTP/NTP 방법 분류 — 인접
- [[Impact Analysis of Time Synchronization Error in Airborne Target Tracking Using a Heterogeneous Sensor Network|Impact Analysis of Time Synchronization Error in Airborne Target Tracking Using a Heterogeneous Sensor Network]] — Drones, 2024; sensor time error가 airborne tracking에 미치는 영향 — 인접
- [[Modeling Varying Camera-IMU Time Offset in Optimization-Based Visual-Inertial Odometry|Modeling Varying Camera-IMU Time Offset in Optimization-Based Visual-Inertial Odometry]] — ECCV, 2018; 시간에 따라 변하는 camera–IMU offset 모델 — 인접
- [[Conceptualization and First Realization Steps for a Multi-Camera System to Capture Tree Streamlining in Wind|Conceptualization and First Realization Steps for a Multi-Camera System to Capture Tree Streamlining in Wind]] — Forests, 2024; PTP 동기화 카메라 배열과 exposure skew의 공간 오차 — 직접
- [[Wireless Software Synchronization of Multiple Distributed Cameras|Wireless Software Synchronization of Multiple Distributed Cameras]] — ICCP, 2019; Wi-Fi network delay로 device clock을 맞춘 뒤 camera timestamp phase를 정렬한다.
- [[Humans as a Calibration Pattern - Dynamic 3D Scene Reconstruction from Unsynchronized and Uncalibrated Videos|Humans as a Calibration Pattern: Dynamic 3D Scene Reconstruction from Unsynchronized and Uncalibrated Videos]] — ICCV, 2025; 인간 움직임으로 time offset과 카메라 pose 초기화 — 인접
- [[Online Temporal Calibration of Camera and IMU Using Nonlinear Optimization|Online Temporal Calibration of Camera and IMU Using Nonlinear Optimization]] — ICPR, 2018; sliding-window nonlinear optimization으로 low-cost camera/IMU timestamp delay를 추정한다.
- [[3-D Motion Estimation and Online Temporal Calibration for Camera-IMU Systems|3-D Motion Estimation and Online Temporal Calibration for Camera-IMU Systems]] — ICRA, 2013; camera–IMU time offset을 EKF state에서 pose/extrinsic과 함께 online 추정한다.
- [[IEEE 1588 for Clock Synchronization in Industrial IoT and Related Applications|IEEE 1588 for Clock Synchronization in Industrial IoT and Related Applications]] — IEEE Access, 2020; PTP implementation과 synchronization error 요인 review — 인접
- [[Spatiotemporal LiDAR-IMU-Camera Calibration - A Targetless and IMU-Centric Approach Based on Continuous-Time Batch Optimization|Spatiotemporal LiDAR-IMU-Camera Calibration: A Targetless and IMU-Centric Approach Based on Continuous-Time Batch Optimization]] — IEEE CCDC, 2022; camera/LiDAR/IMU time offset와 extrinsic calibration — 인접
- [[Mitigation of Asymmetric Link Delays in IEEE 1588 Clock Synchronization Systems|Mitigation of Asymmetric Link Delays in IEEE 1588 Clock Synchronization Systems]] — IEEE Communications Letters, 2014; network timestamp asymmetry 보정 — 인접
- [[MVINS - Tightly Coupled Mocap–Visual–Inertial Fusion for Global and Drift-Free Pose Estimation|MVINS: Tightly Coupled Mocap–Visual–Inertial Fusion for Global and Drift-Free Pose Estimation]] — IEEE Internet of Things Journal, 2024; online IMU–mocap spatiotemporal calibration — 인접
- [[Online Temporal Calibration Based on Modified Projection Model for Visual-Inertial Odometry|Online Temporal Calibration Based on Modified Projection Model for Visual-Inertial Odometry]] — IEEE TIM, 2020; EKF state에 camera–IMU time offset을 포함하는 online calibration.
- [[A General Approach to Spatiotemporal Calibration in Multisensor Systems|A General Approach to Spatiotemporal Calibration in Multisensor Systems]] — IEEE Transactions on Robotics, 2016; camera–IMU 및 stereo camera–laser range finder의 spatial/temporal calibration.
- [[Robust Real-Time LiDAR-Inertial Initialization|Robust Real-Time LiDAR-Inertial Initialization]] — IEEE/RSJ IROS, 2022; LiDAR–IMU time offset의 online calibration — 인접
- [[Unified Temporal and Spatial Calibration for Multi-Sensor Systems|Unified Temporal and Spatial Calibration for Multi-Sensor Systems]] — IROS, 2013; continuous-time batch maximum-likelihood framework에서 time offset과 spatial transform을 joint 추정한다.
- [[Time Synchronization of Consumer Cameras on Micro Aerial Vehicles|Time Synchronization of Consumer Cameras on Micro Aerial Vehicles]] — ISPRS Journal of Photogrammetry and Remote Sensing, 2017; consumer camera와 GNSS/IMU의 residual time delay를 aerial control로 추정한다.
- [[A Novel Motion-Based Online Temporal Calibration Method for Multi-Rate Sensors Fusion|A Novel Motion-Based Online Temporal Calibration Method for Multi-Rate Sensors Fusion]] — Information Fusion, 2022; high-rate IMU를 기준으로 다른 sensor의 temporal offset을 online 추정한다.
- [[Cameras as Clocks|Cameras as Clocks]] — Journal of Glaciology, 2013; consumer camera의 clock drift, timestamp resolution/precision과 UTC calibration을 다룬다.
- [[Practical Aspects of Cross-Vendor TSN Time Synchronization Using IEEE 802.1AS|Practical Aspects of Cross-Vendor TSN Time Synchronization Using IEEE 802.1AS]] — Journal of Sensor and Actuator Networks, 2025; multi-vendor gPTP interoperability와 clock behavior — 인접
- [[Construction of Multi-View Synchronized Video Acquisition System Using Android Smartphones and Its Evaluation of Synchronization|Construction of Multi-View Synchronized Video Acquisition System Using Android Smartphones and Its Evaluation of Synchronization]] — Journal of the Institute of Image Electronics Engineers of Japan, 2013; NTP 시계 보정과 스마트폰 trigger delay — 직접
- [[Research on Time Synchronization Between Video Cameras and Between Video Camera and GNSS for Person Measurement|Research on Time Synchronization Between Video Cameras and Between Video Camera and GNSS for Person Measurement]] — Journal of the Japan Society of Photogrammetry and Remote Sensing, 2021; 카메라 간 및 카메라–GNSS의 time synchronization — 직접
- [[Correcting Time Offsets and Enclosure-Induced Measurement Distortions in LiDAR–Camera Systems|Correcting Time Offsets and Enclosure-Induced Measurement Distortions in LiDAR–Camera Systems]] — Measurement, 2026; trigger 없는 LiDAR–camera temporal offset 보정 — 인접
- [[Lightweight Standalone Temporal Calibration for Visual-Inertial Odometry on Resource-Constrained Embedded Systems|Lightweight Standalone Temporal Calibration for Visual-Inertial Odometry on Resource-Constrained Embedded Systems]] — Measurement, 2026; embedded VIO용 closed-form camera–IMU time offset — 인접
- [[Sensor Calibration for Autonomous Driving - A Survey|Sensor Calibration for Autonomous Driving: A Survey]] — Measurement, 2026; camera·LiDAR·IMU spatiotemporal calibration review — 인접
- [[Syntalos - A Software for Precise Synchronization of Simultaneous Multi-Modal Data Acquisition|Syntalos: A Software for Precise Synchronization of Simultaneous Multi-Modal Data Acquisition]] — Nature Communications, 2025; CLOCK_MONOTONIC master clock에 장치 clock을 정렬하고 24시간 이상 동기를 평가한 acquisition software.
- [[New Strategies for Time Delay Estimation during System Calibration for UAV-Based GNSS - INS-Assisted Imaging Systems|New Strategies for Time Delay Estimation during System Calibration for UAV-Based GNSS/INS-Assisted Imaging Systems]] — Remote Sensing, 2019; GNSS/INS event marker와 image mid-exposure delay 추정 — 직접
- [[Large-Scale PTP - How Big Can It Get|Large-Scale PTP: How Big Can It Get?]] — SMPTE Motion Imaging Journal, 2017; 1000개 이상 media-network clock의 PTP scaling — 인접
- [[Protocol for Precise Signal Synchronization of Electrophysiology, Videography, and Audio Recordings Using a Custom-Made Pulse Generator|Protocol for Precise Signal Synchronization of Electrophysiology, Videography, and Audio Recordings Using a Custom-Made Pulse Generator]] — STAR Protocols, 2023; 장시간 camera·audio·biomedical clock drift 보정 — 인접
- [[Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling|Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling]] — Sensors, 2015; UAV imaging chain의 calibration·exposure timestamp 특성 — 인접
- [[A User-Configurable Timing and Navigation System for UAVs|A User-Configurable Timing and Navigation System for UAVs]] — Sensors, 2018; TOV/TOT/TOA와 sensor capture timestamp design — 인접
- [[Synchronized High-Speed Vision Sensor Network for Expansion of Field of View|Synchronized High-Speed Vision Sensor Network for Expansion of Field of View]] — Sensors, 2018; PTP 네트워크로 고속 카메라 shutter trigger를 맞춤 — 직접
- [[Development and Testing of a UAV Laser Scanner and Multispectral Camera System for Eco-Geomorphic Applications|Development and Testing of a UAV Laser Scanner and Multispectral Camera System for Eco-Geomorphic Applications]] — Sensors, 2021; event timestamp와 multisensor acquisition chain — 인접
- [[Camera, LiDAR, and IMU Spatiotemporal Calibration - Methodological Review and Research Perspectives|Camera, LiDAR, and IMU Spatiotemporal Calibration: Methodological Review and Research Perspectives]] — Sensors, 2025; heterogeneous sensors의 offset·jitter·drift review — 인접
- [[Reference Platform for ADAS Camera System Evaluation|Reference Platform for ADAS Camera System Evaluation]] — Sensors, 2025; PTP·hardware trigger와 acquired timestamp 기반 camera–LiDAR 평가 — 인접
- [[Online Temporal Calibration for Camera-IMU Systems - Theory and Algorithms|Online Temporal Calibration for Camera-IMU Systems: Theory and Algorithms]] — The International Journal of Robotics Research, 2014; offset의 식별 가능성과 degenerate motion 조건을 분석하고 constant/time-varying offset을 평가한다.

## 읽기 주의

이 주제 노드는 문헌 관계를 탐색하기 위한 분류다. 개별 논문의 전문 검토, 결과 재현, novelty 판단을 대신하지 않는다. 측정·좌표·시간 비교는 각 원문의 frame, unit, time base를 확인한 뒤 진행한다.
## 상위 관계도

- [[Research relationship map|문헌 관계 지도]]
