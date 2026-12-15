---
색상그룹: "워크스테이션"
paper_id: "WS-037"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_doi
year: 2017
venue_year: "CVPR, 2017"
title: "Spatio-Temporal Alignment of Non-Overlapping Sequences From Independently Panning Cameras"
source_url: "https://openaccess.thecvf.com/content_cvpr_2017/papers/Safdarnejad_Spatio-Temporal_Alignment_of_CVPR_2017_paper.pdf"
summary_access_level: "official proceedings full text"
summary_source_url: "https://openaccess.thecvf.com/content_cvpr_2017/papers/Safdarnejad_Spatio-Temporal_Alignment_of_CVPR_2017_paper.pdf"
summary_source_locator: "https://openaccess.thecvf.com/content_cvpr_2017/papers/Safdarnejad_Spatio-Temporal_Alignment_of_CVPR_2017_paper.pdf"
summary_coordinate_frames: "The paper states that aligned sequences are placed in a common coordinate system; its axes/origin convention is not specified in the abstract."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Spatio-Temporal Alignment of Non-Overlapping Sequences From Independently Panning Cameras

**출판처·연도:** CVPR, 2017
**공식 출처:** [https://openaccess.thecvf.com/content_cvpr_2017/papers/Safdarnejad_Spatio-Temporal_Alignment_of_CVPR_2017_paper.pdf](https://openaccess.thecvf.com/content_cvpr_2017/papers/Safdarnejad_Spatio-Temporal_Alignment_of_CVPR_2017_paper.pdf)

## 논문 내용 요약

**연구 질문:** Can video sequences from independently panning cameras be spatially and temporally aligned when their fields of view have no direct overlap?

**방법과 평가:** Reconstructs each sequence’s background and registers the backgrounds even without overlap, then synchronizes moving-object trajectories so they agree across sequences. Evaluated quantitatively and qualitatively on non-overlapping sequences.

**확인된 결과:** CVF proceedings report successful spatiotemporal alignment in the proposed challenging non-overlapping scenario.

**SASL과의 관계:** Non-overlapping video alignment is relevant to retrospective multi-camera analysis, but it is not a direct measurement of synchronized camera exposure or metric stereo depth.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://openaccess.thecvf.com/content_cvpr_2017/papers/Safdarnejad_Spatio-Temporal_Alignment_of_CVPR_2017_paper.pdf)

## 탐색 연결

비중첩·독립 이동 카메라 sequence 정렬 — 직접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
