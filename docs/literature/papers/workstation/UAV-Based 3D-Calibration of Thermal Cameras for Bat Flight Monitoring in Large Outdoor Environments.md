---
색상그룹: "위성항법기준선비교"
paper_id: "WS-200"
type: literature-paper-node
track: "Workstation"
list_status: "focused-comparator"
review_stage: selected_sections
review_status: "publisher metadata and selected method, experiment, and limitation sections checked; not a comprehensive full-text review"
zotero_match_status: not_checked
year: 2024
venue_year: "Remote Sensing, 2024, 16(24), 4682"
title: "UAV-Based 3D-Calibration of Thermal Cameras for Bat Flight Monitoring in Large Outdoor Environments"
doi: "10.3390/rs16244682"
source_url: "https://www.mdpi.com/2072-4292/16/24/4682"
checked: 2026-10-29
tags:
  - literature-paper
  - workstation
  - focused-comparator
  - gps-baseline-yaw
---

# UAV-Based 3D-Calibration of Thermal Cameras for Bat Flight Monitoring in Large Outdoor Environments

**저자·출판:** Christof Happ, Alexander Sutor, Klaus Hochradel. *Remote Sensing*, 16(24), 4682 (2024). [DOI](https://doi.org/10.3390/rs16244682)

**확인 근거:** [출판사 원문](https://www.mdpi.com/2072-4292/16/24/4682), §§3.2–3.4, 4–6. 서지정보와 해당 절의 공개 본문을 확인했으며 전문 정독·재현 완료를 뜻하지 않는다. Zotero 대조는 이번 작업에서 수행하지 않았다.

## 질문과 방법

대형 야외 공간에서 UAV GPS 궤적과 양쪽 열화상 영상의 2D–3D 대응점으로 각 카메라의 외부 파라미터를 구한다. §3.2는 SQPnP로 각 카메라의 R,t를 추정하고 투영행렬 K[R|t]로 DLT 삼각측량을 수행한다. §3.4는 영상과 GPS 시계 사이 offset을 탐색한다. 카메라는 보정·측정 동안 고정하며, 표적은 공간에 분포한 여러 위치를 지난다.

## 근거와 한계

§4는 두 풍력단지의 19회 비행을 평가한다. 640×480 열화상 카메라와 15 m 간격을 사용하고, 약 30–260 m 관측 범위에서 비행별 3D 오차 중앙값 0.92–3.78 m를 보고한다. 한 비행으로 보정하고 다른 비행의 GPS와 재구성 위치를 비교한다. §6은 소비자 UAV GPS 정확도와 영상 해상도를 한계로 명시한다. 별도 비행은 보정 자료와 분리되지만 동일 GPS 계열의 오차까지 제거한 독립 측량 정답은 아니다.

## SASL Workstation과의 관계

GNSS 표적으로 카메라 자세를 구성한 뒤 삼각측량한다는 목적이 가깝다. SASL yaw90는 같은 Drone GNSS 장치를 두 위치로 옮겨 ∠Dr–P1–P2=90°에서 왼쪽, ∠Dr–P2–P1=90°에서 오른쪽을 순차 조준하고 Pixhawk R/P와 공통 yaw를 사용한다. 이 논문은 다수 대응점으로 각 카메라 R,t를 추정하며 공통 yaw나 90° 배치를 요구하지 않는다. 보정/평가 자료 분리의 비교 근거이며 SASL 정확도 우위의 증거는 아니다.

## 좌표·시간 계약

논문의 GPS 지리 좌표(WGS 84), metric UTM 및 카메라 투영 좌표를 구분한다. K[R|t]의 R,t는 세계점을 카메라 좌표로 보내는 변환으로, t를 카메라 세계 위치로 복사하지 않는다. SASL의 GNSS NED [north,east,down] m, optical RDF [right,down,forward], 측정 baseline-center FRD [forward,right,down] m와 별도다. 논문 시계 offset을 SASL의 노출 시각·host 수신 시각과 동일시하지 않는다.

## 주제 관계

- [[Workstation - GPS baseline yaw 90 comparison]]
- [[Workstation - GNSS baseline yaw and camera geometry]]
- [[Workstation - Spatiotemporal sensor calibration]]
