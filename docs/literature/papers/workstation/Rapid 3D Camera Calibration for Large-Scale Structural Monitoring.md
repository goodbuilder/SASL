---
색상그룹: "위성항법기준선비교"
paper_id: "WS-201"
type: literature-paper-node
track: "Workstation"
list_status: "focused-comparator"
review_stage: selected_sections
review_status: "publisher metadata and selected method, experiment, and limitation sections checked; not a comprehensive full-text review"
zotero_match_status: not_checked
year: 2025
venue_year: "Remote Sensing, 2025, 17(15), 2720"
title: "Rapid 3D Camera Calibration for Large-Scale Structural Monitoring"
doi: "10.3390/rs17152720"
source_url: "https://www.mdpi.com/2072-4292/17/15/2720"
checked: 2026-10-28
tags:
  - literature-paper
  - workstation
  - focused-comparator
  - gps-baseline-yaw
---

# Rapid 3D Camera Calibration for Large-Scale Structural Monitoring

**저자·출판:** Fabio Bottalico, Nicholas A. Valente, Christopher Niezrecki, Kshitij Jerath, Yan Luo, Alessandro Sabato. *Remote Sensing*, 17(15), 2720 (2025). [DOI](https://doi.org/10.3390/rs17152720)

**확인 근거:** [출판사 원문](https://www.mdpi.com/2072-4292/17/15/2720), §§2.2, 3–5. 서지정보와 해당 절의 공개 본문을 확인했으며 전문 정독·재현 완료를 뜻하지 않는다. Zotero 대조는 이번 작업에서 수행하지 않았다.

## 질문과 방법

대형 보정판 없이 IMU 3개와 레이저 거리센서로 스테레오 외부 파라미터를 구성한다. §2.2는 사전 보정한 내부 파라미터, 센서 자세 및 거리로 상대 R,t와 fundamental matrix를 계산한다. 카메라 몸체의 레이저 조준점과 광학 중심 사이 오프셋도 보정한다. 카메라는 관측 중 고정하며 초점·조리개 설정을 유지한다.

## 근거와 한계

§§3–4는 이동 평면 표적과 3층 모형 구조물의 두 실험실 시험을 다룬다. 첫 시험에서 영상 기반 보정과의 변위 차이는 면내 약 1.5%, 면외 약 3.2%였다. 센서 보정은 내부 보정을 포함해 약 5분이 걸렸고 외부 파라미터용 센서 수집은 20초였다. 이는 두 방법의 일치도이며 절대 위치 정답 대비 정확도와 다르다. 실제 대형 야외 구조물 검증과 취득 중 실시간 재보정은 완료되지 않았다. 레이저 조준, 장착 제작 오차와 센서 갱신률이 한계다.

## SASL Workstation과의 관계

외부 센서와 설치 기하로 R,t를 구성한다는 점이 가깝다. SASL의 GNSS baseline·단일 Drone GNSS 표적 조준·Pixhawk R/P·공통 yaw 대신, 이 논문은 IMU와 레이저 및 기구 변환을 사용한다. GNSS 수직 표적 방식의 직접 선행 실험은 아니다. 광학 중심과 안테나/몸체 위치의 차이를 다루는 비교 근거로 유용하다.

## 좌표·시간 계약

논문 표 1–2의 상대 R,t는 Camera #1 기준이며 translation 단위는 mm다. 논문의 α/β/γ, X/Y/Z를 SASL의 Euler 순서나 NED/FRD/RDF로 자동 해석하지 않는다. SASL GNSS baseline은 NED [north,east,down] m, optical은 RDF [right,down,forward], 측정 출력은 baseline-center FRD [forward,right,down] m다. 센서 수집 시간과 영상 동기화는 별도 조건이며 SASL 노출 동기화 성능을 입증하지 않는다.

## 주제 관계

- [[Workstation - GPS baseline yaw 90 comparison]]
- [[Workstation - GNSS baseline yaw and camera geometry]]
- [[Workstation - Spatiotemporal sensor calibration]]
