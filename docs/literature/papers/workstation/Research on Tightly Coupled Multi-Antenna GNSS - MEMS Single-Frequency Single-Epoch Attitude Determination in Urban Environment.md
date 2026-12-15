---
색상그룹: "위성항법기준선비교"
paper_id: "WS-106"
type: literature-paper-node
track: "Workstation"
list_status: "focused-comparator"
review_status: "publisher metadata, abstract, antenna layout, and attitude-result sections checked"
review_stage: selected_sections
zotero_match_status: no_match
year: 2021
venue_year: "Remote Sensing, 2021, 13(14), 2710"
title: "Research on Tightly Coupled Multi-Antenna GNSS/MEMS Single-Frequency Single-Epoch Attitude Determination in Urban Environment"
author_hint: "Gao et al."
doi: "10.3390/rs13142710"
source_url: "https://www.mdpi.com/2072-4292/13/14/2710"
tags:
  - literature-paper
  - workstation
  - focused-comparator
  - gps-baseline-yaw
  - direct
---

# Research on Tightly Coupled Multi-Antenna GNSS/MEMS Single-Frequency Single-Epoch Attitude Determination in Urban Environment

**저자·출판:** Ming Gao, Genyou Liu, Shengliang Wang, Gongwei Xiao, Wenhao Zhao, Dong Lv. *Remote Sensing*, 13(14), 2710 (2021). [DOI](https://doi.org/10.3390/rs13142710)

## 연구 질문과 방법

Gao et al.은 도심의 가림·multipath 조건에서 single-frequency, single-epoch GNSS carrier-phase attitude를 안정화할 수 있는지 다룬다. 차량 지붕에 세 안테나를 설치해 전진 방향 1.12 m baseline과 이에 직각인 횡방향 0.99 m baseline을 만든다. GNSS의 여러 baseline carrier-phase 관측과 low-cost MEMS gyro를 하나의 tightly coupled filter에 넣어 attitude drift, gyro bias, integer ambiguity를 공동 추정한다.

추가로 MEMS-Attitude-aided Quality-Control (MAQC)을 제안해 carrier-phase observation의 multipath error와 half-cycle slip을 검출·제거한다. 실험은 1 Hz multi-antenna GNSS, ADIS-16460 MEMS 및 고급 SPAN FSAS reference를 이용한 suburban/open과 urban-canyon 차량 시험이다. 독립 attitude reference는 post-processed GNSS/INS 결과다 (§4.1, §4.2).

## 실험과 주요 결과

Open-sky 시험에서 TC-QC의 ambiguity resolution success rate는 100%였고, attitude accuracy는 yaw 0.12°, pitch 0.21°, roll 0.17°로 보고됐다. Urban-canyon 시험에서는 GNSS-only ambiguity success가 약 67%인 조건에서 tight coupling 후 90% 초과, MAQC 적용 후 약 98%까지 올라갔다고 저자들이 보고한다. 이는 single-frequency single-epoch ambiguity와 urban observation quality에 대한 결과다. 이 수치는 receiver, antenna layout, filter, reference에 종속된다.

## SASL 방법과의 직접 비교

이 논문의 90°는 **서로 다른 두 GNSS baseline 벡터 사이**에 고정된 각도다. 두 baseline과 carrier-phase ambiguity를 이용해 vehicle platform의 3D attitude를 푼다. SASL의 90°는 **단일 P1→P2 GNSS baseline의 수평 방향과 카메라 전방 사이**의 장착 가정이며, Pixhawk yaw로 ±90° camera-forward branch를 고른다. SASL의 이 stage는 raw carrier phase, integer ambiguity resolution, gyro tight coupling 또는 MAQC를 사용하지 않는다.

따라서 Gao et al.은 “직각 geometry가 들어가는 GNSS attitude 문제”의 방법 비교이지, SASL baseline-to-camera 직각 장착오차나 표적 stereo 측정을 검증하는 선행 실험은 아니다. 특히 기준 프레임과 antenna baseline ordering을 맞추지 않은 채 두 논문의 90° 수치를 직접 비교하지 않는다.

## 주제 관계

- [[Workstation - GNSS baseline yaw and camera geometry|Workstation — GNSS baseline yaw and camera geometry]]
