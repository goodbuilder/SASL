---
색상그룹: "교차트랙"
theme_id: "CROSS-ERROR-PATHS"
type: literature-theme
track: "Cross-track"
tags:
  - literature-theme
  - cross-track-theme
  - graph-overview
---

# Cross-track — Error pathways to compare (unranked)

**범위:** 가능한 stereo measurement error pathways—geometry/calibration, correspondence/disparity, platform/target motion, exposure timing, reference/coordinate uncertainty—를 순위 없이 연결한다.

## 이 주제가 답하려는 질문

Controlled dynamic stereo trials에서 timing mismatch의 기여도는 geometry/calibration, disparity/matching, motion/blur, reference uncertainty와 비교해 어느 정도인가?

## 문헌에서 드러나는 오차 경로의 관계

이 항목들은 서로 대체 가능한 설명이 아니라 서로 다른 단계에 작용한다. Intrinsic/extrinsic 오차는 광선의 방향과 교차 기하를 바꾸고, disparity 오차는 각 광선의 대응점을 움직인다. 시간 불일치는 움직이는 표적 또는 카메라에서 두 영상이 서로 다른 상태를 관측하게 한다. 기준 좌표·시간 오차는 실제 오차와 측정된 오차를 함께 흔든다. 한 조건에서 관측된 큰 오차만으로 원인을 특정할 수 없다.

문헌의 검증 방법도 단계별로 다르다. [[VDI - VDE 2634-1 Performance Evaluation Tests and Systematic Errors in Passive Stereo Vision Systems]]는 parameter perturbation과 길이 측정으로 geometry의 systematic effect를 분석하고, [[Learning the Distribution of Errors in Stereo Matching for Joint Disparity and Uncertainty Estimation]]은 disparity 오차 분포를 다룬다. [[Technical Note - Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference]]와 [[Sub-frame timestamping of a camera network using a coded light signal]]은 영상 장치의 실제 시간 특성을 측정한다. 한 종류의 지표를 다른 종류의 오차 경로 검증으로 대신할 수 없다.

## SASL에서 이 비교가 의미하는 것

현재 자료는 후보 오차 경로의 상대 크기를 아직 식별하지 못한다. Workstation 결과는 stream-clock rate와 timestamp 관계를 측정했지만, 카메라 exposure skew나 그로 인한 stereo 3D 오차를 직접 측정하지 않았다. Simulation의 기존 stress 조건도 timing perturbation 효과를 분리하지 않았다. 그러므로 timing이 가장 큰 원인이라는 순위도, 작다는 결론도 이 노트에서 내릴 수 없다.

순위를 매기려면 같은 장면·기준 좌표에서 baseline, range, target/platform motion, exposure skew, disparity/calibration 조건을 통제하고 한 요인씩 바꾸거나 factorial design으로 상호작용을 추정해야 한다. 각 run에서 입력 조건, 3D position error, repeatability, 독립 기준의 불확실도를 함께 남겨야 원인 분리가 가능하다.

## 대표 근거 표

| 논문 | 측정·검증 근거와 원문 확인 범위 | SASL에서의 쓰임과 한계 |
|---|---|---|
| [[VDI - VDE 2634-1 Performance Evaluation Tests and Systematic Errors in Passive Stereo Vision Systems]] | 26개 camera-model parameter를 perturb하고 simulation 길이 오차를 분석한 뒤 Cartesian CMM grid로 확인한다. 이 note에는 전문 검토 범위가 명시되지 않았다. | geometry 오차를 timing/disparity와 분리하는 검사 설계의 예다. 노트는 원문과 NIST record를 연결한다. |
| [[A Stereo Synchronization Method for Consumer-Grade Video Cameras to Measure Multi-Target 3D Displacement Using Image Processing in Shake Table Experiments]] | Reprojection error로 lag를 찾고 polynomial interpolation으로 subframe offset을 정제한다. Motion-capture 기준과 실험실·구조 shake-table 실험이 확인됐고, synchronization/results 절까지 검토됐다. Table/discussion의 78.97%와 abstract의 78.79%가 달라 수치 재인용 전 원문 대조가 필요하다. | timing correction을 stereo displacement 결과와 연결하는 예다. 대상 변위 실험의 결과를 SASL 절대 표적 위치 정확도로 일반화하지 않는다. |

