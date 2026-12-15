---
색상그룹: "시뮬레이션"
theme_id: "SIM-MATCH"
type: literature-theme
track: "Simulation"
tags:
  - literature-theme
  - simulation-theme
  - graph-overview
---

# Simulation — Matching and disparity uncertainty

**범위:** rectification, correspondence, disparity estimation, confidence, learned stereo baselines and benchmarks.

## 이 주제가 답하려는 질문

matching error와 불확실도를 어떤 데이터·지표·domain split으로 비교할 것인가?

## 연결된 SASL 후보

- [[Simulation - Multi-burst stereo]]

## 문헌에서 드러나는 평가 층위

이 묶음은 matching 정확도, confidence/uncertainty 추정, 최종 3D 계측의 세 층위를 포함한다. [[A Taxonomy and Evaluation of Dense Two-Frame Stereo Correspondence Algorithms]]와 학습형 matcher 논문들은 영상 쌍에서 disparity를 찾는 방법과 benchmark 조건을 비교한다. [[LAF-Net - Locally Adaptive Fusion Networks for Stereo Confidence Estimation]]과 [[Learning the Distribution of Errors in Stereo Matching for Joint Disparity and Uncertainty Estimation]]은 해당 disparity가 틀릴 가능성이나 오차 분포를 추정하려 한다.

Confidence가 높다는 출력이 자동으로 정확한 meter-scale uncertainty를 뜻하지 않는다. Confidence가 잘 보정됐는지, 어려운 texture·occlusion·거리에서 coverage가 유지되는지, uncertainty를 stereo triangulation과 최종 거리 판단에 어떻게 전달했는지 따로 확인해야 한다. KITTI·Middlebury 등의 disparity metric을 그대로 Workstation/Simulation 위치 정확도로 읽을 수도 없다.

## SASL 후보와 필요한 대조

거리가 커질수록 z=fB/d의 민감도가 커지므로 동일한 disparity 오차 분포라도 range별 3D 영향이 다르다. 후보가 disparity confidence를 이용한다면 여러 burst를 가중하거나 거부하는 시점과 이후 ray-scale correction을 분리해 ablation해야 한다. 후보가 confidence를 runtime에서 쓰지 않는다면 관련 연구는 uncertainty 결과의 배경이지 직접적인 알고리즘 비교 대상이 아니다.

검증은 disparity error, confidence calibration/coverage, 최종 RDF position error를 모두 연결하고 held-out range와 표면 조건을 포함해야 한다. Pixel matching의 개선만 제시해 3D 측정 정확도가 개선됐다고 결론내리지 않는다.

## 대표 근거 표

| 논문 | 추정·평가 대상과 확인된 증거 | 확인 범위와 SASL 관계 |
|---|---|---|
| [[Learning the Distribution of Errors in Stereo Matching for Joint Disparity and Uncertainty Estimation]] | SEDNet이 disparity와 uncertainty를 함께 예측하고 KL distribution alignment 및 differentiable soft histogram을 사용한다. 여러 stereo dataset의 개선이 요약됐지만 dataset별 지표는 note에 없다. | Official CVF metadata, abstract, method summary, conclusion을 확인했다. Probabilistic disparity uncertainty는 SASL의 disparity-conditioned geometric correction과 다른 출력이다. |
| [[LAF-Net - Locally Adaptive Fusion Networks for Stereo Confidence Estimation]] | Matching cost·disparity·color를 locally adaptive attention/scale과 recursive refinement로 결합해 confidence를 추정한다. 여러 benchmark 비교는 abstract에 있으나 상세 dataset/metric은 note에 없다. | Publisher abstract only. SASL에서 confidence를 runtime에 쓰는 경우에 직접 비교하고, 그렇지 않으면 방법 배경으로만 둔다. |

## 연결 논문 노드

