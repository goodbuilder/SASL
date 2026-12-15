---
색상그룹: "워크스테이션"
theme_id: "WS-VIDEO"
type: literature-theme
track: "Workstation"
tags:
  - literature-theme
  - workstation-theme
  - graph-overview
---

# Workstation — Content-based video synchronization

**범위:** audio/visual events, feature trajectories, human pose, unsynchronized and non-overlapping camera views.

## 이 주제가 답하려는 질문

공통 hardware trigger 없이 camera streams를 frame/sub-frame 수준으로 정렬할 수 있는 조건은 무엇인가?

## 연결된 SASL 후보

- [[A Stereo Synchronization Method for Consumer-Grade Video Cameras to Measure Multi-Target 3D Displacement Using Image Processing in Shake Table Experiments]]
- [[Subframe-Level Synchronization in Multi-Camera System Using Time-Calibrated Video]]

## 문헌에서 드러나는 정렬 신호의 차이

문헌의 정렬 신호는 서로 다르므로 하나의 “영상 특징 방식”으로 묶으면 안 된다.

- Audio landmark fingerprinting은 [[Clustering and Synchronizing Multi-Camera Video via Landmark Cross-Correlation]]에서 쓰인다. 같은 사건의 녹음끼리 군집화하고 상대 시각을 맞추는 방법이며, 영상 feature나 sensor exposure를 직접 측정하지 않는다.
- Visual feature·trajectory 계열은 [[Feature-Based Multi-Video Synchronization with Subframe Accuracy]], [[Temporal Synchronization of Non-Overlapping Videos Using Known Object Motion]], [[Spatio-Temporal Alignment of Non-Overlapping Sequences From Independently Panning Cameras]]처럼 공통 특징, 대상 움직임, 또는 비중첩 배경·trajectory 관계를 이용한다.
- Recorded time-calibrated reference video 방식인 [[Subframe-Level Synchronization in Multi-Camera System Using Time-Calibrated Video]]는 사전 촬영한 시간 기준 영상을 이용해 local-to-global time mapping을 구하고 frame timestamp를 다시 쓴 뒤 interpolation한다. 요약된 방법은 영상 안의 대응 feature만으로 상대 시간을 추정하는 방식과 다르다.
- [[A Stereo Synchronization Method for Consumer-Grade Video Cameras to Measure Multi-Target 3D Displacement Using Image Processing in Shake Table Experiments]]는 shake-table target motion과 stereo reprojection error를 이용해 영상 pair의 lag와 subframe offset을 정렬한다.

Video-based methods can align streams offline when a shared event is visible in the recordings; repeated patterns, occlusion, low-texture or static scenes, and independently moving targets can make correspondence ambiguous. Audio fingerprinting instead requires a shared audible event. For either signal family, estimate alignment error against an independent reference; video alignment alone does not validate sensor exposure timing.

## SASL에 적용할 때의 대조

후보 알고리즘을 평가한다면 ground-truth time code나 coded optical signal을 기준으로 offset·drift·frame/subframe 오차를 측정하고, 학습 또는 정렬에 사용하지 않은 움직임 조건에서 재평가한다. 그 다음에만 동기화 전후의 triangulated 3D 오차 변화를 해석한다. Audio event 정렬, time-calibrated video mapping, visual motion alignment, optical exposure validation은 각각 다른 측정량으로 보고한다.

## 대표 근거 표

| 논문 | 정렬 신호·평가 근거 | 확인 범위와 SASL 관계 |
|---|---|---|
| [[Clustering and Synchronizing Multi-Camera Video via Landmark Cross-Correlation]] | Landmark-based audio fingerprinting으로 같은 event의 녹음을 묶고 상대 timing을 구하며 non-overlapping portions를 정렬한다. 원문 근거는 저자 공개 PDF의 abstract와 관련 method/evaluation 발췌다. | 전문 전체를 체계적으로 검토한 것은 아니다. Audio event alignment이며 공통 영상 feature나 sensor exposure 시각을 측정한 논문이 아니다. |
| [[Subframe-Level Synchronization in Multi-Camera System Using Time-Calibrated Video]] | 대상 장면 전에 time-calibrated reference video를 찍고 local-to-global time 관계로 frame timestamp를 다시 쓴 뒤 interpolation한다. 확인된 note에는 구체 test dataset/reference가 적혀 있지 않다. | Publisher abstract와 method summary를 확인했다. Offline frame alignment이며 exposure accuracy는 별도 확인 대상이다. |
| [[A Stereo Synchronization Method for Consumer-Grade Video Cameras to Measure Multi-Target 3D Displacement Using Image Processing in Shake Table Experiments]] | Reprojection-error lag 추정과 polynomial subframe interpolation을 motion-capture reference, laboratory 및 structural shake-table setups에서 평가한다. Abstract와 synchronization/results 절을 확인했다. | Table/discussion은 RMSE reduction 78.97%, abstract는 78.79%를 제시한다. 수치를 인용하기 전 discrepancy를 해결해야 하며, 표적 변위 결과를 SASL 절대 위치 정확도로 일반화하지 않는다. |