## 비교할 오차 경로 (우선순위 없음)

- Geometry/calibration: intrinsic·extrinsic·baseline·rig alignment error — [[Simulation - Calibration and geometry]]
- Correspondence/disparity: feature localization·matching confidence·subpixel error — [[Simulation - Matching and disparity uncertainty]]
- Motion and image formation: platform/target motion, blur, rolling-shutter timing — [[Simulation - Long-range and UAV stereo]]
- Exposure timing: camera frame/exposure mismatch during motion — [[Workstation - Exposure and frame timestamps]]
- Reference and validation: ground-truth quality, calibration artifact, coordinate/time conversion — [[Simulation - Measurement uncertainty and validation]]

Rolling-shutter row timing is a within-frame, row-dependent exposure effect. Inter-camera global exposure/frame skew is a between-camera time difference. They can interact, but should be measured and reported separately.

현재 결과로는 이 경로들의 상대 크기를 비교할 수 없다. Workstation의 stream-clock 관측은 exposure skew를 직접 재지 않았고, Simulation의 현재 stress set에는 timing perturbation이 포함되어 있지 않다. Timing은 분석 후보 중 하나다.

## 연결된 SASL 후보

- [[Simulation - Multi-burst stereo]]
- [[Workstation - Camera clock drift]]
- [[Workstation - Integrated field reliability]]

## 연결 논문 노드

