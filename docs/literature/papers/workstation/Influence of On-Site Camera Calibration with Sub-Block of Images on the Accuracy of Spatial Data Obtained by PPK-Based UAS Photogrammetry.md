---
색상그룹: "워크스테이션"
paper_id: "WS-096"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2023
venue_year: "Remote Sensing, 2023"
title: "Influence of On-Site Camera Calibration with Sub-Block of Images on the Accuracy of Spatial Data Obtained by PPK-Based UAS Photogrammetry"
doi: "10.3390/rs15123126"
source_url: "https://doi.org/10.3390/rs15123126"
summary_access_level: "selected full text"
summary_source_url: "https://www.mdpi.com/2072-4292/15/12/3126"
summary_source_locator: "MDPI abstract; Section 2.2; Table 1 (self-calibration residuals)."
summary_coordinate_frames: "본문은 object-space X/Y/Z와 카메라 위치 Xs/Ys/Zs를 표기하지만 좌표계 및 축 부호 관례는 확인하지 않았다."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Influence of On-Site Camera Calibration with Sub-Block of Images on the Accuracy of Spatial Data Obtained by PPK-Based UAS Photogrammetry

**출판처·연도:** Remote Sensing, 2023
**공식 출처:** [https://doi.org/10.3390/rs15123126](https://doi.org/10.3390/rs15123126)

## 논문 내용 요약

**연구 질문:** PPK 기반 UAS 사진측량에서 소규모 영상 블록을 이용한 현장 카메라 보정이 산출 공간자료 정확도에 어떤 영향을 주는가?

**방법과 평가:** MDPI 본문은 중앙부의 10장 하위 블록(서로 반대 방향의 두 스트립, 각 5장)과 보이는 GCP를 이용한 현장 보정 구성을 설명한다. 색인된 표는 0·1·3 GCP 자체보정 실험의 카메라 위치 및 GCP 잔차를 비교한다.

**확인된 결과:** 표의 카메라 위치 잔차는 GCP 수에 따라 달라지며, 본문은 0·1·3 GCP 조건별 수치와 내부표정 계수를 제시한다. 확인된 발췌만으로 단조로운 정확도 개선이나 보편적 최적 구성을 결론내리지는 않는다.

**SASL과의 관계:** 현장 카메라 보정과 PPK 지리참조의 정확도 평가를 설계할 때 참고할 수 있다. SASL 장비의 카메라 모델·비행 조건이 다르므로 해당 보정 결과를 직접 적용할 수 없다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/2072-4292/15/12/3126) — MDPI abstract; Section 2.2; Table 1 (self-calibration residuals).

## 탐색 연결

on-site calibration과 PPK georeferencing — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
