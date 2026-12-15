---
색상그룹: "워크스테이션"
theme_id: "WS-FIELD"
type: literature-theme
track: "Workstation"
tags:
  - literature-theme
  - workstation-theme
  - graph-overview
---

# Workstation — Field timing validation

**범위:** field acquisition systems, UAV image timing, heterogeneous sensor recording, repeatability and independent validation.

## 이 주제가 답하려는 질문

field runs에서 timing health와 physical capture-time accuracy를 어떤 independent evidence로 검증할까?

## 연결된 SASL 후보

- [[Workstation - Integrated field reliability]]
- [[Workstation - Camera clock drift]]

## 검증 증거의 단계

현장 동기화 주장은 아래 네 단계를 구분해 읽어야 한다.

1. 로그와 protocol timestamp가 손실 없이 기록되는가.
2. 여러 clock의 offset·rate·holdover가 장시간 안정적인가.
3. trigger 또는 optical reference에 대해 실제 frame/exposure 시점이 맞는가.
4. 해당 시간 오차가 움직이는 표적의 3D 측정 결과를 허용 범위 안에 두는가.

[[UNIPD-BPE - Synchronized RGB-D and Inertial Data for Multimodal Body Pose Estimation and Tracking]] 같은 동기화 데이터셋은 장치 간 동기 근거와 규모를 제공하지만, 대상·장비·평가 출력이 SASL과 같다고 볼 수는 없다. [[GNSS-based Time synchronisation of Stereo Images]]와 [[Technical Note - Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference]]는 실제 영상에서 시간 기준을 확인하는 방법을 보여준다. [[Impact Analysis of Time Synchronization Error in Airborne Target Tracking Using a Heterogeneous Sensor Network]]는 timing error가 후속 tracking/fusion 지표에 전달될 수 있음을 모델링하지만, 그 수치를 stereo target measurement 허용치로 직접 옮길 수 없다.

## SASL 현장 시험에 필요한 보고

[[Workstation - Camera clock drift]]의 clock-rate 결과, packet/frame drop, optical exposure 시각, 장비·연결 구성, 관측 시간, 환경 조건, 독립 기준의 불확실도를 같은 run ID로 묶어야 한다. 그 다음 움직임 속도와 거리별 3D 오차·반복성을 보고해야 시간 건강 상태와 실제 측정 정확도를 연결할 수 있다. 현재 후보 목록은 이 평가 단계를 비교할 문헌이지, 현장 stereo 노출 오차가 이미 입증됐다는 뜻이 아니다.

## 대표 근거 표

| 논문 | 취득 규모·참조·확인된 시간 결과 | 확인 범위와 SASL 관계 |
|---|---|---|
| [[UNIPD-BPE - Synchronized RGB-D and Inertial Data for Multimodal Body Pose Estimation and Tracking]] | Five daisy-chained Azure Kinect cameras, Xsens reference, 13.3 h / about 1.4 million RGB-D frames / 17 IMUs; 최대 inter-camera delay 640 μs를 보고한다. | Repository abstract와 PDF §3.4/conclusions 일부를 읽었다. 대규모 동기 acquisition 예지만 센서·응용이 UAV stereo와 다르다. |
| [[GNSS-based Time synchronisation of Stereo Images]] | 두 Sony ILX-LR1에 GNSS trigger와 LED board를 써 exposure latency를 측정한다. Trigger-to-exposure는 2.5 ms 미만, 보정 후 inter-camera exposure RMSE는 470 μs다. | Full 6-page conference contribution을 확인했다. Workstation 현장시험의 optical exposure reference 설계에 가깝다. |

## 연결 논문 노드

