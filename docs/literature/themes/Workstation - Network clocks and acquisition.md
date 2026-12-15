---
색상그룹: "워크스테이션"
theme_id: "WS-NET"
type: literature-theme
track: "Workstation"
tags:
  - literature-theme
  - workstation-theme
  - graph-overview
---

# Workstation — Network clocks and acquisition

**범위:** NTP/PTP/gPTP, Ethernet/Wi-Fi delay, hardware trigger, distributed acquisition and receiver latency.

## 이 주제가 답하려는 질문

network clock agreement, acquisition timestamp, camera trigger, and packet receipt timing을 어떻게 나눠 검증할까?

## 연결된 SASL 후보

- [[Workstation - Integrated field reliability]]
- [[RFC 3550 - RTP and RTCP]]

## 동기화와 취득 체인의 구분

Network clock synchronization은 분산 장치의 시계를 맞추고, acquisition system은 sensor trigger·timestamp·전송·저장 이벤트를 만든다. NTP/PTP/gPTP의 clock agreement는 그 체인의 한 요소다. Network path asymmetry, queueing, packet arrival variation, device holdover, trigger-to-exposure latency는 별도 오차를 만든다. 따라서 network에서 작은 시계 오차를 보고했다는 사실만으로 camera exposure 시각이 같은 정확도로 맞는다고 결론내릴 수 없다.

[[RFC 3550 - RTP and RTCP]]의 NTP/RTP mapping, [[Practical Aspects of Cross-Vendor TSN Time Synchronization Using IEEE 802.1AS]]의 cross-vendor clock behavior, [[Large-Scale PTP - How Big Can It Get]]의 규모·운용 문제는 각기 다른 clock/network 질문을 다룬다. [[A User-Configurable Timing and Navigation System for UAVs]]와 [[Synchronized High-Speed Vision Sensor Network for Expansion of Field of View]]는 acquisition과 camera triggering이 연결되는 시스템 사례다.

## SASL에 필요한 end-to-end 검증

timestamp의 생성 위치와 의미를 camera, stream, receiver, workstation별로 명시한 뒤, 동일 optical event가 두 카메라에 찍힌 exposure 시각 및 수신 로그와 어떻게 대응되는지 확인한다. 장시간 drift, network delay 변화, drop/reconnect 뒤 holdover를 별도 조건으로 시험한다. 최종 연결 주장은 실제 움직임 시험에서 exposure 차이가 stereo 측정 오차로 전달되는 수치까지 있어야 한다.

## 대표 근거 표

| 논문 | 시스템·평가 증거 | 확인 범위와 SASL 관계 |
|---|---|---|
| [[Syntalos - A Software for Precise Synchronization of Simultaneous Multi-Modal Data Acquisition]] | CLOCK_MONOTONIC master에 장치 clocks를 맞추는 acquisition architecture를 24시간 이상 카메라·electrophysiology·microcontroller 취득으로 평가한다. 노트에는 independent external reference clock이 특정되지 않았다. | Abstract와 접근 가능한 method/evaluation 내용을 확인했다. Acquisition 설계 비교이며 SASL 장치·trigger를 직접 검증하지 않는다. |
| [[Practical Aspects of Cross-Vendor TSN Time Synchronization Using IEEE 802.1AS]] | 세 차례 multi-vendor TSN plugfest에서 gPTP interoperability와 parameter settings를 검토한다. Camera exposure reference는 note에 보고되지 않았다. | Abstract 및 접근 가능한 method/evaluation 내용을 확인했다. Network clock agreement가 exposure agreement를 뜻하지 않는다는 범위 구분에 참고한다. |

## 연결 논문 노드

