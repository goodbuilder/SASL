---
색상그룹: "워크스테이션"
paper_id: "WS-086"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2015
venue_year: "Sensors, 2015"
title: "New Calibration Method Using Low Cost MEMS IMUs to Verify the Performance of UAV-Borne MMS Payloads"
doi: "10.3390/s150306560"
source_url: "https://doi.org/10.3390/s150306560"
summary_access_level: "publisher abstract"
summary_source_url: "https://www.mdpi.com/1424-8220/15/3/6560"
summary_source_locator: "MDPI abstract and calibration section; Purdue institutional repository abstract."
summary_coordinate_frames: "본문은 body frame (b), camera frame (c), local-level frame (l)을 구분하고 카메라-바디 및 바디-로컬레벨 변환을 정의한다."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# New Calibration Method Using Low Cost MEMS IMUs to Verify the Performance of UAV-Borne MMS Payloads

**출판처·연도:** Sensors, 2015
**공식 출처:** [https://doi.org/10.3390/s150306560](https://doi.org/10.3390/s150306560)

## 논문 내용 요약

**연구 질문:** 저비용 전술급 MEMS IMU를 이용한 UAV 탑재 이동매핑시스템에서 직접 지리참조의 정확도를 높이고, 카메라 노출 지연을 보정할 수 있는가?

**방법과 평가:** 서로 다른 전술급 MEMS IMU를 쓴 두 POS 구성을 설계하고, 사진측량 번들조정과 INS/GPS를 이용해 레버암·보어사이트각·셔터 지연을 함께 추정하는 운동 중 보정법을 기존 보정과 비교했다. 300 m 고도 비행 자료로 무지상기준점 직접 지리참조를 평가했다.

**확인된 결과:** 저자 저장소 초록은 새 보정법이 직접 지리참조 정확도를 약 20% 높였다고 보고한다. 새 POS의 300 m 비행에서 수평 정확도는 약 5.8 m, 3차원 정확도는 8 m 미만으로 제시됐다.

**SASL과의 관계:** 카메라 노출시각과 INS/GPS 시각, 외부 파라미터를 함께 보정한다는 점은 항공 영상과 비행기록 정합에 참고할 수 있다. 보고된 수 m급 정확도는 SASL의 목표 정확도나 데이터에 대한 검증 근거가 아니다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://www.mdpi.com/1424-8220/15/3/6560) — MDPI abstract and calibration section; Purdue institutional repository abstract.

## 탐색 연결

camera exposure delay와 IMU boresight/lever-arm calibration — 인접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
