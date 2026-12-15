---
색상그룹: "워크스테이션"
paper_id: "WS-015"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: 676HVGYA
year: 2017
venue_year: "ISPRS Journal of Photogrammetry and Remote Sensing, 2017"
title: "Time Synchronization of Consumer Cameras on Micro Aerial Vehicles"
author_hint: "Skaloud & Rehak"
doi: "10.1016/j.isprsjprs.2016.11.009"
source_url: "https://doi.org/10.1016/j.isprsjprs.2016.11.009"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1016/j.isprsjprs.2016.11.009"
summary_source_locator: "https://www.sciencedirect.com/science/article/pii/S0924271616303823"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Time Synchronization of Consumer Cameras on Micro Aerial Vehicles

**Zotero:** [Zotero에서 열기](zotero://select/library/items/676HVGYA)

**출판처·연도:** ISPRS Journal of Photogrammetry and Remote Sensing, 2017
**목록의 저자 표기:** Skaloud & Rehak
**공식 출처:** [https://doi.org/10.1016/j.isprsjprs.2016.11.009](https://doi.org/10.1016/j.isprsjprs.2016.11.009)

## 논문 내용 요약

**연구 질문:** 질문: MAV에서 소비자 카메라와 항법센서 사이의 시각 지연이 지오리퍼런싱에 미치는 영향을 어떻게 줄일 수 있는가?

**방법과 평가:** 항공 제어 관측 모델을 구현·평가해 영상센서의 잔여 지연을 추정하며 카메라 이벤트를 GNSS/항법 공통 시간축에 등록한다.

**확인된 결과:** 출판사 초록은 지연 추정 및 매핑 정확도에 대한 필요성을 제시하지만 구체 수치는 검색 결과에서 확인되지 않았다.

**SASL과의 관계:** 카메라-GNSS 시각 정합은 SASL 항법·영상 기록과 직접적인 주제 인접성이 있다. 본 연구 장비 조건의 성능은 별도 검증이 필요하다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1016/j.isprsjprs.2016.11.009) — https://www.sciencedirect.com/science/article/pii/S0924271616303823

## 탐색 연결

consumer camera와 GNSS/IMU의 residual time delay를 aerial control로 추정한다.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
