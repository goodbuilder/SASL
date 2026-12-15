---
색상그룹: "위성항법기준선비교"
paper_id: "WS-102"
type: literature-paper-node
track: "Workstation"
list_status: "focused-comparator"
review_status: "publisher metadata, abstract, method, and experiment sections checked"
review_stage: selected_sections
zotero_match_status: no_match
year: 2022
venue_year: "Remote Sensing, 2022, 14(2), 379"
title: "GNSS Aided Long-Range 3D Displacement Sensing for High-Rise Structures with Two Non-Overlapping Cameras"
author_hint: "Zhang et al."
doi: "10.3390/rs14020379"
source_url: "https://www.mdpi.com/2072-4292/14/2/379"
tags:
  - literature-paper
  - workstation
  - focused-comparator
  - gps-baseline-yaw
  - direct
  - reference-backfill
---

# GNSS Aided Long-Range 3D Displacement Sensing for High-Rise Structures with Two Non-Overlapping Cameras

**저자·출판:** Dongsheng Zhang, Zhenyang Yu, Yan Xu, Li Ding, Hu Ding, Qifeng Yu, Zhilong Su. *Remote Sensing*, 14(2), 379 (2022). [DOI](https://doi.org/10.3390/rs14020379)

## 연구 질문과 측정량

건물 외벽의 서로 다른 면을 보는 두 ground camera가 서로 겹치지 않는 시야를 가질 때, camera yaw와 target geometry를 별도로 계측해 고층 구조물의 lateral displacement와 vertical settlement를 복원할 수 있는가? 이 방법은 특정 floor를 대표하는 3D point의 움직임을 다루며, 고층 건물의 전체적인 bending/settlement monitoring을 목표로 한다. 절대 target position을 stereo triangulation으로 구하는 연구는 아니다.

## 방법과 전제

- 두 카메라가 구조물의 서로 다른 면을 관측하고, 각 영상에서 target의 image-plane displacement를 추정한다. 각 camera–target viewing geometry를 GNSS survey coordinates와 dual-axis inclinometer로 구성한다. Camera yaw는 camera/target GNSS coordinates로 이루는 spherical-triangle geometry에서 구하고, off-axis image point에는 image-center 기준 각도 보정을 적용한다.
- Paper의 공통 displacement frame은 E-N-H (East, North, Height) azimuth frame이다. 서로 다른 면에서 얻은 image-plane displacement components를 이 frame에서 결합한다.
- 단순 projective geometry에서는 lateral displacement와 vertical settlement가 결합되어 vertical estimate가 크게 bias될 수 있다. 저자들은 camera viewing direction 사이의 perspective relation을 homography로 변환해 vertical component를 보정한다.
- 모델은 target floor의 intra-floor deformation 및 torsional deformation을 무시하고 대표 point로 단순화한다. 따라서 bending-dominated, 큰 height-to-width 비율의 고층 구조물의 전반적 lateral/vertical motion에 적합하다고 한정한다.

## Simulation과 field experiment

**Simulation (§3.1):** 5120×5120 camera, 3.45 μm pixel, 200 mm lens를 사용했다. 두 카메라의 target까지 수평거리는 292.38 m, camera spacing은 51.76 m, target level과 camera 높이 차는 274.75 m로 설정했다. Lateral/vertical displacements를 −500~500 mm 범위에서 1 mm씩 적용했을 때 lateral error 최대값은 E방향 0.18 mm, N방향 0.46 mm였다. Uncorrected vertical settlement error는 최대 1325.82 mm (적용 변위의 약 265%)까지 커졌고, homography correction 후 최대 약 2.89 mm로 줄었다.

**Controlled rooftop translation-stage test (§3.2):** 건물 옥상 translation stage에 서로 직각인 speckled panels를 놓고 두 카메라가 각각 다른 면을 관측했다. Cameras는 Baumer TX50와 200 mm Nikon lenses; 두 dual-axis inclinometers는 ±90° range/0.01° accuracy였다. Self-developed F9P differential GNSS system의 수평/고도 positioning accuracies는 1/2 cm였고, stage accuracy는 0.01 mm였다. Applied lateral translation 0–63.63 mm 구간에서 최대 absolute error 0.32 mm (해당 최대 변위의 약 0.5%)를 보고했다. Vertical component는 미보정 시 최대 26 mm error였지만 homography correction 후 최대 0.53 mm였다.

**GNSS yaw-error analysis (§4):** GNSS single-point-positioning의 대표적인 ±2.5 m 위치 오차를 가정해 camera yaw error를 분석했다. Field geometry에서 두 camera의 yaw error 예시는 4.79°와 0.21°였고, camera–target horizontal distance가 30 m를 넘으면 lateral displacement 영향이 제한적이라고 보고했다. 이는 카메라와 target positions의 GNSS geometry에 대한 분석이며, dual-antenna baseline yaw 성능 시험은 아니다.

출처 범위: [공식 MDPI 원문](https://www.mdpi.com/2072-4292/14/2/379), §§2.1–2.2, 3.1–3.2, 4–5.

## SASL Workstation 방법과의 차이

이 논문은 ground cameras와 알려진 target displacement를 사용해 고층 건물의 relative movement를 계산한다. GNSS는 각 camera와 target의 위치를 정해 camera-to-target yaw/range geometry를 구성하는 데 쓰인다. SASL은 P1/P2 GNSS antenna positions에서 baseline azimuth를 구하고 camera-forward yaw 후보 ±90°를 만든 뒤, Pixhawk yaw reference로 branch를 선택해 stereo camera pose를 구성한다. Zhang et al.은 antenna baseline 방향, baseline-to-camera 90° 가정, P1/P2 yaw branch selection, stereo triangulation을 사용하지 않는다.

## 적용 범위와 검토 한계

이 연구는 non-overlapping camera geometry와 displacement sensing이라는 응용 맥락에서 비교 가치가 크지만, absolute location accuracy를 목표로 한 SASL과 측정량이 다르다. Camera/target coordinates의 source accuracy와 camera-to-target distances가 결과를 좌우하며, 논문도 GNSS SPP yaw uncertainty가 거리와 geometry에 따라 달라짐을 분석한다. Ground displacement is validated against a translation stage; the reported values should not be interpreted as a general stereo-position accuracy claim.

## 주제 관계

- [[Workstation - GNSS baseline yaw and camera geometry|Workstation — GNSS baseline yaw and camera geometry]]


## Workstation 참고문헌 네트워크

이 기존 논문 노드는 [[Workstation - Wang and Souza reference network]]에서 재사용하며 중복 노트를 만들지 않았다.
