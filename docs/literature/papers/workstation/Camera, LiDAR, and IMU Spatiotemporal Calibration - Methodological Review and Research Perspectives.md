---
색상그룹: "워크스테이션"
paper_id: "WS-092"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2025
venue_year: "Sensors, 2025"
title: "Camera, LiDAR, and IMU Spatiotemporal Calibration: Methodological Review and Research Perspectives"
doi: "10.3390/s25175409"
source_url: "https://doi.org/10.3390/s25175409"
summary_access_level: "selected full text"
summary_source_url: "https://www.mdpi.com/1424-8220/25/17/5409"
summary_source_locator: "MDPI abstract; review Sections 3–4 and future-research discussion."
summary_coordinate_frames: "센서 프레임 사이의 강체 변환을 외부 보정 대상으로 설명하나, NED/ENU 등 구체적인 축 관례는 지정하지 않는다."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Camera, LiDAR, and IMU Spatiotemporal Calibration: Methodological Review and Research Perspectives

**출판처·연도:** Sensors, 2025
**공식 출처:** [https://doi.org/10.3390/s25175409](https://doi.org/10.3390/s25175409)

## 논문 내용 요약

**연구 질문:** 카메라–IMU, LiDAR–IMU, 카메라–LiDAR, 세 센서 결합의 공간·시간 보정 방법과 평가 기준을 체계적으로 비교할 필요가 있는가?

**방법과 평가:** 최신 외부 파라미터 보정 연구를 네 센서 조합으로 분류해 방법별 강점·한계, 평가 기준, 공개 코드·데이터셋과 연구 방향을 문헌 검토했다. 새로운 알고리즘 실험은 수행하지 않는다.

**확인된 결과:** 리뷰는 목표물 기반과 자연특징 기반 방법의 자동성·정확도·환경 민감도를 논의하고, 카메라·LiDAR·IMU 세 센서의 공동 온라인 보정은 데이터 연관과 연산 제약 때문에 여전히 어려운 과제로 정리한다.

**SASL과의 관계:** 다중 센서 외부·시간 보정의 선택지와 평가 항목을 비교하는 참고 자료다. 리뷰 자체는 SASL의 센서 계약이나 특정 보정법의 적용 가능성을 검증하지 않는다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/1424-8220/25/17/5409) — MDPI abstract; review Sections 3–4 and future-research discussion.

## 탐색 연결

heterogeneous sensors의 offset·jitter·drift review — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