- [[Learning the Distribution of Errors in Stereo Matching for Joint Disparity and Uncertainty Estimation|Learning the Distribution of Errors in Stereo Matching for Joint Disparity and Uncertainty Estimation]] — CVPR, 2023; disparity 예측과 오차 분포를 함께 추정하는 최근 learned baseline.
- [[Triangulation|Triangulation]] — Computer Vision and Image Understanding, 1997; 대응점 오차가 있을 때 두-view 3D 교차점을 구하는 triangulation 기준.
- [[Stereoscopic PIV Measurements Using Low-Cost Action Cameras|Stereoscopic PIV Measurements Using Low-Cost Action Cameras]] — Experiments in Fluids, 2020; pulsed illumination·rolling shutter로 stereo 영상 정렬 — 직접
- [[Technical Note - Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference|Technical Note: Calibration of Frame Intervals of Video Recorders Using GPS Signal as Time Reference]] — Forensic Science International: Reports, 2021; frame interval·frame skipping·rolling shutter 측정 — 직접
- [[Camera - IMU Calibration Revisited|Camera/IMU Calibration Revisited]] — IEEE Sensors Journal, 2017; motion blur로 camera exposure time과 IMU offset 추정 — 직접
- [[Video Camera Latency Analysis and Measurement|Video Camera Latency Analysis and Measurement]] — IEEE Transactions on Circuits and Systems for Video Technology, 2021; capture-to-output latency 측정과 sub-frame timing — 직접
- [[GNSS-based Time synchronisation of Stereo Images|GNSS-based Time Synchronisation of Stereo Images]] — ISPRS Archives, 2025; GNSS time reference를 이용한 stereo image time alignment.
- [[Estimation of measurement uncertainty in stereo vision system|Estimation of Measurement Uncertainty in Stereo Vision System]] — Image and Vision Computing, 2017; checkerboard 측정으로 XYZ 불확실도와 recalibration 필요성을 점검하는 절차.
- [[Wireless GPS-Based Phase-Locked Synchronization System for Outdoor Environment|Wireless GPS-Based Phase-Locked Synchronization System for Outdoor Environment]] — Journal of Biomechanics, 2012; GPS PPS 기반 무선 카메라 trigger 동기화 — 직접
- [[Cameras as Clocks|Cameras as Clocks]] — Journal of Glaciology, 2013; consumer camera의 clock drift, timestamp resolution/precision과 UTC calibration을 다룬다.
- [[Camera Calibration for Long-Distance Photogrammetry Using Unmanned Aerial Vehicles|Camera Calibration for Long-Distance Photogrammetry Using Unmanned Aerial Vehicles]] — Journal of Sensors, 2022; 500–1000 m 관측거리의 camera calibration과 RTK 비교 — 직접
- [[Research on Time Synchronization Between Video Cameras and Between Video Camera and GNSS for Person Measurement|Research on Time Synchronization Between Video Cameras and Between Video Camera and GNSS for Person Measurement]] — Journal of the Japan Society of Photogrammetry and Remote Sensing, 2021; 카메라 간 및 카메라–GNSS의 time synchronization — 직접
- [[Sub-frame timestamping of a camera network using a coded light signal|Sub-Frame Timestamping of a Camera Network Using a Coded Light Signal]] — Measurement, 2024; coded LED 패턴에서 frame timestamp를 사후 복원하고 outdoor 오차를 평가한다.
- [[Syntalos - A Software for Precise Synchronization of Simultaneous Multi-Modal Data Acquisition|Syntalos: A Software for Precise Synchronization of Simultaneous Multi-Modal Data Acquisition]] — Nature Communications, 2025; CLOCK_MONOTONIC master clock에 장치 clock을 정렬하고 24시간 이상 동기를 평가한 acquisition software.
- [[VDI - VDE 2634-1 Performance Evaluation Tests and Systematic Errors in Passive Stereo Vision Systems|VDI/VDE 2634-1 Performance Evaluation Tests and Systematic Errors in Passive Stereo Vision Systems]] — Precision Engineering, 2023; 26개 camera parameter systematic error가 length test에 미치는 영향을 시뮬레이션과 CMM 조건에서 분석한다.
- [[New Strategies for Time Delay Estimation during System Calibration for UAV-Based GNSS - INS-Assisted Imaging Systems|New Strategies for Time Delay Estimation during System Calibration for UAV-Based GNSS/INS-Assisted Imaging Systems]] — Remote Sensing, 2019; GNSS/INS event marker와 image mid-exposure delay 추정 — 직접
- [[Stroboscope Based Synchronization of Full Frame CCD Sensors|Stroboscope Based Synchronization of Full Frame CCD Sensors]] — Sensors, 2017; strobe smear로 frame phase 정렬 — 직접
- [[Sub-Frame Evaluation of Frame Synchronization for Camera Network Using Linearly Oscillating Light Spot|Sub-Frame Evaluation of Frame Synchronization for Camera Network Using Linearly Oscillating Light Spot]] — Sensors, 2021; 촬영된 oscillating light spot으로 frame synchronization을 sub-millisecond 수준 평가한다.
- [[Subframe-Level Synchronization in Multi-Camera System Using Time-Calibrated Video|Subframe-Level Synchronization in Multi-Camera System Using Time-Calibrated Video]] — Sensors, 2024; time-calibrated video를 이용한 subframe multi-camera synchronization.
- [[A Stereo Synchronization Method for Consumer-Grade Video Cameras to Measure Multi-Target 3D Displacement Using Image Processing in Shake Table Experiments|A Stereo Synchronization Method for Consumer-Grade Video Cameras]] — Sensors, 2025; consumer camera image processing으로 multi-target displacement 시퀀스를 정렬한다.
- [[Revisiting Stereo Triangulation in UAV Distance Estimation|Revisiting Stereo Triangulation in UAV Distance Estimation]] — Sensors, 2026; UAV/UWB 거리자료에서 triangulation 전 image-center offset 보정(PCM)과 Causal Feature Selection을 평가한 가장 가까운 range-estimation 비교 후보.
- [[RocSync - Millisecond-Accurate Temporal Synchronization for Heterogeneous Camera Systems|RocSync: Millisecond-Accurate Temporal Synchronization for Heterogeneous Camera Systems]] — Sensors, 2026; LED Clock의 exposure window와 local clock의 offset/drift를 비교한다.
- [[Long-range stereo visual odometry for extended altitude flight of unmanned aerial vehicles|Long-range stereo visual odometry for extended altitude flight of unmanned aerial vehicles]] — The International Journal of Robotics Research, 2016; 30–120 m 고도에서 triangulation bias와 baseline observability — 직접

## 읽기 주의

이 주제 노드는 문헌 관계를 탐색하기 위한 분류다. 개별 논문의 전문 검토, 결과 재현, novelty 판단을 대신하지 않는다. 측정·좌표·시간 비교는 각 원문의 frame, unit, time base를 확인한 뒤 진행한다.
## 상위 관계도

- [[Research relationship map|문헌 관계 지도]]
