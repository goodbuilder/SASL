---
색상그룹: "연구후보"
type: research-candidate
track: "Simulation"
candidate_role: alternative
tags:
  - paper-candidate
  - simulation
  - graph-overview
---

# Simulation 대안 — 카메라 자세 관측 가능성과 보정 경로

## 제안 질문

Stereo image, camera IMU prior, drone RTK 제약과 trajectory excitation을 바꾸면 camera attitude calibration의 conditioning과 held-out position error가 어떻게 달라지는가? 특히 drone RTK가 없는 stereo-only model은 어떤 조건에서 불안정해지는가?

## 현재 저장소 근거

- Analysis summary: [`analysis_summary.json`](../../apps/Simulation/recordings/stereo_v1_1/paper1_v1_2_001/analysis_versions/analysis_9cfd7c6cd10b/analysis_summary.json); methodology: [`analysis_methodology.md`](../../apps/Simulation/recordings/stereo_v1_1/paper1_v1_2_001/analysis_versions/analysis_9cfd7c6cd10b/analysis_methodology.md).
- 39 archived source runs (31 calibration, 8 evaluation), 100 deterministic Monte Carlo trials, 50,000 sensitivity cases. Freeze 기록은 V0 position error를 열기 전에 path P2를 covariance로 고르고 `v0_position_error_read_before_freeze=false`로 남긴다.
- RTK independent/joint 모델의 position RMSE는 약 1.18 m로 비슷하다. Drone RTK 없는 C 모델은 평균 error가 크게 커져 observability/failure-boundary 설명에 더 강한 결과다.
- Path P2와 P0의 predicted mean sigma 차이는 약 0.06%뿐이다. 큰 accuracy gain 주장은 맞지 않는다.

## 좌표와 해석

World reference는 ENU `[east,north,up]` metres, camera optical ray는 RDF `[right,down,forward]`, PX4 local state는 NED `[north,east,down]`이다. Method input/output axes를 서로 alias하지 않고, truth는 explicit source-to-camera transform으로 변환해야 한다.

이 분석은 저장된 39-run archive를 재사용한 synthetic sensor-model analysis다. v1.2 instruction은 아직 `SPECIFICATION_NOT_EXECUTED` 상태이며, 이 분석을 새로 수행한 39-flight v1.2 result라고 부르지 않는다. MC trials는 독립 physical flights가 아니다. Accuracy threshold도 정의되어 있지 않다.

## 문헌 검토 — camera–IMU 관측성과 퇴화 운동

이번 focused search에서 서로 다른 범위를 다루는 peer-reviewed paper 3편을 추가했다. 세 편은 camera–IMU 변환 추정과 움직임 관측성을 다루지만 SASL의 stereo/RTK pose-calibration 모델을 직접 검증하지 않는다.

| 논문 | 확인한 근거 | 이 후보와의 관계 및 한계 |
|---|---|---|
| [[A Kalman Filter-Based Algorithm for IMU-Camera Calibration - Observability Analysis and Performance Evaluation]] | 단일 camera–IMU 6-DoF 변환을 EKF로 추정하고, IMU 측정 시간 상관과 Lie-derivative 관측성 분석을 포함한다. 논문은 simulation과 experiment를 보고하며 제자리 camera 회전 조건을 제시한다. Abstract·algorithm·observability·experiment 절을 확인했다. | 기초 extrinsic-estimation 비교다. 단일 camera, calibration target, IMU 기반 V-INS이며 stereo triangulation이나 GPS/RTK constraint 검증은 아니다. |
| [[Degenerate Motion Analysis for Aided INS With Online Spatial and Temporal Sensor Calibration]] | 출판사 초록은 global/local sensing이 있는 aided INS에서 공간·시간 calibration과 네 가지 퇴화 움직임을 분석하고, global-pose measurements가 있어도 퇴화가 남을 수 있다고 보고한다. Monte Carlo와 실제 실험을 했다는 저자 요약을 확인했다. | RTK/global aiding이 motion degeneracy를 자동으로 제거하지 않는다는 비교 후보다. 이번 검토는 abstract 수준이며 final article의 세부 프레임·축·실험 조건은 아직 대조하지 않았다. Workstation의 time-offset 문헌과도 연결된다. |
| [[Online Self-Calibration for Visual-Inertial Navigation - Models, Analysis, and Degeneracy]] | full-calibration VINS의 관측성, IMU/camera intrinsic과 spatial-temporal extrinsic, rolling-shutter readout을 분석한다. fully excited motion과 one-axis rotation, constant local acceleration, planar motion의 simulation·real-world evaluation 일부를 확인했다. | motion excitation과 calibration-state conditioning을 비교하는 가장 직접적인 종합 근거다. 저자의 VINS state/measurement model은 SASL stereo/RTK pose-calibration과 다르며, SASL의 distance accuracy 결과를 뒷받침하지 않는다. |

이 문헌 묶음은 현재 gap을 좁혔지만 닫지는 않았다. 다음 검토는 **stereo camera geometry와 GNSS/RTK pose constraint를 함께 쓰는 calibration/observability 연구**를 찾아 위 VINS 기준 모델과 구별하는 것이다. 신규 논문은 publisher/official proceedings metadata, methods, evaluation, source frames를 확인한 뒤 이 focused set에 추가한다.

## Novelty 가설 — 아직 판단하지 않음

가능한 기여는 V0 결과를 열기 전에 covariance 기준으로 경로를 선택하고, RTK가 없는 stereo-only 조건의 conditioning/failure boundary를 같은 Monte Carlo framework에서 분석한 점이다. 경로 P2와 P0의 예측 불확실도 차이는 약 0.06%이고 RTK가 있는 A/B의 위치 RMSE도 비슷해, accuracy improvement 주장은 근거가 약하다.

세 편의 focused source를 추가했지만, 이 후보의 novelty는 아직 판단하지 않는다. 현재 상태는 **후보 가설, stereo/RTK와 camera–IMU observability를 연결하는 근접 선행 연구 추가 확인 필요**다. 핵심 검증은 calibration model/trajectory별 observability 지표와 held-out flight 결과를 동일 조건에서 비교하는 것이다.

## 근거 파일

- [`analysis_freeze.json`](../../apps/Simulation/recordings/stereo_v1_1/paper1_v1_2_001/analysis_versions/analysis_9cfd7c6cd10b/analysis_freeze.json)
- [`campaign verification`](../../apps/Simulation/campaigns/stereo_v1_1/verification.md)
- [[Existing Zotero stereo references]]
- [[Simulation - Calibration and geometry]]

