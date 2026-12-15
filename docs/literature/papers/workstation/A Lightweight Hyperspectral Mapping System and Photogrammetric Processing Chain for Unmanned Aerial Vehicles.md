---
색상그룹: "워크스테이션"
paper_id: "WS-085"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2014
venue_year: "Remote Sensing, 2014"
title: "A Lightweight Hyperspectral Mapping System and Photogrammetric Processing Chain for Unmanned Aerial Vehicles"
doi: "10.3390/rs61111013"
source_url: "https://doi.org/10.3390/rs61111013"
summary_access_level: "publisher abstract"
summary_source_url: "https://research.wur.nl/en/publications/a-lightweight-hyperspectral-mapping-system-and-photogrammetric-pr/"
summary_source_locator: "WUR institutional record abstract; MDPI article abstract and geometric-processing section."
summary_coordinate_frames: "GPS-INS 방향을 Northing/Easting/Altitude와 Roll/Pitch/Yaw로 기술하며 DSM에 투영한다고 명시한다. 해당 축의 부호·기준 CRS는 초록에서 확인하지 않았다."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# A Lightweight Hyperspectral Mapping System and Photogrammetric Processing Chain for Unmanned Aerial Vehicles

**출판처·연도:** Remote Sensing, 2014
**공식 출처:** [https://doi.org/10.3390/rs61111013](https://doi.org/10.3390/rs61111013)

## 논문 내용 요약

**연구 질문:** 소형 회전익 UAV에 실을 수 있는 초경량 초분광 매핑 장치와 푸시브룸 영상의 자동 지리보정 처리 흐름을 설계할 수 있는가?

**방법과 평가:** 400–950 nm 푸시브룸 분광기, 사진측량 카메라, 소형 GPS-INS를 동기화한 2.0 kg HYMSY를 제작했다. 사진측량으로 DSM과 시스템 자세를 계산한 뒤 GPS-INS 자료와 함께 초분광 데이터를 DSM에 투영해 지리보정하고 농업·서식지 비행에 적용했다.

**확인된 결과:** 처리 흐름은 외부 DSM 없이 초분광 푸시브룸 자료의 자동 지리보정을 수행했고, 내부 정확도는 수 픽셀 수준으로 보고됐다. 일반 비행에서 RGB 정사영상 1–5 cm, DSM 5–10 cm, 초분광 데이터큐브 10–50 cm 해상도를 제시했다.

**SASL과의 관계:** UAV 영상의 GPS-INS 동기화와 지리보정 사례라는 점에서 참고할 수 있다. 초분광 농업 매핑의 성능을 SASL의 표적 측정·삼각측량에 그대로 적용할 근거는 없다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://research.wur.nl/en/publications/a-lightweight-hyperspectral-mapping-system-and-photogrammetric-pr/) — WUR institutional record abstract; MDPI article abstract and geometric-processing section.

## 탐색 연결

camera, spectrometer, GNSS/INS exposure timing integration — 인접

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
