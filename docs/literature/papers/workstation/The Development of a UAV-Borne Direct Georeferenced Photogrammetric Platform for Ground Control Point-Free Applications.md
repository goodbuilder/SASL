---
색상그룹: "워크스테이션"
paper_id: "WS-094"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2012
venue_year: "Sensors, 2012"
title: "The Development of a UAV-Borne Direct Georeferenced Photogrammetric Platform for Ground Control Point-Free Applications"
doi: "10.3390/s120709161"
source_url: "https://doi.org/10.3390/s120709161"
summary_access_level: "selected full text"
summary_source_url: "https://www.mdpi.com/1424-8220/12/7/9161"
summary_source_locator: "MDPI abstract; Sections 3–5 and conclusions."
summary_coordinate_frames: "결과를 x/y 수평과 z 수직 성분으로 보고하지만, 좌표계·축 방향·기준면은 초록에서 특정하지 않는다."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# The Development of a UAV-Borne Direct Georeferenced Photogrammetric Platform for Ground Control Point-Free Applications

**출판처·연도:** Sensors, 2012
**공식 출처:** [https://doi.org/10.3390/s120709161](https://doi.org/10.3390/s120709161)

## 논문 내용 요약

**연구 질문:** 지상기준점이 없는 긴급·소규모 조사에 사용할 수 있도록 저비용 UAV 직접 지리참조 사진측량 플랫폼을 구현하고 위치 정확도를 확인할 수 있는가?

**방법과 평가:** 고정익 UAV에 MEMS INS/GPS POS를 탑재하고 단일주파수 GPS 반송파 위상 차분 처리, 카메라·레버암·보어사이트 보정을 구성했다. 지상기준점 없이 300 m 고도에서 비행시험을 수행해 직접 지리참조 결과를 평가했다.

**확인된 결과:** 예비 비행시험에서 수평 x/y 위치 정확도는 약 5 m, 수직 z 오차는 10 m 미만으로 보고됐다.

**SASL과의 관계:** GNSS/INS, 카메라 보정, GCP 없는 직접 지리참조의 초기 사례다. 수 m 정확도의 결과는 SASL의 정밀 위치·삼각측량 목표에 대한 실증 근거가 아니다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/1424-8220/12/7/9161) — MDPI abstract; Sections 3–5 and conclusions.

## 탐색 연결

PPS-triggered camera/GNSS time mark — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
