---
색상그룹: "문헌지도"
tags:
  - literature-map
  - sasl
  - graph-overview
---

# Research relationship map

이 지도는 논문 노드 303개를 13개의 주제 축으로 묶는다. 기본 track-list는 200행, 199개 고유 논문이며 UAV photogrammetry 논문 한 편은 두 track에서 공유한다. GNSS baseline yaw focused set은 12편으로 SIM-055를 재사용하고 새 논문 노드 11개를 보탠다. Wang·Souza 직접 참고문헌 네트워크는 95편을 연결하며 새 Workstation 노드 90개를 보탠다. Camera–IMU observability focused set은 Simulation 노트 SIM-101–SIM-103 세 편을 더하며 기본 30편 core 수에는 포함하지 않는다. 각 축 노트에서 연결된 논문 목록을 펼쳐 보고, 개별 논문 노트에서 공식 출처와 1차 탐색 관계를 확인한다.

문헌 시작점은 [[Literature vault|index]]이고, 고정 배치 개요는 [[Literature relationship board.canvas|Canvas]]다. 전체 Graph는 `graph-overview` 표식이 있는 개요 노드만 보여 준다. 한 주제의 세부 논문은 해당 theme note에서 Local Graph를 연다.

주제 소속은 **중복 가능**하다. Mermaid의 실선은 주제·방법상 질적 연결이나 비교 경로이며, 측정된 효과 크기·인과 증명·읽기 순위를 뜻하지 않는다. 점선은 별도 검증이 필요한 가설이나 증거 경계를 표시한다.

```mermaid
flowchart LR
  subgraph SIM[Simulation]
    SCAL[Calibration & geometry] --> SRANGE[Long-range & UAV stereo]
    SMATCH[Stereo matching & disparity uncertainty] --> SRANGE
    SRANGE --> SMET[Measurement uncertainty & validation]
    SCORR[Error correction & observation fusion] --> SRANGE
    SCORR --> SMET
    SIMA[Calibration observability candidate] --> SCAL
    SIMB[Multi-burst correction candidate] --> SCORR
    SIMB --> SMATCH
  end
  subgraph WS[Workstation]
    WNET[Network clocks & acquisition] --> WCLOCK[Camera clock & stream timing]
    WVIDEO[Content-based video sync] --> WFRAME[Exposure & frame timestamps]
    WCLOCK --> WFRAME
    WSENSOR[Spatiotemporal sensor calibration] --> WFRAME
    WFIELD[Field timing validation] --> WSENSOR
    WFIELD --> WNET
    WBASE[GNSS baseline yaw & camera geometry] --> WSENSOR
    WBASE --> WFIELD
    WGPSCAL[GNSS-target stereo calibration] --> WBASE
    WDIRECT[IMU-laser extrinsic calibration] --> WSENSOR
    WDIRECT --> WBASE
    WSCLOCK[Camera clock drift candidate] --> WCLOCK
    WSFIELD[Integrated field reliability candidate] --> WFIELD
  end
  subgraph ERRORS[Candidate stereo error paths — not ranked]
    CALERR[Calibration / geometry] --> OUT[3D stereo measurement]
    DISPERR[Correspondence / disparity] --> OUT
    MOTERR[Motion / blur / rolling shutter] --> OUT
    TIMEERR[Exposure-time mismatch] --> OUT
    REFERR[Reference / coordinate / validation] --> OUT
  end
  STREAM[Observed stream-clock drift] -. does not measure .-> TIMEERR
  CROSS[Timing-impact hypothesis — one candidate path] -. needs independent exposure-time evidence .-> TIMEERR
  CROSS --> OUT
```

## Simulation 주제 노드

- [[docs/literature/themes/Simulation - Calibration and geometry|Simulation — Calibration and geometry] — 카메라 model, intrinsic/extrinsic calibration, systematic parameter error, camera motion, trajectory observability.
- [[docs/literature/themes/Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo] — 낮은 disparity·짧은 baseline·원거리 target·UAV photogrammetry와 range estimation.
- [[docs/literature/themes/Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation] — error propagation, measurement uncertainty, traceability, reference instruments, stereo-DIC and independent validation.
- [[docs/literature/themes/Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty] — rectification, correspondence, disparity estimation, confidence, learned stereo baselines and benchmarks.
- [[docs/literature/themes/Simulation - Error correction and observation fusion|Simulation — Error correction and observation fusion] — 다중 관측 융합, residual correction, depth/disparity refinement, calibration-time training과 runtime inputs.

## Workstation 주제 노드

- [[docs/literature/themes/Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing] — camera-local clocks, rate drift, RTCP/NTP, RTP media clocks, host monotonic receipt time.
- [[docs/literature/themes/Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps] — sensor exposure window, frame timestamp reconstruction, rolling shutter, coded light, trigger latency.
- [[docs/literature/themes/Workstation - Content-based video synchronization|Workstation — Content-based video synchronization] — audio/visual events, feature trajectories, human pose, unsynchronized and non-overlapping camera views.
- [[docs/literature/themes/Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition] — NTP/PTP/gPTP, Ethernet/Wi-Fi delay, hardware trigger, distributed acquisition and receiver latency.
- [[docs/literature/themes/Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration] — camera–IMU/GNSS/LiDAR/radar time offsets, exposure delays, trajectory alignment and joint calibration.
- [[Workstation - GNSS baseline yaw and camera geometry|Workstation — GNSS baseline yaw and camera geometry]] — GNSS baseline azimuth, ±90° camera-forward branches, Pixhawk yaw branch evidence and GNSS/INS-to-camera calibration comparisons.
- [[Workstation - Wang and Souza reference network]] — Wang·Souza 직접 인용 논문 95편의 출처 번호와 Workstation 노드 관계.
- [[docs/literature/themes/Workstation - Field timing validation|Workstation — Field timing validation] — field acquisition systems, UAV image timing, heterogeneous sensor recording, repeatability and independent validation.

## 오차 경로 비교 — 우선순위 미정

- [[Cross-track - Candidate error pathways]] — calibration·geometry, disparity/matching, motion·blur, exposure timing, reference·coordinate uncertainty를 나란히 놓고 비교한다. Timing은 여러 경로 중 하나이며 아직 상대적 중요도가 검증되지 않았다.

## 외부 파라미터 집중 비교 추가

[[UAV-Based 3D-Calibration of Thermal Cameras for Bat Flight Monitoring in Large Outdoor Environments|WS-200 Happ 2024]]는 GNSS 표적 기반 보정·삼각측량, [[Rapid 3D Camera Calibration for Large-Scale Structural Monitoring|WS-201 Bottalico 2025]]는 IMU·레이저 기반 외부 파라미터 구성에 연결한다. 두 편은 [[Workstation - GPS baseline yaw 90 comparison|12편 집중 비교군]]에 포함하며 기본 core 30편 목록 수는 바꾸지 않는다.
