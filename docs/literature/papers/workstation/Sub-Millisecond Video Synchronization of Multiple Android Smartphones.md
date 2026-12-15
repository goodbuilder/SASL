---
색상그룹: "워크스테이션"
paper_id: "WS-028"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: 5T39D6HZ
year: 2021
venue_year: "IEEE Sensors, 2021"
title: "Sub-Millisecond Video Synchronization of Multiple Android Smartphones"
author_hint: "Akhmetyanov et al."
doi: "10.1109/sensors47087.2021.9639782"
source_url: "https://doi.org/10.1109/SENSORS47087.2021.9639782"
summary_access_level: "author repository abstract"
summary_source_url: "https://arxiv.org/abs/2107.00987"
summary_source_locator: "https://arxiv.org/abs/2107.00987"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Sub-Millisecond Video Synchronization of Multiple Android Smartphones

**Zotero:** [Zotero에서 열기](zotero://select/library/items/5T39D6HZ)

**출판처·연도:** IEEE Sensors, 2021
**목록의 저자 표기:** Akhmetyanov et al.
**공식 출처:** [https://doi.org/10.1109/SENSORS47087.2021.9639782](https://doi.org/10.1109/SENSORS47087.2021.9639782)

## 논문 내용 요약

**연구 질문:** Can inexpensive Android smartphones form an easy-to-deploy multi-view camera system with sub-millisecond video synchronization?

**방법과 평가:** A public Android recording app uses a generalized timestamping model, tested across 47 physical devices. Timing is quantified with a light setup and the app is demonstrated qualitatively with panorama stitching.

**확인된 결과:** The authors report sub-millisecond system synchronization and clock drift below 1.2 ms/minute for most tested devices.

**SASL과의 관계:** Low-cost multi-camera timing and device-clock drift are relevant to SASL camera recording, but phone hardware and timestamp pipelines differ from the installed cameras.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://arxiv.org/abs/2107.00987)

## 탐색 연결

Android timestamp model과 47기기 검증으로 smartphone camera sync/drift를 평가한다.

## 검토 상태

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
