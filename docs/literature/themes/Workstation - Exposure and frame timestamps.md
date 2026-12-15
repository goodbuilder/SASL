---
색상그룹: "워크스테이션"
theme_id: "WS-EXPO"
type: literature-theme
track: "Workstation"
tags:
  - literature-theme
  - workstation-theme
  - graph-overview
---

# Workstation — Exposure and frame timestamps

**범위:** sensor exposure window, frame timestamp reconstruction, rolling shutter, coded light, trigger latency.

## 이 주제가 답하려는 질문

camera frame timestamp가 실제 exposure start/mid/end와 얼마나 일치하는가?

## 연결된 SASL 후보

- [[Workstation - Camera clock drift]]
- [[Sub-frame timestamping of a camera network using a coded light signal]]
- [[RocSync - Millisecond-Accurate Temporal Synchronization for Heterogeneous Camera Systems]]

## 시간 표식이 가리키는 시점

카메라에서 저장·전송되는 “frame timestamp”가 exposure 시작, 중앙, 종료, trigger 입력, encoder timestamp, host 수신 중 어느 시점을 뜻하는지 장치별로 확인해야 한다. [[Technical Note - Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference]]는 GPS 기준 광신호로 frame interval, 누락 frame, exposure와 rolling-shutter 동작을 관측하는 사례다. [[Sub-frame timestamping of a camera network using a coded light signal]]은 coded light의 frame 내 위치를 이용해 timestamp를 복원한다. timestamp를 재구성하는 방법과 실제 sensor exposure를 계측하는 방법은 측정 계약을 확인한 뒤 비교해야 한다.

Global shutter frame 사이의 inter-camera skew는 두 카메라의 exposure 시점 차이다. Rolling shutter는 한 프레임 안에서도 row 위치에 따라 노출 시점이 변한다. 둘은 동시에 존재할 수 있지만 같은 오차량은 아니며, 한 개의 frame timestamp만으로 rolling-shutter row timing을 대표할 수 없다.

## SASL에 필요한 관측

정지 표적은 시간 skew가 있어도 위치 오차를 드러내지 않을 수 있다. 알려진 속도로 움직이는 표적 또는 움직이는 camera를 사용해 optical timing event, frame metadata, 실제 exposure marker를 나란히 기록하고, 움직임·방향·노출 조건을 바꿔 검증해야 한다. 최종 출력은 timestamp 오차만이 아니라 해당 조건의 stereo 3D position error와 함께 보고한다.

## 대표 근거 표

| 논문 | 기록·복원한 시간량과 평가 조건 | 확인 범위와 SASL 관계 |
|---|---|---|
| [[Technical Note - Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference]] | GPS로 구동한 SEXTA LED panel로 frame interval, dropped frame, exposure, rolling shutter를 측정한다. DSLR 및 기존 시험된 dashboard camera에서 2 ms time resolution을 보고한다. | Publisher abstract/highlights only. Frame interval과 row timing을 global inter-camera exposure skew와 분리하는 데 쓴다. |
| [[Sub-frame timestamping of a camera network using a coded light signal]] | Shared view의 coded LED pixel intensity로 frame time을 복원한다. Simulation, indoor test, tower-crane outdoor recording을 포함하고 outdoor timestamp uncertainty는 frame interval의 1.65%로 보고됐다. | 노트에는 전문 확인 범위가 따로 명시되지 않았다. Offline timestamp reconstruction 결과이지 SASL stream-clock rate 통계와 같지 않다. |

## 연결 논문 노드

