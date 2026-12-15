---
색상그룹: "위성항법기준선비교"
paper_id: "WS-109"
type: literature-paper-node
track: "Workstation"
list_status: "focused-comparator"
review_status: "publisher metadata and abstract checked; full text access restricted"
review_stage: abstract
zotero_match_status: no_match
year: 2025
venue_year: "International Journal of Control, Automation, and Systems, 2025, 23, 3714–3726"
title: "A Two-Stage Scheme for Motion-based Extrinsic Calibration Between Monocular Cameras and GNSS/INS"
author_hint: "Choe & Min"
doi: "10.1007/s12555-025-0540-5"
source_url: "https://link.springer.com/article/10.1007/s12555-025-0540-5"
tags:
  - literature-paper
  - workstation
  - focused-comparator
  - gps-baseline-yaw
  - adjacent
---

# A Two-Stage Scheme for Motion-based Extrinsic Calibration Between Monocular Cameras and GNSS/INS

**저자·출판:** Yeongkwon Choe, Kyoung Won Min. *International Journal of Control, Automation, and Systems*, 23, 3714–3726 (2025). [DOI](https://doi.org/10.1007/s12555-025-0540-5)

## 연구 질문과 저자 주장

Embedded GNSS/INS (EGI)는 ego vehicle의 global motion을 측정하지만, 주변 장면을 직접 관측하지 않는다. 카메라와 EGI 사이 transform을 두-view camera motion만 비교해 보정하면 multi-view constraints를 활용하지 않아 성능이 부족할 수 있다는 문제를 다룬다. 저자들은 coarse motion-based initialization과 multi-view reprojection refinement를 결합한 두 단계 pipeline을 제안한다.

## 초록에서 확인된 방법과 근거

1. **Coarse calibration:** improved motion-based method로 EGI와 monocular camera의 초기 extrinsic을 계산한다.
2. **Fine calibration:** 여러 view의 제약을 활용해 camera motion을 따로 산출하지 않고 reprojection error를 직접 최소화하여 extrinsic parameter를 정제한다.
3. 저자들은 Monte Carlo simulation과 real-vehicle tests를 수행했고, abstract는 제안 pipeline이 conventional motion-based method보다 더 정확한 결과를 냈다고 보고한다.

출처 범위: [출판사 초록](https://link.springer.com/article/10.1007/s12555-025-0540-5)과 서지정보만 확인했다. 이용 가능한 초록에는 차량 센서 사양, excitation trajectory, 검증 기준, 수치 오차, 비교군 설정이 공개되지 않아 여기서는 보충하지 않는다.

## SASL Workstation 방법과의 차이

Choe & Min은 monocular camera와 embedded GNSS/INS 사이의 general extrinsic transform을 vehicle motion과 multi-view reprojection constraints로 추정한다. SASL은 stereo setup에서 P1→P2 GNSS baseline azimuth를 바탕으로 camera-forward yaw 후보 azimuth ±90°를 만들고, P1/P2 Pixhawk yaw로 branch를 선택한다. 이 논문은 motion excitation 기반 extrinsic-calibration comparator이며, dual-GNSS antenna baseline heading, fixed baseline-to-camera perpendicular mounting, 또는 stereo target-position measurement를 다룬다는 근거는 초록에서 확인되지 않는다.

## 적용 범위와 검토 한계

Abstract-level 결과만으로 SASL보다 정확하다고 정량 비교할 수 없다. Motion trajectory, parameterization, test data와 numerical metrics를 확인하려면 full text가 필요하다. 현재 인용할 수 있는 범위는 multi-view reprojection refinement를 사용한 camera–GNSS/INS extrinsic-calibration 방법의 존재와 저자들이 보고한 simulation/vehicle-test 개선 주장으로 한정된다.

## 주제 관계

- [[Workstation - GNSS baseline yaw and camera geometry|Workstation — GNSS baseline yaw and camera geometry]]
