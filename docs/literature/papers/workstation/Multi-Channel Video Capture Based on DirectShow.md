---
색상그룹: "워크스테이션"
paper_id: "WS-055"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2010
venue_year: "IEEE ICISE, 2010"
title: "Multi-Channel Video Capture Based on DirectShow"
source_url: "https://ieeexplore.ieee.org/document/5689732"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/document/5689732"
summary_source_locator: "https://ieeexplore.ieee.org/abstract/document/5689732"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Multi-Channel Video Capture Based on DirectShow

**출판처·연도:** IEEE ICISE, 2010
**공식 출처:** [https://ieeexplore.ieee.org/document/5689732](https://ieeexplore.ieee.org/document/5689732)

## 논문 내용 요약

**연구 질문:** 질문: DirectShow를 이용해 여러 USB 카메라 영상을 동기 수집하고 인코딩할 수 있는가?

**방법과 평가:** 두 USB 카메라를 동기 읽기해 MPEG-4 코덱으로 처리하는 다채널 영상 캡처 구성을 제안한다.

**확인된 결과:** IEEE 초록은 구조가 단순하고 유지보수가 쉬운 감시 연구 플랫폼이라고 기술한다. 측정된 동기 오차는 초록에 없다.

**SASL과의 관계:** 멀티카메라 캡처 파이프라인은 SASL 기록 앱과 주제상 인접하지만 동기 정확도에 대한 수치 근거는 없다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/document/5689732) — https://ieeexplore.ieee.org/abstract/document/5689732

## 탐색 연결

두 USB 카메라의 동시 capture와 encoding system — 인접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
