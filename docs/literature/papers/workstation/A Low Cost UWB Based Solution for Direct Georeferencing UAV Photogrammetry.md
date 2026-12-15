---
색상그룹: "워크스테이션"
paper_id: "WS-100"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2017
venue_year: "Remote Sensing, 2017"
title: "A Low Cost UWB Based Solution for Direct Georeferencing UAV Photogrammetry"
doi: "10.3390/rs9050414"
source_url: "https://doi.org/10.3390/rs9050414"
summary_access_level: "selected full text"
summary_source_url: "https://www.mdpi.com/2072-4292/9/5/414"
summary_source_locator: "MDPI abstract; Sections 2, 4–5 and Appendix B."
summary_coordinate_frames: "UWB 앵커가 정의하는 지역 좌표계를 사용하고 최소 세 개의 전역 좌표가 알려진 점으로 지리참조 변환을 만든다고 명시한다. 본문은 x축을 앵커 1→2, z축을 중력 반대 방향에 가깝게 정의한다."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# A Low Cost UWB Based Solution for Direct Georeferencing UAV Photogrammetry

**출판처·연도:** Remote Sensing, 2017
**공식 출처:** [https://doi.org/10.3390/rs9050414](https://doi.org/10.3390/rs9050414)

## 논문 내용 요약

**연구 질문:** GNSS가 불안정한 환경의 UAV 사진측량에서 저가 UWB 위치 자료로 GCP 없이 미터 척도 재구성과 지리참조를 할 수 있는가?

**방법과 평가:** 사전 보정 카메라와 UWB 앵커를 이용해 UAV 위치를 추정하고, EKF·영상 특징점과 사진측량 재구성으로 지역 UWB 좌표계의 척도·변환을 구했다. 건물 입면을 사례로 레이저 스캔/체크점 및 4개 지상기준점 결과와 비교했다.

**확인된 결과:** UWB 위치로 지리참조한 90개 입면 체크점의 평균 오차는 0.29 m였고, 비교용 4개 GCP 방식은 0.18 m였다. 저자들은 위치와 척도 복원은 가능하지만 사례에서 GCP보다 오차가 컸다고 보고한다.

**SASL과의 관계:** GNSS 취약 조건에서 대체 위치원과 영상 재구성을 결합한 사례로 참고할 수 있다. SASL의 GNSS/RTK·카메라·표적 기하와 다른 UWB 기반 건물 입면 사례이므로 직접 적용성은 확인되지 않았다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/2072-4292/9/5/414) — MDPI abstract; Sections 2, 4–5 and Appendix B.

## 탐색 연결

UWB/GNSS 대체 reference와 camera georeferencing — 인접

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
