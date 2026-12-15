---
색상그룹: "워크스테이션"
paper_id: "WS-043"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2017
venue_year: "Sensors, 2017"
title: "Stroboscope Based Synchronization of Full Frame CCD Sensors"
doi: "10.3390/s17040799"
source_url: "https://doi.org/10.3390/s17040799"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s17040799"
summary_source_locator: "https://www.mdpi.com/1424-8220/17/4/799"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Stroboscope Based Synchronization of Full Frame CCD Sensors

**출판처·연도:** Sensors, 2017
**공식 출처:** [https://doi.org/10.3390/s17040799](https://doi.org/10.3390/s17040799)

## 논문 내용 요약

**연구 질문:** 질문: full-frame CCD 카메라들을 노출 중 발생하는 smear로 정밀 동기화할 수 있는가?

**방법과 평가:** 스트로보스코프의 smear 점으로 프레임을 정렬한 뒤 hidden Markov model로 시퀀스를 맞춘다.

**확인된 결과:** 출판사 본문은 전통적 소프트웨어의 프레임 단위 동기화보다 높은 정확도를 보고한다.

**SASL과의 관계:** 스트로브 기반 오프라인 검증은 SASL 영상 동기 계측과 관련될 수 있으나 해당 장치에서의 정확도는 확인되지 않았다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s17040799) — https://www.mdpi.com/1424-8220/17/4/799

## 탐색 연결

strobe smear로 frame phase 정렬 — 직접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Cross-track - Candidate error pathways|Cross-track — Error pathways to compare (unranked)]]
- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
