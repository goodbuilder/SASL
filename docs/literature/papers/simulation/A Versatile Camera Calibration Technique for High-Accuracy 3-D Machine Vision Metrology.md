---
색상그룹: "교차트랙"
paper_id: "SIM-016"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: "QSWGDLNA"
year: 1987
venue_year: "IEEE Journal of Robotics and Automation, 1987"
title: "A Versatile Camera Calibration Technique for High-Accuracy 3D Machine Vision Metrology Using Off-the-Shelf TV Cameras and Lenses"
aliases:
  - "A Versatile Camera Calibration Technique for High-Accuracy 3-D Machine Vision Metrology"
author_hint: "Tsai"
doi: "10.1109/jra.1987.1087109"
source_url: "https://doi.org/10.1109/JRA.1987.1087109"
related_tracks:
  - Workstation
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1109/JRA.1987.1087109"
summary_source_locator: "IBM Research, Abstract (lines 6–11): https://research.ibm.com/publications/a-versatile-camera-calibration-technique-for-high-accuracy-3d-machine-vision-metrology-using-off-the-shelf-tv-cameras-and-lenses"
summary_coordinate_frames: "object reference coordinate system 기준 camera external position/orientation 명시; 축 순서·부호 convention not checked."
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
  - workstation
  - cross-track
  - reference-backfill
---
# A Versatile Camera Calibration Technique for High-Accuracy 3-D Machine Vision Metrology

**Zotero:** [Zotero에서 열기](zotero://select/library/items/QSWGDLNA)

**출판처·연도:** IEEE Journal of Robotics and Automation, 1987
**목록의 저자 표기:** Tsai
**공식 출처:** [https://doi.org/10.1109/JRA.1987.1087109](https://doi.org/10.1109/JRA.1987.1087109)

## 논문 내용 요약

**연구 질문:** off-the-shelf TV camera와 lens를 사용하는 machine-vision metrology에서 외부 자세와 내부 파라미터를 효율적으로 보정할 수 있는가?

**방법과 평가:** 두 단계 calibration으로 object reference coordinate system 기준 camera 외부 위치·자세, effective focal length, radial distortion, image scanning parameters를 계산한다. 저자는 real-data test를 이론 예측과 비교하고 accuracy와 speed를 평가했다고 설명한다.

**확인된 결과:** 초록은 기존 방법보다 accuracy, speed, versatility 측면의 장점을 보고하고 real-data 결과를 이론과 비교했다고 밝힌다; 정량값은 abstract에 없다.

**SASL과의 관계:** 카메라 보정 주제의 간접 서지 단서뿐; 적용성 판정 근거 부족.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1109/JRA.1987.1087109) — IBM Research, Abstract (lines 6–11): https://research.ibm.com/publications/a-versatile-camera-calibration-technique-for-high-accuracy-3d-machine-vision-metrology-using-off-the-shelf-tv-cameras-and-lenses

## 탐색 연결

off-the-shelf camera의 intrinsic/extrinsic을 두 단계로 계산한 고전 metrology 방법.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]


## Workstation 참고문헌 네트워크

이 기존 논문 노드는 [[Workstation - Wang and Souza reference network]]에서 재사용하며 중복 노트를 만들지 않았다.
