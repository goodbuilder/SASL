---
색상그룹: "워크스테이션"
paper_id: "WS-030"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: matched
zotero_item_key: "5EWFQL9U"
year: 2025
venue_year: "Nature Communications, 2025"
title: "Syntalos: a software for precise synchronization of simultaneous multi-modal data acquisition and closed-loop interventions"
aliases:
  - "Syntalos: A Software for Precise Synchronization of Simultaneous Multi-Modal Data Acquisition"
author_hint: "Klumpp et al."
doi: "10.1038/s41467-025-56081-9"
source_url: "https://doi.org/10.1038/s41467-025-56081-9"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.1038/s41467-025-56081-9"
summary_source_locator: "https://www.nature.com/articles/s41467-025-56081-9"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
  - graph-overview
---
# Syntalos: A Software for Precise Synchronization of Simultaneous Multi-Modal Data Acquisition

**Zotero:** [Zotero에서 열기](zotero://select/library/items/5EWFQL9U)

**출판처·연도:** Nature Communications, 2025
**목록의 저자 표기:** Klumpp et al.
**공식 출처:** [https://doi.org/10.1038/s41467-025-56081-9](https://doi.org/10.1038/s41467-025-56081-9)

## 논문 내용 요약

**연구 질문:** 질문: 다양한 생체신호·영상 장치를 공통 소프트웨어에서 장시간 동기화하고 폐루프 개입까지 지원할 수 있는가?

**방법과 평가:** Linux 소프트웨어 플랫폼이 CLOCK_MONOTONIC을 master clock으로 삼고 장치별 시계를 지속 비교·보정한다. 여러 카메라·전기생리·마이크로컨트롤러로 24시간 이상 성능을 평가했다.

**확인된 결과:** Nature 초록/본문은 장치 간 타임스탬프 동기화가 24시간 넘게 안정적으로 유지됐다고 보고한다.

**SASL과의 관계:** 다중 장치 기록·공통 타임라인은 SASL의 기록 아키텍처와 구조적으로 비교할 수 있으나 도메인과 센서 인터페이스가 다르다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.1038/s41467-025-56081-9) — https://www.nature.com/articles/s41467-025-56081-9

## 탐색 연결

CLOCK_MONOTONIC master clock에 장치 clock을 정렬하고 24시간 이상 동기를 평가한 acquisition software.

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Cross-track - Candidate error pathways|Cross-track — Error pathways to compare (unranked)]]
- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
