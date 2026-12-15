---
색상그룹: "시뮬레이션"
paper_id: "SIM-101"
type: literature-paper-node
track: "Simulation"
list_status: "focused-comparator"
review_status: "publisher metadata, abstract, algorithm, observability, and experiment sections checked; full paper not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2008
venue_year: "IEEE Transactions on Robotics, 24(5), 1143–1156, 2008"
title: "A Kalman Filter-Based Algorithm for IMU-Camera Calibration: Observability Analysis and Performance Evaluation"
author_hint: "Mirzaei and Roumeliotis"
doi: "10.1109/TRO.2008.2004486"
source_url: "https://doi.org/10.1109/TRO.2008.2004486"
summary_access_level: "publisher metadata and author-hosted paper PDF, selected sections"
summary_source_url: "https://www-users.cse.umn.edu/~stergios/papers/TRO_08-IMU-Camera-calibration.pdf"
summary_source_locator: "Abstract; Fig. 1 frame definition; Sections III–V (algorithm, observability, simulation and experiments); Section VI"
summary_coordinate_frames: "Global {G}, IMU {I}, camera {C}; estimates camera position/orientation in the IMU frame as (^{I}p_C, ^{I}q_C); image observations use pixel [u,v]. Native sensor x/y/z axes and quaternion convention are not mapped to SASL NED, body FRD, optical RDF, or baseline_center_frd."
tags:
  - literature-paper
  - simulation
  - focused-comparator
---
# A Kalman Filter-Based Algorithm for IMU-Camera Calibration: Observability Analysis and Performance Evaluation

**출판처·연도:** IEEE Transactions on Robotics, 24(5), 1143–1156, 2008  
**저자:** Faraz M. Mirzaei, Stergios I. Roumeliotis  
**DOI:** [10.1109/TRO.2008.2004486](https://doi.org/10.1109/TRO.2008.2004486)

## 논문 내용 요약

**연구 질문:** 카메라와 IMU 사이의 6-DoF 변환을 두 센서의 관측으로 추정하면서, 그 변환이 주어진 움직임에서 관측 가능한지 확인할 수 있는가?

**방법:** calibration target으로 카메라 pose를 초기화한 뒤, IMU 측정의 시간 상관을 포함하는 augmented-state EKF로 두 센서의 이동·자세와 카메라-IMU 변환을 함께 추정한다. 저자는 Lie derivative를 이용해 관측성을 분석한다.

**확인한 근거:** 저자는 시뮬레이션과 실험 결과로 방법과 추정 불확실도를 평가한다. 논문이 정의한 조건에서는 카메라를 제자리에서 회전시키는 동작만으로도 파라미터가 관측 가능하다고 보고한다.

**SASL과의 관계:** 카메라-IMU extrinsic 추정의 고전적인 관측성 비교 자료다. 단일 카메라와 calibration target에 기반한 V-INS 방법이므로, stereo triangulation 거리 정확도나 GPS/RTK baseline yaw 선택을 검증하지 않는다.

## 좌표·측정 계약

원문은 global `{G}`, IMU `{I}`, camera `{C}` 프레임을 사용한다. 추정 변환은 카메라 원점의 IMU-frame 위치 `^{I}p_C`와 camera orientation `^{I}q_C`로 표현한다. 영상 점은 픽셀 `[u,v]`, 알려진 표적점은 `{G}`로 표기된다. 이 기호와 축 순서는 논문 고유 계약이며 SASL의 `NED [North, East, Down]`, PX4/body `FRD [Forward, Right, Down]`, camera optical `RDF [Right, Down, Forward]`, 또는 `baseline_center_frd`에 대입하지 않는다. SASL 기준은 [StereoWIRIS 좌표 계약](../../../../apps/StereoWIRIS/docs/COORDINATE_CONTRACT.md)에 따른다.

## 검토 범위와 한계

저자 공개 논문의 초록, 알고리즘, 관측성, 실험 절을 확인했다. 전문 전체를 체계적으로 검토한 것은 아니다. 결과는 논문에 정의된 V-INS/calibration-target 조건에 한정되며, SASL의 별도 좌표·센서 구성에 대한 실험 증거가 아니다.

## 연결

- [[Simulation - Calibration observability]]
- [[Simulation - Calibration and geometry]]
- [[Simulation - 30 papers|기본 30편 core 목록에는 미포함; focused comparator]]
