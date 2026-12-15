---
색상그룹: "워크스테이션"
paper_id: "WS-051"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2025
venue_year: "Sensors, 2025"
title: "Reference Platform for ADAS Camera System Evaluation"
doi: "10.3390/s25061690"
source_url: "https://doi.org/10.3390/s25061690"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s25061690"
summary_source_locator: "https://www.mdpi.com/1424-8220/25/6/1690"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Reference Platform for ADAS Camera System Evaluation

**출판처·연도:** Sensors, 2025
**공식 출처:** [https://doi.org/10.3390/s25061690](https://doi.org/10.3390/s25061690)

## 논문 내용 요약

**연구 질문:** 질문: ADAS 카메라 평가를 위해 시간 동기화된 카메라·LiDAR 참조 측정 플랫폼을 구성할 수 있는가?

**방법과 평가:** 참조 센서 위치와 FOV를 설계하고 원시 카메라/LiDAR 데이터를 시간 정합해 표적을 추출·연관한 뒤 시험 센서 결과를 평가한다.

**확인된 결과:** MDPI 자료는 플랫폼과 평가 도구 체인을 설명한다. 검증 범위와 수치 결과는 이 항목에서 요약하지 않았다.

**SASL과의 관계:** 시간 동기 멀티모달 기준 계측은 SASL 검증 장비 구성에 구조적으로 관련되지만 도로 ADAS와 항공 측정의 요구는 다르다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s25061690) — https://www.mdpi.com/1424-8220/25/6/1690

## 탐색 연결

PTP·hardware trigger와 acquired timestamp 기반 camera–LiDAR 평가 — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
