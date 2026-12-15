---
색상그룹: "시뮬레이션"
theme_id: "SIM-CORR"
type: literature-theme
track: "Simulation"
tags:
  - literature-theme
  - simulation-theme
  - graph-overview
---

# Simulation — Error correction and observation fusion

**범위:** 다중 관측 융합, residual correction, depth/disparity refinement, calibration-time training과 runtime inputs.

## 이 주제가 답하려는 질문

독립 held-out 조건에서 관측 융합과 residual correction이 얼마나 일반화되는가?

## 연결된 SASL 후보

- [[Simulation - Multi-burst stereo]]

## 문헌에서 드러나는 방법 단계

여기서 “fusion”과 “correction”은 같은 동작이 아니다.

- 관측 융합은 여러 시점·센서의 정보를 합쳐 추정을 안정화한다. [[A data-fusion approach to motion-stereo]]는 motion-stereo의 시간·공간 관측 결합을 다룬다.
- matching confidence와 disparity refinement는 triangulation 전의 영상 대응 또는 disparity를 바꾼다. [[LAF-Net - Locally Adaptive Fusion Networks for Stereo Confidence Estimation]]과 [[HITNet - Hierarchical Iterative Tile Refinement Network for Real-time Stereo Matching]]은 이 계열의 비교점이다.
- geometric residual correction은 이미 구성된 stereo geometry 또는 3D 결과에 남은 체계 오차를 모델링한다. [[Volumetric error modelling of a stereo vision system for error correction in photogrammetric three-dimensional coordinate metrology]]와 [[DRVEM-Net - A Deep Residual Volume Error Modeling Network for Stereo Vision System]]이 이 단계에 가깝다.

따라서 성능 숫자를 비교하기 전에 입력, 보정이 적용되는 pipeline 단계, target metric, calibration/test split을 맞춰야 한다. 영상 benchmark의 disparity 점수와 독립 기준에 대한 metric 3D 오차는 서로 대체 지표가 아니다.

## SASL 후보와 필요한 대조

[[Simulation - Multi-burst stereo]]는 7개 burst의 3개 관측을 융합한 뒤 disparity 의존 ray-scale residual을 적용하는 후보로 기록되어 있다. 이는 learned matcher 개선이나 일반적인 volumetric correction과 다른 조합이다. 비교의 핵심은 총 성능 한 숫자가 아니라 fusion 전후, correction 전후의 기여를 분리해 측정하는 것이다.

보정 계수는 calibration 조건에서만 적합하고, 평가 시에는 held-out range·yaw·표적 위치를 사용한다. Runtime 입력과 offline truth를 분리하고, baseline 기하·camera calibration을 고정한 대조군을 둬야 개선이 실제 관측 융합·잔류 보정에서 왔는지 판단할 수 있다. 지금 요약된 문헌만으로 동일 조건의 직접 우열을 주장할 수는 없다.

## 대표 근거 표

| 논문 | 추정 단계와 검증 근거 | 확인 범위와 SASL 관계 |
|---|---|---|
| [[A data-fusion approach to motion-stereo]] | Temporal/spatial stereo observation을 Kalman filter로 결합하고 confidence measure를 비교한다. Synthetic 및 natural image를 썼고, note에는 독립 metrology reference가 확인되지 않았다. | Author/institution PDF에서 전문을 확인했다. Burst fusion과 비교할 선행 방법이며, SASL의 ray-scale residual을 평가한 것은 아니다. |
| [[DRVEM-Net - A Deep Residual Volume Error Modeling Network for Stereo Vision System]] | Geometric calibration 뒤 남은 volumetric stereo error를 calibration-target 자료와 simulation/real data로 모델링하고 laser tracker에 비교한다. | Publisher abstract만 확인했다. SASL 조건으로의 transferability나 전문 세부는 이 요약만으로 확인되지 않는다. |

## 연결 논문 노드

- [[LAF-Net - Locally Adaptive Fusion Networks for Stereo Confidence Estimation|LAF-Net: Locally Adaptive Fusion Networks for Stereo Confidence Estimation]] — CVPR, 2019; disparity confidence prediction — 기준선
- [[HITNet - Hierarchical Iterative Tile Refinement Network for Real-time Stereo Matching|HITNet: Hierarchical Iterative Tile Refinement Network for Real-time Stereo Matching]] — CVPR, 2021; real-time stereo baseline — 기준선
- [[DRVEM-Net - A Deep Residual Volume Error Modeling Network for Stereo Vision System|DRVEM-Net: A Deep Residual Volume Error Modeling Network for Stereo Vision System]] — Measurement, 2026; calibrated stereo의 잔류 volumetric error를 simulated/real data에서 보정하는 최근 비교 방법.
- [[Volumetric error modelling of a stereo vision system for error correction in photogrammetric three-dimensional coordinate metrology|Volumetric error modelling of a stereo vision system for error correction in photogrammetric three-dimensional coordinate metrology]] — Precision Engineering, 2020; 3D 체적 오차 모델과 계측 보정 — 직접
- [[Depth Errors Analysis and Correction for Time-of-Flight (ToF) Cameras|Depth Errors Analysis and Correction for Time-of-Flight (ToF) Cameras]] — Sensors, 2017; stereo와 다른 depth modality에서 error correction 평가 — 인접
- [[Correcting Decalibration of Stereo Cameras in Self-Driving Vehicles|Correcting Decalibration of Stereo Cameras in Self-Driving Vehicles]] — Sensors, 2020; decalibration 뒤 상대 깊이와 거리 scale 복원 — 직접
- [[Sensing Range Extension for Short-Baseline Stereo Camera Using Monocular Depth Estimation|Sensing Range Extension for Short-Baseline Stereo Camera Using Monocular Depth Estimation]] — Sensors, 2022; short-baseline stereo의 range 확장과 depth fusion — 인접
- [[Outdoor Characterization and Geometry-Aware Error Modelling of an RGB-D Stereo Camera for Safety-Related Obstacle Detection|Outdoor Characterization and Geometry-Aware Error Modelling of an RGB-D Stereo Camera for Safety-Related Obstacle Detection]] — Sensors, 2025; 거리·시야각 조건을 포함한 depth error 모델 — 인접
- [[Reducing Depth Measurement Uncertainty in Industrial Robot Stereo Vision Through Error-Aware Disparity Refinement|Reducing Depth Measurement Uncertainty in Industrial Robot Stereo Vision Through Error-Aware Disparity Refinement]] — Sensors, 2026; disparity 후처리와 계측 불확실도 연결 — 직접
- [[A data-fusion approach to motion-stereo|A data-fusion approach to motion-stereo]] — Signal Processing: Image Communication, 2016; 시간·공간 관측을 결합하는 motion-stereo 방법 비교.

## 읽기 주의

이 주제 노드는 문헌 관계를 탐색하기 위한 분류다. 개별 논문의 전문 검토, 결과 재현, novelty 판단을 대신하지 않는다. 측정·좌표·시간 비교는 각 원문의 frame, unit, time base를 확인한 뒤 진행한다.
## 상위 관계도

- [[Research relationship map|문헌 관계 지도]]
