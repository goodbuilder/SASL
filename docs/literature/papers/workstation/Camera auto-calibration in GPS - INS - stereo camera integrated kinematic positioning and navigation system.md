---
색상그룹: "위성항법기준선비교"
paper_id: "WS-104"
type: literature-paper-node
track: "Workstation"
list_status: "focused-comparator"
review_status: "publisher metadata, abstract, method, simulation, and road-test results sections checked"
review_stage: selected_sections
zotero_match_status: no_match
year: 2016
venue_year: "Journal of Global Positioning Systems, 2016, 14, Article 3"
title: "Camera auto-calibration in GPS/INS/stereo camera integrated kinematic positioning and navigation system"
author_hint: "Gopaul, Wang & Hu"
doi: "10.1186/s41445-016-0003-7"
source_url: "https://link.springer.com/article/10.1186/s41445-016-0003-7"
tags:
  - literature-paper
  - workstation
  - focused-comparator
  - gps-baseline-yaw
  - direct
---

# Camera auto-calibration in GPS/INS/stereo camera integrated kinematic positioning and navigation system

**저자·출판:** Nilesh S. Gopaul, Jianguo Wang, Baoxin Hu. *Journal of Global Positioning Systems*, 14, Article 3 (2016). [DOI](https://doi.org/10.1186/s41445-016-0003-7)

## 연구 질문과 출력

GPS/INS와 stereo camera를 함께 쓰는 이동 측량 시스템에서, landmark의 3D 위치를 매개변수로 풀지 않고 카메라 내부·상대 외부 파라미터를 구한 뒤 GPS/INS로 metric scale과 camera-to-IMU 관계를 복원할 수 있는가? 출력은 렌즈 왜곡·내부 파라미터, stereo baseline 및 camera 간 상대 방향, absolute scale, camera lever arm, IMU boresight다.

## 방법과 전제

1. **Stereo auto-calibration:** 연속 시점의 두 stereo pair에서 얻은 네 view의 matched features에 두 개의 three-view scale-restraint equation (SRE)을 적용한다. 공통 광선의 scale을 연속 stereo pair 사이에서 맞춰 free-network relative calibration을 수행한다. 이 단계는 이미지 관측만으로 distortion, up-to-scale baseline과 카메라 간 relative orientation을 추정하며, 개별 landmark 3D 좌표를 추정 변수로 두지 않는다.
2. **GPS/INS system calibration:** auto-calibration 결과와 GPS-aided INS의 위치·자세를 결합해 절대 scale, lever arm과 boresight를 복원한다. 저자들은 scene의 stationary points, sensor time synchronization, 처리된 GPS/INS 해, 그리고 GPS/INS 위치가 IMU reference point 기준이라는 조건을 명시한다.
3. SRE는 전통적인 collinearity equations (COL)와 비교된다. Landmark 변수를 제거해 메모리·연산량을 줄이지만 SRE가 비선형이어서 초기값이 나쁘면 least-squares가 발산할 수 있고, 같은 scene의 loop closure로 정확도를 높일 수 없다는 한계가 있다.

## 실험과 주요 결과

**Simulation (§3):** 92 epochs, 640×480 camera, 50° FOV, 0.65 m baseline, 0.5 px Gaussian image noise를 사용했다. COL과 SRE1은 17,074 stereo points, SRE2는 4.5배 더 많은 측정치를 사용했다. SRE2는 COL보다 focal-length와 relative-orientation 추정이 같거나 더 정확하면서 연산량은 약 1,000분의 1이었다. SRE1은 동일 측정 수 조건에서 COL보다 정확도가 떨어졌다.

**Road test (§3):** Ontario Vaughan의 518 s 주행 자료는 NovAtel GPS 2대, RTK base station, Crossbow IMU440CA, PointGrey Flea3 stereo cameras로 수집했다. GPS/IMU/camera rates는 각각 1/100/7.5 Hz, lever arms는 사전 측정 정확도 0.5 cm였다. 100개 image를 사용해 camera calibration을 시험했다. SRE2는 COL보다 5.1배 많은 feature measurements와 평균 73% overlap을 사용했지만, relative orientation과 lever arms가 comparable하거나 더 좋았고 COL 대비 flops는 3,162배 적었다. Estimated lever arms는 tape-measure reference와 2 standard deviations 이내(95%)였다. 수직 lever-arm uncertainty는 vehicle pitch excitation이 작고 GPS vertical accuracy가 낮아 수평 성분보다 약 3배 컸다.

출처 범위: [공식 원문](https://link.springer.com/article/10.1186/s41445-016-0003-7), §§2.2–2.4, 3.1–3.3, 5; simulation 및 road-test 결과까지 확인했다.

## SASL Workstation 방법과의 차이

이 연구는 stereo camera와 navigation solution의 결합으로 전체 camera calibration과 metric system transform을 추정한다. SASL은 dual-GNSS P1→P2 baseline azimuth와 ±90° mounting assumption에서 camera-yaw 후보를 만들고, P1/P2 Pixhawk yaw로 branch를 정해 stereo 측정 pose에 제공한다. 이 paper의 GPS/INS solution은 absolute scale·lever-arm·boresight를 추정하는 외부 기준이고, SASL branch selector와 같은 계산은 아니다. 또한 본 논문은 moving vehicle의 stereo calibration/navigation이지 지상 카메라의 외부 target 위치 실험이 아니다.

## 적용 범위와 한계

정적 feature point와 동기화된 GPS/INS/camera data가 필요하고, road-test 성능은 선택된 trajectory·feature-rich segment에 기반한다. SRE2의 높은 정확도는 더 많은 image measurements를 사용한 결과와 함께 해석해야 한다. 비선형 scale-restraint의 초기화 민감성과 loop-closure 부재도 저자들이 명시한 한계다. 따라서 SRE 방식의 연산 효율을 참고할 수 있지만, SASL의 baseline-to-camera 90° 가정이나 branch decision의 오차를 검증하지 않는다.

## 주제 관계

- [[Workstation - GNSS baseline yaw and camera geometry|Workstation — GNSS baseline yaw and camera geometry]]
