---
색상그룹: "워크스테이션"
paper_id: "WS-032"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2021
venue_year: "IEEE Transactions on Circuits and Systems for Video Technology, 2021"
title: "Video Camera Latency Analysis and Measurement"
doi: "10.1109/tcsvt.2020.2978057"
source_url: "https://doi.org/10.1109/TCSVT.2020.2978057"
summary_access_level: "publisher abstract indexed"
summary_source_url: "https://doi.org/10.1109/TCSVT.2020.2978057"
summary_source_locator: "https://doi.org/10.1109/TCSVT.2020.2978057"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Video Camera Latency Analysis and Measurement

**출판처·연도:** IEEE Transactions on Circuits and Systems for Video Technology, 2021
**공식 출처:** [https://doi.org/10.1109/TCSVT.2020.2978057](https://doi.org/10.1109/TCSVT.2020.2978057)

## 논문 내용 요약

**연구 질문:** How can camera acquisition-to-output latency be measured with sub-frame resolution so cameras can be chosen for latency-sensitive video systems?

**방법과 평가:** Presents timecode-view, waveform-shift, and screen-photodetector measurement methods and discusses their precision/automation tradeoffs. Methods were applied to a sample camera and additional camera models.

**확인된 결과:** IEEE abstract reports approximately 1 ms measurement precision with sub-frame resolution; fastest cameras were below 5 ms latency, while many cameras incurred 1–3 frame periods.

**SASL과의 관계:** Camera output latency is relevant to SASL telemetry/video correlation and timing budgets, but output latency is distinct from exposure time and host receipt time.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1109/TCSVT.2020.2978057)

## 탐색 연결

capture-to-output latency 측정과 sub-frame timing — 직접

## 검토 상태

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Cross-track - Candidate error pathways|Cross-track — Error pathways to compare (unranked)]]
- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
