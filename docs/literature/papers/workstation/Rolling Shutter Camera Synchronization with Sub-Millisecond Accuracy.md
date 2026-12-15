---
색상그룹: "워크스테이션"
paper_id: "WS-027"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: matched
zotero_item_key: Q4AA5NZR
year: 2017
venue_year: "VISAPP, 2017"
title: "Rolling Shutter Camera Synchronization with Sub-Millisecond Accuracy"
author_hint: "Šmíd & Matas"
doi: "10.5220/0006175402380245"
source_url: "https://doi.org/10.5220/0006175402380245"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.5220/0006175402380245"
summary_source_locator: "https://www.scitepress.org/PublishedPapers/2017/61754/61754.pdf"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Rolling Shutter Camera Synchronization with Sub-Millisecond Accuracy

**Zotero:** [Zotero에서 열기](zotero://select/library/items/Q4AA5NZR)

**출판처·연도:** VISAPP, 2017
**목록의 저자 표기:** Šmíd & Matas
**공식 출처:** [https://doi.org/10.5220/0006175402380245](https://doi.org/10.5220/0006175402380245)

## 논문 내용 요약

**연구 질문:** 질문: 시야가 겹치지 않는 rolling-shutter 영상 스트림을 sub-millisecond 수준으로 동기화할 수 있는가?

**방법과 평가:** 플래시 같은 급격한 조명 변화를 이용한다. rolling-shutter 행별 노출 시작 지연을 활용해 여러 카메라·프레임률의 시각 변환을 추정하고 아이스하키 영상 4개 스트림으로 검증했다.

**확인된 결과:** 평가에서 시간 오차 표준편차 0.3–0.5 ms를 보고한다.

**SASL과의 관계:** 영상 기반 오프라인 시간 정합은 SASL 카메라 타이밍 검증에 참고될 수 있지만 조명 신호와 rolling-shutter 조건이 다르면 적용성은 미확인이다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.5220/0006175402380245) — https://www.scitepress.org/PublishedPapers/2017/61754/61754.pdf

## 탐색 연결

rolling-shutter row delay와 flash event를 이용해 비중첩 camera도 align한다.

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