## 연결 논문 노드

- [[Clock Synchronization in Wireless Sensor Networks Using Least Common Multiple|Clock Synchronization in Wireless Sensor Networks Using Least Common Multiple]] — AEU – International Journal of Electronics and Communications, 2017; node clock offset·skew consensus 방식 — 인접
- [[Clock Synchronization for Wireless Sensor Networks - A Survey|Clock Synchronization for Wireless Sensor Networks: A Survey]] — Ad Hoc Networks, 2005; distributed sensor clock synchronization의 기본 taxonomy — 인접
- [[High-Speed Time-Resolved Tomographic Particle Shadow Velocimetry Using Smartphones|High-Speed Time-Resolved Tomographic Particle Shadow Velocimetry Using Smartphones]] — Applied Sciences, 2020; trigger-to-frame jitter와 고속 영상 acquisition — 인접
- [[On the Two-View Geometry of Unsynchronized Cameras|On the Two-View Geometry of Unsynchronized Cameras]] — CVPR, 2017; unknown temporal shift를 포함한 two-view fundamental matrix/homography 추정.
- [[Spatio-Temporal Alignment of Non-Overlapping Sequences From Independently Panning Cameras|Spatio-Temporal Alignment of Non-Overlapping Sequences From Independently Panning Cameras]] — CVPR, 2017; 비중첩·독립 이동 카메라 sequence 정렬 — 직접
- [[Evolution of Network Time Synchronization Towards Nanoseconds Accuracy - A Survey|Evolution of Network Time Synchronization Towards Nanoseconds Accuracy: A Survey]] — Computer Communications, 2022; network delay·clock drift·PTP/NTP 방법 분류 — 인접
- [[Self-Calibration of Omnidirectional Multi-Cameras Including Synchronization and Rolling Shutter|Self-Calibration of Omnidirectional Multi-Cameras Including Synchronization and Rolling Shutter]] — Computer Vision and Image Understanding, 2017; 360° camera의 time offset, line delay, pose와 intrinsic parameter를 함께 추정한다.
- [[Feature-Based Multi-Video Synchronization with Subframe Accuracy|Feature-Based Multi-Video Synchronization with Subframe Accuracy]] — DAGM/GCPR, 2012; feature trajectory와 RANSAC으로 여러 비디오의 subframe alignment를 구한다.
- [[UNIPD-BPE - Synchronized RGB-D and Inertial Data for Multimodal Body Pose Estimation and Tracking|UNIPD-BPE: Synchronized RGB-D and Inertial Data for Multimodal Body Pose Estimation and Tracking]] — Data, 2022; synchronized camera–IMU dataset와 acquisition setup — 인접
- [[Impact Analysis of Time Synchronization Error in Airborne Target Tracking Using a Heterogeneous Sensor Network|Impact Analysis of Time Synchronization Error in Airborne Target Tracking Using a Heterogeneous Sensor Network]] — Drones, 2024; sensor time error가 airborne tracking에 미치는 영향 — 인접
- [[Realtime Time Synchronized Event-Based Stereo|Realtime Time Synchronized Event-Based Stereo]] — ECCV, 2018; event stereo의 실시간 시간축 정렬 — 인접
- [[Stereoscopic PIV Measurements Using Low-Cost Action Cameras|Stereoscopic PIV Measurements Using Low-Cost Action Cameras]] — Experiments in Fluids, 2020; pulsed illumination·rolling shutter로 stereo 영상 정렬 — 직접
- [[An Inexpensive 3D Camera System Based on a Completely Synchronized Stereo Camera, Open-Source Software, and a Raspberry Pi for Accurate Fish Size, Position, and Swimming Speed|An Inexpensive 3D Camera System Based on a Completely Synchronized Stereo Camera, Open-Source Software, and a Raspberry Pi for Accurate Fish Size, Position, and Swimming Speed]] — Fishes, 2025; synchronized stereo acquisition을 실제 3D 측정에 적용 — 인접
- [[Technical Note - Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference|Technical Note: Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference]] — Forensic Science International: Reports, 2021; frame interval·frame skipping·rolling shutter 측정 — 직접
- [[Conceptualization and First Realization Steps for a Multi-Camera System to Capture Tree Streamlining in Wind|Conceptualization and First Realization Steps for a Multi-Camera System to Capture Tree Streamlining in Wind]] — Forests, 2024; PTP 동기화 카메라 배열과 exposure skew의 공간 오차 — 직접
- [[Multi-Video Temporal Synchronization by Matching Pose Features of Shared Moving Subjects|Multi-Video Temporal Synchronization by Matching Pose Features of Shared Moving Subjects]] — ICCV Workshops, 2019; 서로 다른 시야의 사람 pose로 영상 sync — 직접
- [[Humans as a Calibration Pattern - Dynamic 3D Scene Reconstruction from Unsynchronized and Uncalibrated Videos|Humans as a Calibration Pattern: Dynamic 3D Scene Reconstruction from Unsynchronized and Uncalibrated Videos]] — ICCV, 2025; 인간 움직임으로 time offset과 카메라 pose 초기화 — 인접
- [[Synchronization of Multiple Videos|Synchronization of Multiple Videos]] — ICCV, 2025; 여러 영상의 global temporal alignment — 인접
- [[IEEE 1588 for Clock Synchronization in Industrial IoT and Related Applications|IEEE 1588 for Clock Synchronization in Industrial IoT and Related Applications]] — IEEE Access, 2020; PTP implementation과 synchronization error 요인 review — 인접
- [[Mitigation of Asymmetric Link Delays in IEEE 1588 Clock Synchronization Systems|Mitigation of Asymmetric Link Delays in IEEE 1588 Clock Synchronization Systems]] — IEEE Communications Letters, 2014; network timestamp asymmetry 보정 — 인접
- [[Clustering and Synchronizing Multi-Camera Video via Landmark Cross-Correlation|Clustering and Synchronizing Multi-Camera Video via Landmark Cross-Correlation]] — IEEE ICASSP, 2012; audio landmark로 분산 카메라 영상 묶기와 정렬 — 직접
- [[Multi-Channel Video Capture Based on DirectShow|Multi-Channel Video Capture Based on DirectShow]] — IEEE ICISE, 2010; 두 USB 카메라의 동시 capture와 encoding system — 인접
- [[MVINS - Tightly Coupled Mocap–Visual–Inertial Fusion for Global and Drift-Free Pose Estimation|MVINS: Tightly Coupled Mocap–Visual–Inertial Fusion for Global and Drift-Free Pose Estimation]] — IEEE Internet of Things Journal, 2024; online IMU–mocap spatiotemporal calibration — 인접
- [[The Importance of Data Synchronization in Multiboard Acquisition Systems|The Importance of Data Synchronization in Multiboard Acquisition Systems]] — IEEE MELECON, 2020; distributed acquisition message latency와 sync 성능 — 인접
- [[Point Cloud-Based 3-D Tracking for Asynchronous and Uncalibrated Multicamera Systems|Point Cloud-Based 3-D Tracking for Asynchronous and Uncalibrated Multicamera Systems]] — IEEE Sensors Letters, 2025; asynchronous streams의 motion-signal alignment — 직접
- [[Video Camera Latency Analysis and Measurement|Video Camera Latency Analysis and Measurement]] — IEEE Transactions on Circuits and Systems for Video Technology, 2021; capture-to-output latency 측정과 sub-frame timing — 직접
- [[Targetless Spatiotemporal Calibration for Multiple Heterogeneous Cameras and IMUs Based on Continuous-Time Trajectory Estimation|Targetless Spatiotemporal Calibration for Multiple Heterogeneous Cameras and IMUs Based on Continuous-Time Trajectory Estimation]] — IEEE Transactions on Instrumentation and Measurement, 2023; rolling/global shutter camera와 여러 IMU의 joint calibration — 인접
- [[Precise Synchronization Between LiDAR and Multiple Cameras for Autonomous Driving - An Adaptive Approach|Precise Synchronization Between LiDAR and Multiple Cameras for Autonomous Driving: An Adaptive Approach]] — IEEE Transactions on Intelligent Vehicles, 2025; 다중 카메라와 LiDAR 간 hardware trigger delay 추정 — 인접
- [[Synchronization of Multi-Camera Video Recordings Based on Audio|Synchronization of Multi-Camera Video Recordings Based on Audio]] — IEEE Transactions on Multimedia, 2010; audio-visual event로 여러 영상의 offset 보정 — 직접
- [[Temporal Calibration in Multisensor Tracking Setups|Temporal Calibration in Multisensor Tracking Setups]] — ISMAR, 2009; 서로 다른 tracking sensor 간 temporal offset을 normalized cross-correlation으로 추정한다.
- [[Video Synchronization and Its Application to Object Transfer|Video Synchronization and Its Application to Object Transfer]] — Image and Vision Computing, 2010; 다른 장면의 비디오도 camera motion ratio로 temporal align하는 post-production 비교법.
- [[Camera Network Calibration and Synchronization from Silhouettes in Archived Video|Camera Network Calibration and Synchronization from Silhouettes in Archived Video]] — International Journal of Computer Vision, 2010; archived video의 silhouette motion에서 camera geometry와 synchronization을 함께 복원한다.
- [[Wireless GPS-Based Phase-Locked Synchronization System for Outdoor Environment|Wireless GPS-Based Phase-Locked Synchronization System for Outdoor Environment]] — Journal of Biomechanics, 2012; GPS PPS 기반 무선 카메라 trigger 동기화 — 직접
- [[Practical Aspects of Cross-Vendor TSN Time Synchronization Using IEEE 802.1AS|Practical Aspects of Cross-Vendor TSN Time Synchronization Using IEEE 802.1AS]] — Journal of Sensor and Actuator Networks, 2025; multi-vendor gPTP interoperability와 clock behavior — 인접
- [[Efficient Video Sequences Alignment Using Unbiased Bidirectional Dynamic Time Warping|Efficient Video Sequences Alignment Using Unbiased Bidirectional Dynamic Time Warping]] — Journal of Visual Communication and Image Representation, 2011; 방향 bias 없는 dynamic time warping으로 비디오의 가변 시간 오프셋을 맞춘다.
- [[Construction of Multi-View Synchronized Video Acquisition System Using Android Smartphones and Its Evaluation of Synchronization|Construction of Multi-View Synchronized Video Acquisition System Using Android Smartphones and Its Evaluation of Synchronization]] — Journal of the Institute of Image Electronics Engineers of Japan, 2013; NTP 시계 보정과 스마트폰 trigger delay — 직접
- [[Research on Time Synchronization Between Video Cameras and Between Video Camera and GNSS for Person Measurement|Research on Time Synchronization Between Video Cameras and Between Video Camera and GNSS for Person Measurement]] — Journal of the Japan Society of Photogrammetry and Remote Sensing, 2021; 카메라 간 및 카메라–GNSS의 time synchronization — 직접
- [[Multi-Camera Trajectory Matching Based on Hierarchical Clustering and Constraints|Multi-Camera Trajectory Matching Based on Hierarchical Clustering and Constraints]] — Multimedia Tools and Applications, 2023; frame scale·offset으로 camera trajectory를 정렬 — 인접
- [[Temporal Synchronization of Non-Overlapping Videos Using Known Object Motion|Temporal Synchronization of Non-Overlapping Videos Using Known Object Motion]] — Pattern Recognition Letters, 2010; 시야가 겹치지 않는 고정 camera 간 time relation을 공통 이동 물체 궤적으로 추정한다.
- [[Video Synchronization Based on Events Alignment|Video Synchronization Based on Events Alignment]] — Pattern Recognition Letters, 2012; motion event correspondence와 최적화를 이용해 서로 다른 frame rate에서 subframe align한다.
- [[Testing Accuracy and Repeatability of UAV Blocks Oriented with GNSS-Supported Aerial Triangulation|Testing Accuracy and Repeatability of UAV Blocks Oriented with GNSS-Supported Aerial Triangulation]] — Remote Sensing, 2017; camera–navigation synchronization과 georeferencing calibration — 인접
- [[Protocol for Precise Signal Synchronization of Electrophysiology, Videography, and Audio Recordings Using a Custom-Made Pulse Generator|Protocol for Precise Signal Synchronization of Electrophysiology, Videography, and Audio Recordings Using a Custom-Made Pulse Generator]] — STAR Protocols, 2023; 장시간 camera·audio·biomedical clock drift 보정 — 인접
- [[Frame Synchronization of High-Speed Vision Sensors with Respect to Temporally Encoded Illumination in Highly Dynamic Environments|Frame Synchronization of High-Speed Vision Sensors with Respect to Temporally Encoded Illumination in Highly Dynamic Environments]] — Sensors, 2013; temporally encoded illumination으로 고속 frame timing — 직접
- [[Stroboscope Based Synchronization of Full Frame CCD Sensors|Stroboscope Based Synchronization of Full Frame CCD Sensors]] — Sensors, 2017; strobe smear로 frame phase 정렬 — 직접
- [[Video Synchronization With Bit-Rate Signals and Correntropy Function|Video Synchronization With Bit-Rate Signals and Correntropy Function]] — Sensors, 2017; bit-rate illumination signal로 카메라 동기화 — 직접
- [[Synchronized High-Speed Vision Sensor Network for Expansion of Field of View|Synchronized High-Speed Vision Sensor Network for Expansion of Field of View]] — Sensors, 2018; PTP 네트워크로 고속 카메라 shutter trigger를 맞춤 — 직접
- [[Semantically Synchronizing Multiple-Camera Systems with Human Pose Estimation|Semantically Synchronizing Multiple-Camera Systems with Human Pose Estimation]] — Sensors, 2021; pose·epipolar cost로 multi-camera sub-frame alignment — 직접
- [[Spatio-Temporal Calibration of Multiple Kinect Cameras Using 3D Human Pose|Spatio-Temporal Calibration of Multiple Kinect Cameras Using 3D Human Pose]] — Sensors, 2022; pose 기반으로 camera stream의 time shift와 공간 관계 추정 — 직접
- [[Subframe-Level Synchronization in Multi-Camera System Using Time-Calibrated Video|Subframe-Level Synchronization in Multi-Camera System Using Time-Calibrated Video]] — Sensors, 2024; time-calibrated video를 이용한 subframe multi-camera synchronization.
- [[Temporal Super-Resolution Using a Multi-Channel Illumination Source|Temporal Super-Resolution Using a Multi-Channel Illumination Source]] — Sensors, 2024; 여러 LED 채널의 exposure code로 temporal sampling 확장 — 인접
- [[Wand-Based Calibration of Unsynchronized Multiple Cameras for 3D Localization|Wand-Based Calibration of Unsynchronized Multiple Cameras for 3D Localization]] — Sensors, 2024; wand 관측에서 카메라 시간·공간 정렬 — 직접
- [[A Stereo Synchronization Method for Consumer-Grade Video Cameras to Measure Multi-Target 3D Displacement Using Image Processing in Shake Table Experiments|A Stereo Synchronization Method for Consumer-Grade Video Cameras]] — Sensors, 2025; consumer camera image processing으로 multi-target displacement 시퀀스를 정렬한다.
- [[Reference Platform for ADAS Camera System Evaluation|Reference Platform for ADAS Camera System Evaluation]] — Sensors, 2025; PTP·hardware trigger와 acquired timestamp 기반 camera–LiDAR 평가 — 인접
- [[Targetless Radar–Camera Calibration via Trajectory Alignment|Targetless Radar–Camera Calibration via Trajectory Alignment]] — Sensors, 2025; trajectory alignment로 camera–radar timing mismatch 처리 — 인접
- [[Rolling Shutter Camera Synchronization with Sub-Millisecond Accuracy|Rolling Shutter Camera Synchronization with Sub-Millisecond Accuracy]] — VISAPP, 2017; rolling-shutter row delay와 flash event를 이용해 비중첩 camera도 align한다.

## 읽기 주의

이 주제 노드는 문헌 관계를 탐색하기 위한 분류다. 개별 논문의 전문 검토, 결과 재현, novelty 판단을 대신하지 않는다. 측정·좌표·시간 비교는 각 원문의 frame, unit, time base를 확인한 뒤 진행한다.
## 상위 관계도

- [[Research relationship map|문헌 관계 지도]]
