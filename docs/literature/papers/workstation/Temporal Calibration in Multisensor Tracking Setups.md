---
색상그룹: "워크스테이션"
paper_id: "WS-022"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: GF22VCVA
year: 2009
venue_year: "ISMAR, 2009"
title: "Temporal Calibration in Multisensor Tracking Setups"
author_hint: "Huber et al."
doi: "10.1109/ismar.2009.5336465"
source_url: "https://doi.org/10.1109/ISMAR.2009.5336465"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1109/ISMAR.2009.5336465"
summary_source_locator: "https://doi.org/10.1109/ISMAR.2009.5336465"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Temporal Calibration in Multisensor Tracking Setups

**Zotero:** [Zotero에서 열기](zotero://select/library/items/GF22VCVA)

**출판처·연도:** ISMAR, 2009
**목록의 저자 표기:** Huber et al.
**공식 출처:** [https://doi.org/10.1109/ISMAR.2009.5336465](https://doi.org/10.1109/ISMAR.2009.5336465)

## 논문 내용 요약

**연구 질문:** 질문: 비동기 추적 센서 사이의 시간 오프셋을 일반적인 방식으로 보정할 수 있는가?

**방법과 평가:** 센서 신호의 정규화 상호상관을 적용해 시간 오프셋을 추정하는 방법을 제안했다.

**확인된 결과:** 출판사 초록은 일반적인 다중 추적 센서 보정법을 제시하지만 정량 평가 결과는 확인되지 않았다.

**SASL과의 관계:** 시계열 기반 센서 정렬은 SASL 로그 정합에 참고가 될 수 있으나 영상 노출 시각을 다루지는 않는다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1109/ISMAR.2009.5336465)

## 탐색 연결

서로 다른 tracking sensor 간 temporal offset을 normalized cross-correlation으로 추정한다.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