- [[SGNet - Semantics Guided Deep Stereo Matching|SGNet: Semantics Guided Deep Stereo Matching]] — ACCV, 2020; semantic constraints와 confidence map — 기준선
- [[Semi-Synthesis - A Fast Way To Produce Effective Datasets for Stereo Matching|Semi-Synthesis: A Fast Way To Produce Effective Datasets for Stereo Matching]] — CVPR Workshops, 2021; semi-synthetic stereo training/evaluation data — 기준선
- [[Semi-Stereo - A Universal Stereo Matching Framework for Imperfect Data via Semi-Supervised Learning|Semi-Stereo: A Universal Stereo Matching Framework for Imperfect Data via Semi-Supervised Learning]] — CVPR Workshops, 2024; imperfect labels와 real-domain adaptation — 기준선
- [[Improving Optical Flow and Stereo Depth Estimation by Leveraging Uncertainty-Based Learning Difficulties|Improving Optical Flow and Stereo Depth Estimation by Leveraging Uncertainty-Based Learning Difficulties]] — CVPR Workshops, 2025; uncertainty-aware stereo loss와 depth metrics — 기준선
- [[Stereo Matching in the Presence of Sub-Pixel Calibration Errors|Stereo Matching in the Presence of Sub-Pixel Calibration Errors]] — CVPR, 2009; 0.25-pixel급 calibration 오차가 구조에 따라 disparity 오류를 키울 수 있음을 평가한다.
- [[A Multi-View Stereo Benchmark With High-Resolution Images and Multi-Camera Videos|A Multi-View Stereo Benchmark With High-Resolution Images and Multi-Camera Videos]] — CVPR, 2017; 고해상도 MVS 데이터와 평가 설계 — 인접
- [[Deep Material-Aware Cross-Spectral Stereo Matching|Deep Material-Aware Cross-Spectral Stereo Matching]] — CVPR, 2018; cross-spectral matching과 어려운 재질의 오차 — 기준선
- [[Pyramid Stereo Matching Network|Pyramid Stereo Matching Network]] — CVPR, 2018; learned stereo matching의 주요 baseline — 기준선
- [[GA-Net - Guided Aggregation Net for End-To-End Stereo Matching|GA-Net: Guided Aggregation Net for End-To-End Stereo Matching]] — CVPR, 2019; guided cost aggregation baseline — 기준선
- [[Group-Wise Correlation Stereo Network|Group-Wise Correlation Stereo Network]] — CVPR, 2019; feature correlation과 matching cost baseline — 기준선
- [[Guided Stereo Matching|Guided Stereo Matching]] — CVPR, 2019; sparse external depth cues와 domain shift — 기준선
- [[Hierarchical Discrete Distribution Decomposition for Match Density Estimation|Hierarchical Discrete Distribution Decomposition for Match Density Estimation]] — CVPR, 2019; probabilistic correspondence와 uncertainty — 기준선
- [[LAF-Net - Locally Adaptive Fusion Networks for Stereo Confidence Estimation|LAF-Net: Locally Adaptive Fusion Networks for Stereo Confidence Estimation]] — CVPR, 2019; disparity confidence prediction — 기준선
- [[AANet - Adaptive Aggregation Network for Efficient Stereo Matching|AANet: Adaptive Aggregation Network for Efficient Stereo Matching]] — CVPR, 2020; 효율적 disparity aggregation baseline — 기준선
- [[Flow2Stereo - Effective Self-Supervised Learning of Optical Flow and Stereo Matching|Flow2Stereo: Effective Self-Supervised Learning of Optical Flow and Stereo Matching]] — CVPR, 2020; self-supervised stereo matching baseline — 기준선
- [[WaveletStereo - Learning Wavelet Coefficients of Disparity Map in Stereo Matching|WaveletStereo: Learning Wavelet Coefficients of Disparity Map in Stereo Matching]] — CVPR, 2020; multi-scale disparity representation — 기준선
- [[CFNet - Cascade and Fused Cost Volume for Robust Stereo Matching|CFNet: Cascade and Fused Cost Volume for Robust Stereo Matching]] — CVPR, 2021; uncertainty 기반 adaptive disparity range — 기준선
- [[HITNet - Hierarchical Iterative Tile Refinement Network for Real-time Stereo Matching|HITNet: Hierarchical Iterative Tile Refinement Network for Real-time Stereo Matching]] — CVPR, 2021; real-time stereo baseline — 기준선
- [[Attention Concatenation Volume for Accurate and Efficient Stereo Matching|Attention Concatenation Volume for Accurate and Efficient Stereo Matching]] — CVPR, 2022; attention cost-volume construction — 기준선
- [[Open Challenges in Deep Stereo - The Booster Dataset|Open Challenges in Deep Stereo: The Booster Dataset]] — CVPR, 2022; 어려운 재질·고해상도 disparity benchmark — 기준선
- [[Practical Stereo Matching via Cascaded Recurrent Network With Adaptive Correlation|Practical Stereo Matching via Cascaded Recurrent Network With Adaptive Correlation]] — CVPR, 2022; non-ideal rectification과 practical stereo — 기준선
- [[Revisiting Domain Generalized Stereo Matching Networks From a Feature Consistency Perspective|Revisiting Domain Generalized Stereo Matching Networks From a Feature Consistency Perspective]] — CVPR, 2022; cross-domain stereo generalization — 기준선
- [[Learning the Distribution of Errors in Stereo Matching for Joint Disparity and Uncertainty Estimation|Learning the Distribution of Errors in Stereo Matching for Joint Disparity and Uncertainty Estimation]] — CVPR, 2023; disparity 예측과 오차 분포를 함께 추정하는 최근 learned baseline.
- [[Neural Markov Random Field for Stereo Matching|Neural Markov Random Field for Stereo Matching]] — CVPR, 2024; stereo disparity regularization baseline — 기준선
- [[Robust Synthetic-to-Real Transfer for Stereo Matching|Robust Synthetic-to-Real Transfer for Stereo Matching]] — CVPR, 2024; synthetic-to-real transfer와 domain generalization — 기준선
- [[Triangulation|Triangulation]] — Computer Vision and Image Understanding, 1997; 대응점 오차가 있을 때 두-view 3D 교차점을 구하는 triangulation 기준.
- [[High-Resolution Stereo Datasets with Subpixel-Accurate Ground Truth|High-Resolution Stereo Datasets with Subpixel-Accurate Ground Truth]] — GCPR, 2014; subpixel ground-truth disparity와 rectification accuracy를 평가하는 데이터셋 방법.
- [[UASNet - Uncertainty Adaptive Sampling Network for Deep Stereo Matching|UASNet: Uncertainty Adaptive Sampling Network for Deep Stereo Matching]] — ICCV, 2021; disparity search와 uncertainty 추정 — 기준선
- [[Uncertainty Guided Adaptive Warping for Robust and Efficient Stereo Matching|Uncertainty Guided Adaptive Warping for Robust and Efficient Stereo Matching]] — ICCV, 2023; 불확실도 기반 dynamic correlation — 기준선
- [[RobuSTereo - Robust Zero-Shot Stereo Matching under Adverse Weather|RobuSTereo: Robust Zero-Shot Stereo Matching under Adverse Weather]] — ICCV, 2025; 악천후 domain shift에서의 stereo robustness — 기준선
- [[Stereo Processing by Semiglobal Matching and Mutual Information|Stereo Processing by Semiglobal Matching and Mutual Information]] — IEEE TPAMI, 2008; SGM, mutual-information matching cost, subpixel refinement의 고전 비교점.
- [[A Taxonomy and Evaluation of Dense Two-Frame Stereo Correspondence Algorithms|A Taxonomy and Evaluation of Dense Two-Frame Stereo Correspondence Algorithms]] — International Journal of Computer Vision, 2002; dense stereo 방법과 데이터셋을 비교하는 benchmark 설계 참고.
- [[A Compact Algorithm for Rectification of Stereo Pairs|A Compact Algorithm for Rectification of Stereo Pairs]] — Machine Vision and Applications, 2000; 임의 stereo rig의 rectification과 rectified image 기반 reconstruction 비교.
- [[Error analysis of a stereo-vision-based tube measurement system|Error analysis of a stereo-vision-based tube measurement system]] — Measurement, 2020; calibration·matching·reconstruction 오차 전파 모델 — 직접
- [[The Impact of the Calibration Method on the Accuracy of Point Clouds Derived Using Unmanned Aerial Vehicle Multi-View Stereopsis|The Impact of the Calibration Method on the Accuracy of Point Clouds Derived Using Unmanned Aerial Vehicle Multi-View Stereopsis]] — Remote Sensing, 2015; UAV-MVS calibration strategy와 point-cloud accuracy — 인접
- [[Influence of Pitch Angle Errors in 3D Scene Reconstruction Based on U-V Disparity - A Sensitivity Study|Influence of Pitch Angle Errors in 3D Scene Reconstruction Based on U-V Disparity: A Sensitivity Study]] — Sensors, 2022; 자세 오차 민감도와 disparity 기반 재구성 — 직접
- [[FaSS-MVS - Fast Multi-View Stereo with Surface-Aware Semi-Global Matching from UAV-Borne Monocular Imagery|FaSS-MVS: Fast Multi-View Stereo with Surface-Aware Semi-Global Matching from UAV-Borne Monocular Imagery]] — Sensors, 2024; UAV imagery의 다중시점 matching과 3D reconstruction — 인접
- [[Reducing Depth Measurement Uncertainty in Industrial Robot Stereo Vision Through Error-Aware Disparity Refinement|Reducing Depth Measurement Uncertainty in Industrial Robot Stereo Vision Through Error-Aware Disparity Refinement]] — Sensors, 2026; disparity 후처리와 계측 불확실도 연결 — 직접

## 읽기 주의

이 주제 노드는 문헌 관계를 탐색하기 위한 분류다. 개별 논문의 전문 검토, 결과 재현, novelty 판단을 대신하지 않는다. 측정·좌표·시간 비교는 각 원문의 frame, unit, time base를 확인한 뒤 진행한다.
## 상위 관계도

- [[Research relationship map|문헌 관계 지도]]