- [[High-Speed Time-Resolved Tomographic Particle Shadow Velocimetry Using Smartphones|High-Speed Time-Resolved Tomographic Particle Shadow Velocimetry Using Smartphones]] — Applied Sciences, 2020; trigger-to-frame jitter와 고속 영상 acquisition — 인접
- [[UNIPD-BPE - Synchronized RGB-D and Inertial Data for Multimodal Body Pose Estimation and Tracking|UNIPD-BPE: Synchronized RGB-D and Inertial Data for Multimodal Body Pose Estimation and Tracking]] — Data, 2022; synchronized camera–IMU dataset와 acquisition setup — 인접
- [[Impact Analysis of Time Synchronization Error in Airborne Target Tracking Using a Heterogeneous Sensor Network|Impact Analysis of Time Synchronization Error in Airborne Target Tracking Using a Heterogeneous Sensor Network]] — Drones, 2024; sensor time error가 airborne tracking에 미치는 영향 — 인접
- [[Modeling Varying Camera-IMU Time Offset in Optimization-Based Visual-Inertial Odometry|Modeling Varying Camera-IMU Time Offset in Optimization-Based Visual-Inertial Odometry]] — ECCV, 2018; 시간에 따라 변하는 camera–IMU offset 모델 — 인접
- [[An Inexpensive 3D Camera System Based on a Completely Synchronized Stereo Camera, Open-Source Software, and a Raspberry Pi for Accurate Fish Size, Position, and Swimming Speed|An Inexpensive 3D Camera System Based on a Completely Synchronized Stereo Camera, Open-Source Software, and a Raspberry Pi for Accurate Fish Size, Position, and Swimming Speed]] — Fishes, 2025; synchronized stereo acquisition을 실제 3D 측정에 적용 — 인접
- [[Technical Note - Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference|Technical Note: Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference]] — Forensic Science International: Reports, 2021; frame interval·frame skipping·rolling shutter 측정 — 직접
- [[DC-VINS - Dynamic Camera Visual Inertial Navigation System With Online Calibration|DC-VINS: Dynamic Camera Visual Inertial Navigation System With Online Calibration]] — ICCV Workshops, 2021; gimbal camera와 IMU의 changing extrinsic을 online 추정 — 인접
- [[Spatiotemporal LiDAR-IMU-Camera Calibration - A Targetless and IMU-Centric Approach Based on Continuous-Time Batch Optimization|Spatiotemporal LiDAR-IMU-Camera Calibration: A Targetless and IMU-Centric Approach Based on Continuous-Time Batch Optimization]] — IEEE CCDC, 2022; camera/LiDAR/IMU time offset와 extrinsic calibration — 인접
- [[Square-Root Inverse Filter-Based GNSS-Visual-Inertial Navigation|Square-Root Inverse Filter-Based GNSS-Visual-Inertial Navigation]] — IEEE ICRA, 2024; GNSS–visual–inertial calibration과 field UAV data — 인접
- [[Unleashing the Power of Discrete-Time State Representation - Ultrafast Target-Based IMU-Camera Spatial-Temporal Calibration|Unleashing the Power of Discrete-Time State Representation: Ultrafast Target-Based IMU-Camera Spatial-Temporal Calibration]] — IEEE ICRA, 2026; 빠른 camera–IMU spatial-temporal calibration — 인접
- [[MVINS - Tightly Coupled Mocap–Visual–Inertial Fusion for Global and Drift-Free Pose Estimation|MVINS: Tightly Coupled Mocap–Visual–Inertial Fusion for Global and Drift-Free Pose Estimation]] — IEEE Internet of Things Journal, 2024; online IMU–mocap spatiotemporal calibration — 인접
- [[The Importance of Data Synchronization in Multiboard Acquisition Systems|The Importance of Data Synchronization in Multiboard Acquisition Systems]] — IEEE MELECON, 2020; distributed acquisition message latency와 sync 성능 — 인접
- [[Camera - IMU Calibration Revisited|Camera/IMU Calibration Revisited]] — IEEE Sensors Journal, 2017; motion blur로 camera exposure time과 IMU offset 추정 — 직접
- [[GNSS-Aided Online Calibration of Camera Intrinsic and Extrinsic Parameters for Visual–Inertial Navigation Systems|GNSS-Aided Online Calibration of Camera Intrinsic and Extrinsic Parameters for Visual–Inertial Navigation Systems]] — IEEE Sensors Journal, 2025; GNSS 제약을 쓰는 online camera–IMU calibration — 인접
- [[Point Cloud-Based 3-D Tracking for Asynchronous and Uncalibrated Multicamera Systems|Point Cloud-Based 3-D Tracking for Asynchronous and Uncalibrated Multicamera Systems]] — IEEE Sensors Letters, 2025; asynchronous streams의 motion-signal alignment — 직접
- [[Sub-Millisecond Video Synchronization of Multiple Android Smartphones|Sub-Millisecond Video Synchronization of Multiple Android Smartphones]] — IEEE Sensors, 2021; Android timestamp model과 47기기 검증으로 smartphone camera sync/drift를 평가한다.
- [[Online Temporal Calibration Based on Modified Projection Model for Visual-Inertial Odometry|Online Temporal Calibration Based on Modified Projection Model for Visual-Inertial Odometry]] — IEEE TIM, 2020; EKF state에 camera–IMU time offset을 포함하는 online calibration.
- [[Targetless Spatiotemporal Calibration for Multiple Heterogeneous Cameras and IMUs Based on Continuous-Time Trajectory Estimation|Targetless Spatiotemporal Calibration for Multiple Heterogeneous Cameras and IMUs Based on Continuous-Time Trajectory Estimation]] — IEEE Transactions on Instrumentation and Measurement, 2023; rolling/global shutter camera와 여러 IMU의 joint calibration — 인접
- [[Rotation and Temporal Calibration of Event Camera and IMU Based on Contrast Maximization|Rotation and Temporal Calibration of Event Camera and IMU Based on Contrast Maximization]] — IEEE Transactions on Instrumentation and Measurement, 2025; event-camera/IMU의 temporal calibration — 인접
- [[Robust Real-Time LiDAR-Inertial Initialization|Robust Real-Time LiDAR-Inertial Initialization]] — IEEE/RSJ IROS, 2022; LiDAR–IMU time offset의 online calibration — 인접
- [[GNSS-based Time synchronisation of Stereo Images|GNSS-based Time Synchronisation of Stereo Images]] — ISPRS Archives, 2025; GNSS time reference를 이용한 stereo image time alignment.
- [[Time Synchronization of Consumer Cameras on Micro Aerial Vehicles|Time Synchronization of Consumer Cameras on Micro Aerial Vehicles]] — ISPRS Journal of Photogrammetry and Remote Sensing, 2017; consumer camera와 GNSS/IMU의 residual time delay를 aerial control로 추정한다.
- [[Construction of Multi-View Synchronized Video Acquisition System Using Android Smartphones and Its Evaluation of Synchronization|Construction of Multi-View Synchronized Video Acquisition System Using Android Smartphones and Its Evaluation of Synchronization]] — Journal of the Institute of Image Electronics Engineers of Japan, 2013; NTP 시계 보정과 스마트폰 trigger delay — 직접
- [[Correcting Time Offsets and Enclosure-Induced Measurement Distortions in LiDAR–Camera Systems|Correcting Time Offsets and Enclosure-Induced Measurement Distortions in LiDAR–Camera Systems]] — Measurement, 2026; trigger 없는 LiDAR–camera temporal offset 보정 — 인접
- [[Lightweight Standalone Temporal Calibration for Visual-Inertial Odometry on Resource-Constrained Embedded Systems|Lightweight Standalone Temporal Calibration for Visual-Inertial Odometry on Resource-Constrained Embedded Systems]] — Measurement, 2026; embedded VIO용 closed-form camera–IMU time offset — 인접
- [[Syntalos - A Software for Precise Synchronization of Simultaneous Multi-Modal Data Acquisition|Syntalos: A Software for Precise Synchronization of Simultaneous Multi-Modal Data Acquisition]] — Nature Communications, 2025; CLOCK_MONOTONIC master clock에 장치 clock을 정렬하고 24시간 이상 동기를 평가한 acquisition software.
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
- [[A User-Configurable Timing and Navigation System for UAVs|A User-Configurable Timing and Navigation System for UAVs]] — Sensors, 2018; TOV/TOT/TOA와 sensor capture timestamp design — 인접
- [[Synchronized High-Speed Vision Sensor Network for Expansion of Field of View|Synchronized High-Speed Vision Sensor Network for Expansion of Field of View]] — Sensors, 2018; PTP 네트워크로 고속 카메라 shutter trigger를 맞춤 — 직접
- [[Evaluation of the Georeferencing Accuracy of a Photogrammetric Model Using a Quadrocopter with Onboard GNSS RTK|Evaluation of the Georeferencing Accuracy of a Photogrammetric Model Using a Quadrocopter with Onboard GNSS RTK]] — Sensors, 2020; onboard GNSS-RTK와 camera image georeferencing — 인접
- [[VersaVIS—An Open Versatile Multi-Camera Visual-Inertial Sensor Suite|VersaVIS—An Open Versatile Multi-Camera Visual-Inertial Sensor Suite]] — Sensors, 2020; 다중 camera/IMU triggering, exposure compensation, host-clock translation을 가진 hardware/software suite.
- [[Development and Testing of a UAV Laser Scanner and Multispectral Camera System for Eco-Geomorphic Applications|Development and Testing of a UAV Laser Scanner and Multispectral Camera System for Eco-Geomorphic Applications]] — Sensors, 2021; event timestamp와 multisensor acquisition chain — 인접
- [[A Stereo Synchronization Method for Consumer-Grade Video Cameras to Measure Multi-Target 3D Displacement Using Image Processing in Shake Table Experiments|A Stereo Synchronization Method for Consumer-Grade Video Cameras]] — Sensors, 2025; consumer camera image processing으로 multi-target displacement 시퀀스를 정렬한다.
- [[Camera, LiDAR, and IMU Spatiotemporal Calibration - Methodological Review and Research Perspectives|Camera, LiDAR, and IMU Spatiotemporal Calibration: Methodological Review and Research Perspectives]] — Sensors, 2025; heterogeneous sensors의 offset·jitter·drift review — 인접
- [[Reference Platform for ADAS Camera System Evaluation|Reference Platform for ADAS Camera System Evaluation]] — Sensors, 2025; PTP·hardware trigger와 acquired timestamp 기반 camera–LiDAR 평가 — 인접
- [[Targetless Radar–Camera Calibration via Trajectory Alignment|Targetless Radar–Camera Calibration via Trajectory Alignment]] — Sensors, 2025; trajectory alignment로 camera–radar timing mismatch 처리 — 인접

## 읽기 주의

이 주제 노드는 문헌 관계를 탐색하기 위한 분류다. 개별 논문의 전문 검토, 결과 재현, novelty 판단을 대신하지 않는다. 측정·좌표·시간 비교는 각 원문의 frame, unit, time base를 확인한 뒤 진행한다.
## 상위 관계도

- [[Research relationship map|문헌 관계 지도]]