- [[High-Speed Time-Resolved Tomographic Particle Shadow Velocimetry Using Smartphones|High-Speed Time-Resolved Tomographic Particle Shadow Velocimetry Using Smartphones]] — Applied Sciences, 2020; trigger-to-frame jitter와 고속 영상 acquisition — 인접
- [[Spatio-Temporal Alignment of Non-Overlapping Sequences From Independently Panning Cameras|Spatio-Temporal Alignment of Non-Overlapping Sequences From Independently Panning Cameras]] — CVPR, 2017; 비중첩·독립 이동 카메라 sequence 정렬 — 직접
- [[Self-Calibration of Omnidirectional Multi-Cameras Including Synchronization and Rolling Shutter|Self-Calibration of Omnidirectional Multi-Cameras Including Synchronization and Rolling Shutter]] — Computer Vision and Image Understanding, 2017; 360° camera의 time offset, line delay, pose와 intrinsic parameter를 함께 추정한다.
- [[Realtime Time Synchronized Event-Based Stereo|Realtime Time Synchronized Event-Based Stereo]] — ECCV, 2018; event stereo의 실시간 시간축 정렬 — 인접
- [[Stereoscopic PIV Measurements Using Low-Cost Action Cameras|Stereoscopic PIV Measurements Using Low-Cost Action Cameras]] — Experiments in Fluids, 2020; pulsed illumination·rolling shutter로 stereo 영상 정렬 — 직접
- [[An Inexpensive 3D Camera System Based on a Completely Synchronized Stereo Camera, Open-Source Software, and a Raspberry Pi for Accurate Fish Size, Position, and Swimming Speed|An Inexpensive 3D Camera System Based on a Completely Synchronized Stereo Camera, Open-Source Software, and a Raspberry Pi for Accurate Fish Size, Position, and Swimming Speed]] — Fishes, 2025; synchronized stereo acquisition을 실제 3D 측정에 적용 — 인접
- [[Technical Note - Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference|Technical Note: Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference]] — Forensic Science International: Reports, 2021; frame interval·frame skipping·rolling shutter 측정 — 직접
- [[Conceptualization and First Realization Steps for a Multi-Camera System to Capture Tree Streamlining in Wind|Conceptualization and First Realization Steps for a Multi-Camera System to Capture Tree Streamlining in Wind]] — Forests, 2024; PTP 동기화 카메라 배열과 exposure skew의 공간 오차 — 직접
- [[Multi-Video Temporal Synchronization by Matching Pose Features of Shared Moving Subjects|Multi-Video Temporal Synchronization by Matching Pose Features of Shared Moving Subjects]] — ICCV Workshops, 2019; 서로 다른 시야의 사람 pose로 영상 sync — 직접
- [[Humans as a Calibration Pattern - Dynamic 3D Scene Reconstruction from Unsynchronized and Uncalibrated Videos|Humans as a Calibration Pattern: Dynamic 3D Scene Reconstruction from Unsynchronized and Uncalibrated Videos]] — ICCV, 2025; 인간 움직임으로 time offset과 카메라 pose 초기화 — 인접
- [[Synchronization of Multiple Videos|Synchronization of Multiple Videos]] — ICCV, 2025; 여러 영상의 global temporal alignment — 인접
- [[Mitigation of Asymmetric Link Delays in IEEE 1588 Clock Synchronization Systems|Mitigation of Asymmetric Link Delays in IEEE 1588 Clock Synchronization Systems]] — IEEE Communications Letters, 2014; network timestamp asymmetry 보정 — 인접
- [[Clustering and Synchronizing Multi-Camera Video via Landmark Cross-Correlation|Clustering and Synchronizing Multi-Camera Video via Landmark Cross-Correlation]] — IEEE ICASSP, 2012; audio landmark로 분산 카메라 영상 묶기와 정렬 — 직접
- [[Multi-Channel Video Capture Based on DirectShow|Multi-Channel Video Capture Based on DirectShow]] — IEEE ICISE, 2010; 두 USB 카메라의 동시 capture와 encoding system — 인접
- [[The Importance of Data Synchronization in Multiboard Acquisition Systems|The Importance of Data Synchronization in Multiboard Acquisition Systems]] — IEEE MELECON, 2020; distributed acquisition message latency와 sync 성능 — 인접
- [[Camera - IMU Calibration Revisited|Camera/IMU Calibration Revisited]] — IEEE Sensors Journal, 2017; motion blur로 camera exposure time과 IMU offset 추정 — 직접
- [[Point Cloud-Based 3-D Tracking for Asynchronous and Uncalibrated Multicamera Systems|Point Cloud-Based 3-D Tracking for Asynchronous and Uncalibrated Multicamera Systems]] — IEEE Sensors Letters, 2025; asynchronous streams의 motion-signal alignment — 직접
- [[Sub-Millisecond Video Synchronization of Multiple Android Smartphones|Sub-Millisecond Video Synchronization of Multiple Android Smartphones]] — IEEE Sensors, 2021; Android timestamp model과 47기기 검증으로 smartphone camera sync/drift를 평가한다.
- [[Video Camera Latency Analysis and Measurement|Video Camera Latency Analysis and Measurement]] — IEEE Transactions on Circuits and Systems for Video Technology, 2021; capture-to-output latency 측정과 sub-frame timing — 직접
- [[Precise Synchronization Between LiDAR and Multiple Cameras for Autonomous Driving - An Adaptive Approach|Precise Synchronization Between LiDAR and Multiple Cameras for Autonomous Driving: An Adaptive Approach]] — IEEE Transactions on Intelligent Vehicles, 2025; 다중 카메라와 LiDAR 간 hardware trigger delay 추정 — 인접
- [[Synchronization of Multi-Camera Video Recordings Based on Audio|Synchronization of Multi-Camera Video Recordings Based on Audio]] — IEEE Transactions on Multimedia, 2010; audio-visual event로 여러 영상의 offset 보정 — 직접
- [[GNSS-based Time synchronisation of Stereo Images|GNSS-based Time Synchronisation of Stereo Images]] — ISPRS Archives, 2025; GNSS time reference를 이용한 stereo image time alignment.
- [[Time Synchronization of Consumer Cameras on Micro Aerial Vehicles|Time Synchronization of Consumer Cameras on Micro Aerial Vehicles]] — ISPRS Journal of Photogrammetry and Remote Sensing, 2017; consumer camera와 GNSS/IMU의 residual time delay를 aerial control로 추정한다.
- [[Wireless GPS-Based Phase-Locked Synchronization System for Outdoor Environment|Wireless GPS-Based Phase-Locked Synchronization System for Outdoor Environment]] — Journal of Biomechanics, 2012; GPS PPS 기반 무선 카메라 trigger 동기화 — 직접
- [[Cameras as Clocks|Cameras as Clocks]] — Journal of Glaciology, 2013; consumer camera의 clock drift, timestamp resolution/precision과 UTC calibration을 다룬다.
- [[Construction of Multi-View Synchronized Video Acquisition System Using Android Smartphones and Its Evaluation of Synchronization|Construction of Multi-View Synchronized Video Acquisition System Using Android Smartphones and Its Evaluation of Synchronization]] — Journal of the Institute of Image Electronics Engineers of Japan, 2013; NTP 시계 보정과 스마트폰 trigger delay — 직접
- [[Research on Time Synchronization Between Video Cameras and Between Video Camera and GNSS for Person Measurement|Research on Time Synchronization Between Video Cameras and Between Video Camera and GNSS for Person Measurement]] — Journal of the Japan Society of Photogrammetry and Remote Sensing, 2021; 카메라 간 및 카메라–GNSS의 time synchronization — 직접
- [[Sub-frame timestamping of a camera network using a coded light signal|Sub-Frame Timestamping of a Camera Network Using a Coded Light Signal]] — Measurement, 2024; coded LED 패턴에서 frame timestamp를 사후 복원하고 outdoor 오차를 평가한다.
- [[Correcting Time Offsets and Enclosure-Induced Measurement Distortions in LiDAR–Camera Systems|Correcting Time Offsets and Enclosure-Induced Measurement Distortions in LiDAR–Camera Systems]] — Measurement, 2026; trigger 없는 LiDAR–camera temporal offset 보정 — 인접
- [[Multi-Camera Trajectory Matching Based on Hierarchical Clustering and Constraints|Multi-Camera Trajectory Matching Based on Hierarchical Clustering and Constraints]] — Multimedia Tools and Applications, 2023; frame scale·offset으로 camera trajectory를 정렬 — 인접
- [[A Lightweight Hyperspectral Mapping System and Photogrammetric Processing Chain for Unmanned Aerial Vehicles|A Lightweight Hyperspectral Mapping System and Photogrammetric Processing Chain for Unmanned Aerial Vehicles]] — Remote Sensing, 2014; camera, spectrometer, GNSS/INS exposure timing integration — 인접
- [[New Strategies for Time Delay Estimation during System Calibration for UAV-Based GNSS - INS-Assisted Imaging Systems|New Strategies for Time Delay Estimation during System Calibration for UAV-Based GNSS/INS-Assisted Imaging Systems]] — Remote Sensing, 2019; GNSS/INS event marker와 image mid-exposure delay 추정 — 직접
- [[Implementation and Validation of a High Accuracy UAV-Photogrammetry Based Rail Track Inspection System|Implementation and Validation of a High Accuracy UAV-Photogrammetry Based Rail Track Inspection System]] — Remote Sensing, 2021; exposure·motion blur 조건의 UAV inspection — 인접
- [[SST Anywhere—A Portable Solution for Wide Field Low Earth Orbit Surveillance|SST Anywhere—A Portable Solution for Wide Field Low Earth Orbit Surveillance]] — Remote Sensing, 2022; GNSS PPS 기반 camera trigger timing — 인접
- [[Protocol for Precise Signal Synchronization of Electrophysiology, Videography, and Audio Recordings Using a Custom-Made Pulse Generator|Protocol for Precise Signal Synchronization of Electrophysiology, Videography, and Audio Recordings Using a Custom-Made Pulse Generator]] — STAR Protocols, 2023; 장시간 camera·audio·biomedical clock drift 보정 — 인접
- [[The Development of a UAV-Borne Direct Georeferenced Photogrammetric Platform for Ground Control Point-Free Applications|The Development of a UAV-Borne Direct Georeferenced Photogrammetric Platform for Ground Control Point-Free Applications]] — Sensors, 2012; PPS-triggered camera/GNSS time mark — 인접
- [[Frame Synchronization of High-Speed Vision Sensors with Respect to Temporally Encoded Illumination in Highly Dynamic Environments|Frame Synchronization of High-Speed Vision Sensors with Respect to Temporally Encoded Illumination in Highly Dynamic Environments]] — Sensors, 2013; temporally encoded illumination으로 고속 frame timing — 직접
- [[Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling|Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling]] — Sensors, 2015; UAV imaging chain의 calibration·exposure timestamp 특성 — 인접
- [[New Calibration Method Using Low Cost MEMS IMUs to Verify the Performance of UAV-Borne MMS Payloads|New Calibration Method Using Low Cost MEMS IMUs to Verify the Performance of UAV-Borne MMS Payloads]] — Sensors, 2015; camera exposure delay와 IMU boresight/lever-arm calibration — 인접
- [[Stroboscope Based Synchronization of Full Frame CCD Sensors|Stroboscope Based Synchronization of Full Frame CCD Sensors]] — Sensors, 2017; strobe smear로 frame phase 정렬 — 직접
- [[Video Synchronization With Bit-Rate Signals and Correntropy Function|Video Synchronization With Bit-Rate Signals and Correntropy Function]] — Sensors, 2017; bit-rate illumination signal로 카메라 동기화 — 직접
- [[A User-Configurable Timing and Navigation System for UAVs|A User-Configurable Timing and Navigation System for UAVs]] — Sensors, 2018; TOV/TOT/TOA와 sensor capture timestamp design — 인접
- [[Synchronized High-Speed Vision Sensor Network for Expansion of Field of View|Synchronized High-Speed Vision Sensor Network for Expansion of Field of View]] — Sensors, 2018; PTP 네트워크로 고속 카메라 shutter trigger를 맞춤 — 직접
- [[VersaVIS—An Open Versatile Multi-Camera Visual-Inertial Sensor Suite|VersaVIS—An Open Versatile Multi-Camera Visual-Inertial Sensor Suite]] — Sensors, 2020; 다중 camera/IMU triggering, exposure compensation, host-clock translation을 가진 hardware/software suite.
- [[Development and Testing of a UAV Laser Scanner and Multispectral Camera System for Eco-Geomorphic Applications|Development and Testing of a UAV Laser Scanner and Multispectral Camera System for Eco-Geomorphic Applications]] — Sensors, 2021; event timestamp와 multisensor acquisition chain — 인접
- [[Semantically Synchronizing Multiple-Camera Systems with Human Pose Estimation|Semantically Synchronizing Multiple-Camera Systems with Human Pose Estimation]] — Sensors, 2021; pose·epipolar cost로 multi-camera sub-frame alignment — 직접
- [[Sub-Frame Evaluation of Frame Synchronization for Camera Network Using Linearly Oscillating Light Spot|Sub-Frame Evaluation of Frame Synchronization for Camera Network Using Linearly Oscillating Light Spot]] — Sensors, 2021; 촬영된 oscillating light spot으로 frame synchronization을 sub-millisecond 수준 평가한다.
- [[Spatio-Temporal Calibration of Multiple Kinect Cameras Using 3D Human Pose|Spatio-Temporal Calibration of Multiple Kinect Cameras Using 3D Human Pose]] — Sensors, 2022; pose 기반으로 camera stream의 time shift와 공간 관계 추정 — 직접
- [[Subframe-Level Synchronization in Multi-Camera System Using Time-Calibrated Video|Subframe-Level Synchronization in Multi-Camera System Using Time-Calibrated Video]] — Sensors, 2024; time-calibrated video를 이용한 subframe multi-camera synchronization.
- [[Temporal Super-Resolution Using a Multi-Channel Illumination Source|Temporal Super-Resolution Using a Multi-Channel Illumination Source]] — Sensors, 2024; 여러 LED 채널의 exposure code로 temporal sampling 확장 — 인접
- [[Wand-Based Calibration of Unsynchronized Multiple Cameras for 3D Localization|Wand-Based Calibration of Unsynchronized Multiple Cameras for 3D Localization]] — Sensors, 2024; wand 관측에서 카메라 시간·공간 정렬 — 직접
- [[Reference Platform for ADAS Camera System Evaluation|Reference Platform for ADAS Camera System Evaluation]] — Sensors, 2025; PTP·hardware trigger와 acquired timestamp 기반 camera–LiDAR 평가 — 인접
- [[RocSync - Millisecond-Accurate Temporal Synchronization for Heterogeneous Camera Systems|RocSync: Millisecond-Accurate Temporal Synchronization for Heterogeneous Camera Systems]] — Sensors, 2026; LED Clock의 exposure window와 local clock의 offset/drift를 비교한다.
- [[Rolling Shutter Camera Synchronization with Sub-Millisecond Accuracy|Rolling Shutter Camera Synchronization with Sub-Millisecond Accuracy]] — VISAPP, 2017; rolling-shutter row delay와 flash event를 이용해 비중첩 camera도 align한다.

## 읽기 주의

이 주제 노드는 문헌 관계를 탐색하기 위한 분류다. 개별 논문의 전문 검토, 결과 재현, novelty 판단을 대신하지 않는다. 측정·좌표·시간 비교는 각 원문의 frame, unit, time base를 확인한 뒤 진행한다.
## 상위 관계도

- [[Research relationship map|문헌 관계 지도]]
