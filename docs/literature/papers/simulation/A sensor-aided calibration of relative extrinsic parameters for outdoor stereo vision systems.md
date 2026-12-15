---
색상그룹: "교차트랙"
paper_id: "SIM-055"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher metadata, abstract, method, simulation, and outdoor-experiment excerpts checked for focused comparison; full paper not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2023
venue_year: "Remote Sensing, 2023"
title: "A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems"
doi: "10.3390/rs15051300"
source_url: "https://doi.org/10.3390/rs15051300"
related_tracks:
  - Workstation
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - gps-baseline-yaw
  - workstation
  - cross-track
  - direct
---

# A sensor-aided calibration of relative extrinsic parameters for outdoor stereo vision systems

**출판처·연도:** Remote Sensing, 2023
**공식 출처:** [https://doi.org/10.3390/rs15051300](https://doi.org/10.3390/rs15051300)

## 연구 질문과 추정 대상

넓은 field of view의 outdoor stereo rig에서 calibration target 설치가 어렵거나 불편할 때, 각 camera의 inclinometer와 GNSS 또는 range measurements로 relative rotation·translation을 얼마나 안정적으로 보정할 수 있는가? 이 논문은 미리 보정한 intrinsics를 입력으로 받아 두 camera 사이의 relative extrinsic parameters를 추정한다. SASL의 P1/P2 antenna baseline으로 camera-yaw branch를 선택하는 연구와 질문은 다르지만, GNSS가 camera geometry 계산을 돕는다는 점에서 관련된다.

## 방법과 전제

- 각 camera의 dual-axis inclinometer로 pitch/roll을 측정한다. Horizontal plane을 기준으로 출력된 pitch 성분은 roll 영향을 고려해 보정한 뒤 두 camera의 Euler angles에서 relative rotation matrix를 구성한다. 저자들이 기술한 inclinometer accuracy는 약 0.01°다.
- GNSS 모드에서는 두 camera stations와 target의 surveyed positions로 camera–target horizontal triangle을 만들고 relative viewing angle을 산출한다. Rangefinder 모드에서는 해당 camera–target distances와 station baseline으로 geometry를 구한다. 저자들은 GNSS 위치가 centimeter 수준, rangefinder 길이 측정이 decimeter 수준이라고 설명해 relative-angle 계산에는 GNSS를 권장한다. 이 GNSS geometry는 camera stations/target 사이 위치 관계와 metric scale을 주며 dual-antenna vehicle-heading baseline을 뜻하지 않는다.
- Rotation matrix가 정해지면 matched image features의 epipolar constraints를 사용해 relative translation vector를 추정한다. Feature points가 부족한 조건에는 inverse-depth parameterization의 nonlinear optimization을 사용한다.
- Simulation은 stereo intrinsics를 이미 알고 있다고 가정한다. 따라서 본 방법은 현장 relative extrinsic calibration이지, intrinsic/extrinsic parameters를 모두 처음부터 동시에 복원하는 방법이 아니다.

## Simulation과 outdoor experiment

**Simulation (§3.1):** 5000×5000 pixels, 16 mm focal length, 1.85 μm pixel, 600×600 mm field of view, 약 1.03 m camera baseline, 40.349 mm virtual ruler를 설정했다. Inclinometer readout errors는 0.05–1°, relative attitude-angle errors는 0.025–0.5° 범위에서 각각 20단계로 바꿔 조건마다 1,000회 반복했다. Readout error가 1° 이내일 때 simulated length error는 낮았지만, relative attitude-angle error가 커지면 길이 오차가 증가했다. Feature point 수가 40을 넘으면 개선은 plateau에 가까워졌고, image area의 40% 이상을 feature가 덮을 때 calibration이 안정되는 경향을 보고했다.

**Outdoor blade experiment (§3.3):** 2.15 m 길이의 wind-turbine blades 세 개를 7.5 rpm으로 회전시켰다. 70 mm lens와 5120×5120 cameras로 약 5×5 m field of view를 촬영했다. RTK-GNSS baseline은 4.21 m였고 turbine center까지 horizontal distance는 좌/우 camera에서 15.21/15.46 m였다. 20 fps로 약 1분 수집해 282,539 matched feature pairs를 얻었다. 제안 방법은 약 100개 feature를 선택해 inverse-depth bundle adjustment를 했고, conventional method는 모든 matched pairs에서 epipolar/SVD 방식을 사용했다. Reprojection error는 proposed 0.32 px, conventional 0.35 px였다. Chessboard 157개 grid의 평균 측정 길이는 40±0.092 mm였다. Blade의 3D motion도 시연했지만, 이것은 독립적인 absolute target-position 검증은 아니다.

출처 범위: [공식 MDPI 원문](https://www.mdpi.com/2072-4292/15/5/1300), §§2.1–2.3, 3.1, 3.3 및 결론의 접근 가능한 발췌. 전문 전체를 체계적으로 검토하지 않았다.

## SASL Workstation 방법과의 차이

공통점은 GNSS와 camera geometry를 함께 사용한다는 점이다. Wang et al.은 GNSS-surveyed camera/target positions로 camera-to-target horizontal viewing geometry와 metric scale을 정하고, inclinometers와 image features로 camera-to-camera rotation·translation을 calibration한다. 이 GNSS geometry는 차량의 dual-antenna heading baseline이 아니다. SASL은 P1→P2 antenna baseline azimuth와 camera-forward 수직 장착 가정에서 yaw 후보 azimuth ±90°를 만들고, P1/P2 Pixhawk yaw reference로 branch를 고른다. 따라서 이 논문은 stereo rig extrinsic calibration 비교이지, dual-GNSS baseline yaw branch selection의 검증이 아니다.

이 논문의 blade experiment는 calibration 뒤 stereo imagery로 회전 blade의 3D motion을 계산한다. 이는 ground stereo measurement application 면에서는 관련되지만, SASL의 one-frame target position estimate와 같은 output은 아니다. 논문이 제시한 length/reprojection checks를 SASL의 absolute target-position accuracy로 일반화하지 않는다.

## 적용 범위와 한계

Intrinsics는 사전 보정되어야 하고, relative-angle estimate는 GNSS/range geometry와 inclinometer readings에 의존한다. Simulation은 sensor errors와 feature distribution을 통제했고, outdoor experiment는 rotating blade와 chessboard length check를 사용했다. 이 결과는 outdoor stereo extrinsic calibration 및 dynamic blade measurement에 대한 근거이며, SASL의 RTK baseline-to-camera mounting error, Pixhawk branch-selection error, 또는 per-attempt baseline-center target position error를 검증하지 않는다.

## 관련 문헌 목록

- [[Simulation - discovery 70|문헌 목록]]

## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]


## Workstation 참고문헌 네트워크

이 기존 논문 노드는 [[Workstation - Wang and Souza reference network]]에서 재사용하며 중복 노트를 만들지 않았다.
