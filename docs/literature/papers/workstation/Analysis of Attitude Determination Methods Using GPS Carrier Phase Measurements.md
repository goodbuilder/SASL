---
색상그룹: "위성항법기준선비교"
paper_id: "WS-108"
type: literature-paper-node
track: "Workstation"
list_status: "focused-comparator"
review_status: "publisher metadata, antenna layout, ambiguity methods, and result sections checked"
review_stage: selected_sections
zotero_match_status: no_match
year: 2012
venue_year: "Mathematical Problems in Engineering, 2012, Article 596396"
title: "Analysis of Attitude Determination Methods Using GPS Carrier Phase Measurements"
author_hint: "Baroni & Kuga"
doi: "10.1155/2012/596396"
source_url: "https://onlinelibrary.wiley.com/doi/10.1155/2012/596396"
tags:
  - literature-paper
  - workstation
  - focused-comparator
  - gps-baseline-yaw
  - adjacent
---

# Analysis of Attitude Determination Methods Using GPS Carrier Phase Measurements

**저자·출판:** Leandro Baroni, Hélio Koiti Kuga. *Mathematical Problems in Engineering*, 2012, Article 596396. [DOI](https://doi.org/10.1155/2012/596396)

## 연구 질문과 방법

Baroni와 Kuga는 GPS carrier-phase attitude에서 integer ambiguity resolution 알고리즘 LAMBDA와 LSAST의 계산 속도와 orientation 성능을 비교한다. 핵심 입력은 세 개의 GPS antenna가 만드는 두 baseline의 double-differenced carrier-phase observations다. 알려진 frame geometry는 각 baseline 길이 1 m, 두 baseline 사이 각 90°이며, attitude는 baseline frame에서 quaternions로 계산한 뒤 Euler angles로 표현한다 (§2–3).

두 알고리즘 모두 float ambiguity를 Kalman filter에서 얻고 매 epoch 정수 ambiguity를 푼다. LAMBDA는 decorrelation 후 integer search를 하고, LSAST는 primary ambiguity subset을 제한 탐색해 나머지 ambiguity를 연속적으로 계산한다. 즉 비교의 중심은 antenna layout을 통해 플랫폼 자세를 정하는 것 자체뿐 아니라 integer ambiguity search strategy다.

## 실험과 주요 결과

시험은 INPE에서 수집한 실제 GPS data, 세 receiver/antenna, 1 Hz sample rate, L1 carrier frequency를 사용했다. 세 baseline geometry를 사전에 알고 있는 rigid frame에서 ambiguity resolution과 ENU reference에 대한 attitude를 비교한다 (§4). Data Set 1의 같은 8개 위성 조건에서 LAMBDA는 correct ambiguity를 107 epochs 뒤, LSAST는 157 epochs 뒤 찾았다. 논문 초록은 correct fix 이후의 decoupled baseline orientation accuracy를 두 방법 모두 약 0.1°–0.2°로 요약한다. Table 1의 roll/pitch component 통계는 별도로 보아야 하며, 이 accuracy 문구를 모든 Euler component에 일괄 적용하지 않는다. 해당 데이터에서는 LSAST가 ambiguity 수렴에 더 오래 걸렸다. LSAST의 ambiguity processing은 7개 ambiguity에서 평균 140±32 ms, LAMBDA는 성공 후 11±1 ms였다고 보고한다 (§4, Table 1, Fig. 5).

이 수치는 이 paper의 세 안테나 L1 setup과 test dataset에 한정된 알고리즘 비교다. Baseline vector를 정확히 구하기 위한 ambiguity resolution 성능이지 카메라 yaw나 stereo position error의 정확도는 아니다.

## SASL 방법과의 직접 비교

두 연구 모두 90°라는 기하 관계를 활용하지만 **물리적 각도의 정의가 다르다**. 여기서는 두 GPS antenna baseline 사이의 알려진 90°가 ambiguity search 공간을 제한하는 prior다. SASL에서는 P1→P2 하나의 GNSS baseline과 camera-forward heading 사이의 직각 장착 관계가 yaw 후보 ±90°를 만든다. SASL은 LAMBDA/LSAST carrier-phase ambiguity를 풀지 않고, Pixhawk yaw와 후보 간 angular error로 branch를 결정한다.

그러므로 Baroni & Kuga는 baseline geometry와 attitude ambiguity가 연결되는 방법 배경으로 인용할 수 있다. 동일한 90° 조건 또는 ambiguity-resolution 결과가 SASL의 camera mount calibration을 입증한다고 쓰면 안 된다.

## 주제 관계

- [[Workstation - GNSS baseline yaw and camera geometry|Workstation — GNSS baseline yaw and camera geometry]]