- [[Clock Synchronization in Wireless Sensor Networks Using Least Common Multiple|Clock Synchronization in Wireless Sensor Networks Using Least Common Multiple]] — AEU – International Journal of Electronics and Communications, 2017; node clock offset·skew consensus 방식 — 인접
- [[Clock Synchronization for Wireless Sensor Networks - A Survey|Clock Synchronization for Wireless Sensor Networks: A Survey]] — Ad Hoc Networks, 2005; distributed sensor clock synchronization의 기본 taxonomy — 인접
- [[High-Speed Time-Resolved Tomographic Particle Shadow Velocimetry Using Smartphones|High-Speed Time-Resolved Tomographic Particle Shadow Velocimetry Using Smartphones]] — Applied Sciences, 2020; trigger-to-frame jitter와 고속 영상 acquisition — 인접
- [[Evolution of Network Time Synchronization Towards Nanoseconds Accuracy - A Survey|Evolution of Network Time Synchronization Towards Nanoseconds Accuracy: A Survey]] — Computer Communications, 2022; network delay·clock drift·PTP/NTP 방법 분류 — 인접
- [[UNIPD-BPE - Synchronized RGB-D and Inertial Data for Multimodal Body Pose Estimation and Tracking|UNIPD-BPE: Synchronized RGB-D and Inertial Data for Multimodal Body Pose Estimation and Tracking]] — Data, 2022; synchronized camera–IMU dataset와 acquisition setup — 인접
- [[Impact Analysis of Time Synchronization Error in Airborne Target Tracking Using a Heterogeneous Sensor Network|Impact Analysis of Time Synchronization Error in Airborne Target Tracking Using a Heterogeneous Sensor Network]] — Drones, 2024; sensor time error가 airborne tracking에 미치는 영향 — 인접
- [[An Inexpensive 3D Camera System Based on a Completely Synchronized Stereo Camera, Open-Source Software, and a Raspberry Pi for Accurate Fish Size, Position, and Swimming Speed|An Inexpensive 3D Camera System Based on a Completely Synchronized Stereo Camera, Open-Source Software, and a Raspberry Pi for Accurate Fish Size, Position, and Swimming Speed]] — Fishes, 2025; synchronized stereo acquisition을 실제 3D 측정에 적용 — 인접
- [[Conceptualization and First Realization Steps for a Multi-Camera System to Capture Tree Streamlining in Wind|Conceptualization and First Realization Steps for a Multi-Camera System to Capture Tree Streamlining in Wind]] — Forests, 2024; PTP 동기화 카메라 배열과 exposure skew의 공간 오차 — 직접
- [[Wireless Software Synchronization of Multiple Distributed Cameras|Wireless Software Synchronization of Multiple Distributed Cameras]] — ICCP, 2019; Wi-Fi network delay로 device clock을 맞춘 뒤 camera timestamp phase를 정렬한다.
- [[IEEE 1588 for Clock Synchronization in Industrial IoT and Related Applications|IEEE 1588 for Clock Synchronization in Industrial IoT and Related Applications]] — IEEE Access, 2020; PTP implementation과 synchronization error 요인 review — 인접
- [[Mitigation of Asymmetric Link Delays in IEEE 1588 Clock Synchronization Systems|Mitigation of Asymmetric Link Delays in IEEE 1588 Clock Synchronization Systems]] — IEEE Communications Letters, 2014; network timestamp asymmetry 보정 — 인접
- [[The Importance of Data Synchronization in Multiboard Acquisition Systems|The Importance of Data Synchronization in Multiboard Acquisition Systems]] — IEEE MELECON, 2020; distributed acquisition message latency와 sync 성능 — 인접
- [[Precise Synchronization Between LiDAR and Multiple Cameras for Autonomous Driving - An Adaptive Approach|Precise Synchronization Between LiDAR and Multiple Cameras for Autonomous Driving: An Adaptive Approach]] — IEEE Transactions on Intelligent Vehicles, 2025; 다중 카메라와 LiDAR 간 hardware trigger delay 추정 — 인접
- [[A General Approach to Spatiotemporal Calibration in Multisensor Systems|A General Approach to Spatiotemporal Calibration in Multisensor Systems]] — IEEE Transactions on Robotics, 2016; camera–IMU 및 stereo camera–laser range finder의 spatial/temporal calibration.
- [[Unified Temporal and Spatial Calibration for Multi-Sensor Systems|Unified Temporal and Spatial Calibration for Multi-Sensor Systems]] — IROS, 2013; continuous-time batch maximum-likelihood framework에서 time offset과 spatial transform을 joint 추정한다.
- [[Cost-Effective Solution to Synchronised Audio-Visual Data Capture Using Multiple Sensors|Cost-Effective Solution to Synchronised Audio-Visual Data Capture Using Multiple Sensors]] — Image and Vision Computing, 2011; 독립 clock의 offset/rate, trigger signal, timestamp 출처를 다중채널 audio interface로 기록하는 acquisition 설계.
- [[Wireless GPS-Based Phase-Locked Synchronization System for Outdoor Environment|Wireless GPS-Based Phase-Locked Synchronization System for Outdoor Environment]] — Journal of Biomechanics, 2012; GPS PPS 기반 무선 카메라 trigger 동기화 — 직접
- [[Practical Aspects of Cross-Vendor TSN Time Synchronization Using IEEE 802.1AS|Practical Aspects of Cross-Vendor TSN Time Synchronization Using IEEE 802.1AS]] — Journal of Sensor and Actuator Networks, 2025; multi-vendor gPTP interoperability와 clock behavior — 인접
- [[Construction of Multi-View Synchronized Video Acquisition System Using Android Smartphones and Its Evaluation of Synchronization|Construction of Multi-View Synchronized Video Acquisition System Using Android Smartphones and Its Evaluation of Synchronization]] — Journal of the Institute of Image Electronics Engineers of Japan, 2013; NTP 시계 보정과 스마트폰 trigger delay — 직접
- [[Correcting Time Offsets and Enclosure-Induced Measurement Distortions in LiDAR–Camera Systems|Correcting Time Offsets and Enclosure-Induced Measurement Distortions in LiDAR–Camera Systems]] — Measurement, 2026; trigger 없는 LiDAR–camera temporal offset 보정 — 인접
- [[Sensor Calibration for Autonomous Driving - A Survey|Sensor Calibration for Autonomous Driving: A Survey]] — Measurement, 2026; camera·LiDAR·IMU spatiotemporal calibration review — 인접
- [[Syntalos - A Software for Precise Synchronization of Simultaneous Multi-Modal Data Acquisition|Syntalos: A Software for Precise Synchronization of Simultaneous Multi-Modal Data Acquisition]] — Nature Communications, 2025; CLOCK_MONOTONIC master clock에 장치 clock을 정렬하고 24시간 이상 동기를 평가한 acquisition software.
- [[SST Anywhere—A Portable Solution for Wide Field Low Earth Orbit Surveillance|SST Anywhere—A Portable Solution for Wide Field Low Earth Orbit Surveillance]] — Remote Sensing, 2022; GNSS PPS 기반 camera trigger timing — 인접
- [[Large-Scale PTP - How Big Can It Get|Large-Scale PTP: How Big Can It Get?]] — SMPTE Motion Imaging Journal, 2017; 1000개 이상 media-network clock의 PTP scaling — 인접
- [[Protocol for Precise Signal Synchronization of Electrophysiology, Videography, and Audio Recordings Using a Custom-Made Pulse Generator|Protocol for Precise Signal Synchronization of Electrophysiology, Videography, and Audio Recordings Using a Custom-Made Pulse Generator]] — STAR Protocols, 2023; 장시간 camera·audio·biomedical clock drift 보정 — 인접
- [[The Development of a UAV-Borne Direct Georeferenced Photogrammetric Platform for Ground Control Point-Free Applications|The Development of a UAV-Borne Direct Georeferenced Photogrammetric Platform for Ground Control Point-Free Applications]] — Sensors, 2012; PPS-triggered camera/GNSS time mark — 인접
- [[A User-Configurable Timing and Navigation System for UAVs|A User-Configurable Timing and Navigation System for UAVs]] — Sensors, 2018; TOV/TOT/TOA와 sensor capture timestamp design — 인접
- [[Synchronized High-Speed Vision Sensor Network for Expansion of Field of View|Synchronized High-Speed Vision Sensor Network for Expansion of Field of View]] — Sensors, 2018; PTP 네트워크로 고속 카메라 shutter trigger를 맞춤 — 직접
- [[VersaVIS—An Open Versatile Multi-Camera Visual-Inertial Sensor Suite|VersaVIS—An Open Versatile Multi-Camera Visual-Inertial Sensor Suite]] — Sensors, 2020; 다중 camera/IMU triggering, exposure compensation, host-clock translation을 가진 hardware/software suite.
- [[Development and Testing of a UAV Laser Scanner and Multispectral Camera System for Eco-Geomorphic Applications|Development and Testing of a UAV Laser Scanner and Multispectral Camera System for Eco-Geomorphic Applications]] — Sensors, 2021; event timestamp와 multisensor acquisition chain — 인접
- [[Reference Platform for ADAS Camera System Evaluation|Reference Platform for ADAS Camera System Evaluation]] — Sensors, 2025; PTP·hardware trigger와 acquired timestamp 기반 camera–LiDAR 평가 — 인접

## 읽기 주의

이 주제 노드는 문헌 관계를 탐색하기 위한 분류다. 개별 논문의 전문 검토, 결과 재현, novelty 판단을 대신하지 않는다. 측정·좌표·시간 비교는 각 원문의 frame, unit, time base를 확인한 뒤 진행한다.
## 상위 관계도

- [[Research relationship map|문헌 관계 지도]]
