---
색상그룹: "워크스테이션"
paper_id: "WS-098"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2021
venue_year: "Remote Sensing, 2021"
title: "Implementation and Validation of a High Accuracy UAV-Photogrammetry Based Rail Track Inspection System"
doi: "10.3390/rs13030384"
source_url: "https://doi.org/10.3390/rs13030384"
summary_access_level: "publisher abstract"
summary_source_url: "https://www.mdpi.com/2072-4292/13/3/384"
summary_source_locator: "MDPI abstract and conclusions."
summary_coordinate_frames: "XY 평면과 고도 오차를 보고하지만, 좌표계·축 방향 관례는 초록에서 특정하지 않는다."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Implementation and Validation of a High Accuracy UAV-Photogrammetry Based Rail Track Inspection System

**출판처·연도:** Remote Sensing, 2021
**공식 출처:** [https://doi.org/10.3390/rs13030384](https://doi.org/10.3390/rs13030384)

## 논문 내용 요약

**연구 질문:** 컨테이너 터미널 크레인 레일의 위치를 운행 중단을 줄이면서 밀리미터 수준으로 측정할 UAV 사진측량·자동 레일 추출 흐름을 만들 수 있는가?

**방법과 평가:** 35 m 고도에서 150 mm 및 80 mm 망원렌즈와 1.1 및 1.9 m/s 속도로 비행해 영상을 취득했다. 표면모델에서 레일을 자동 추출하고 지상 기준측량과 비교해 레일 중심 위치와 고도를 검증했다.

**확인된 결과:** 저자들은 레일 위치에서 XY 평면 RMSE 3 mm, 고도 RMSE 8 mm를 달성했다고 보고한다. 80 mm 렌즈도 150 mm 렌즈와 유사한 평면 정확도를 보였고, 처리 흐름은 블록 활동을 중단하지 않고 측정하도록 설계됐다.

**SASL과의 관계:** 고해상도 UAV 사진측량의 독립 기준자료·자동 추출 검증 사례로 참고 가능하다. 크레인 레일의 정밀 매핑은 SASL의 공중 표적 관측과 다른 작업이며 수치 정확도를 전이할 수 없다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://www.mdpi.com/2072-4292/13/3/384) — MDPI abstract and conclusions.

## 탐색 연결

exposure·motion blur 조건의 UAV inspection — 인접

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
