---
색상그룹: "워크스테이션"
paper_id: "WS-035"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2010
venue_year: "IEEE Transactions on Multimedia, 2010"
title: "Synchronization of Multi-Camera Video Recordings Based on Audio"
doi: "10.1109/tmm.2009.2036285"
source_url: "https://doi.org/10.1109/TMM.2009.2036285"
summary_access_level: "publisher-indexed abstract via author profile"
summary_source_url: "https://doi.org/10.1109/TMM.2009.2036285"
summary_source_locator: "https://doi.org/10.1109/TMM.2009.2036285"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Synchronization of Multi-Camera Video Recordings Based on Audio

**출판처·연도:** IEEE Transactions on Multimedia, 2010
**공식 출처:** [https://doi.org/10.1109/TMM.2009.2036285](https://doi.org/10.1109/TMM.2009.2036285)

## 논문 내용 요약

**연구 질문:** Can multiple recordings of the same event be synchronized automatically by detecting and matching audio/video features in their recorded content?

**방법과 평가:** The source article associated with the supplied DOI proposes content-based audio-visual feature detection and matching, experimentally assesses three realizations on a common dataset, and discusses practical usability.

**확인된 결과:** The indexed abstract reports robustness to ambient noise and audio-visual artifacts and no restriction on the number or movement of cameras; it gives no numeric timing result.

**SASL과의 관계:** Content-based A/V alignment could help retrospective synchronization of SASL recordings, but does not measure exposure time or replace camera hardware timing.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1109/TMM.2009.2036285)

## 탐색 연결

audio-visual event로 여러 영상의 offset 보정 — 직접

## 검토 상태

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
