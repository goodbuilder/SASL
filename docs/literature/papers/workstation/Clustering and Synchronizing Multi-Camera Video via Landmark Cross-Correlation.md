---
색상그룹: "워크스테이션"
paper_id: "WS-034"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "Author-hosted ICASSP 2012 paper: abstract and Section 2 (proposed method, including 2.1–2.2) checked; full text not comprehensively reviewed."
review_stage: selected_sections
zotero_match_status: no_doi
year: 2012
venue_year: "IEEE ICASSP, 2012"
title: "Clustering and Synchronizing Multi-Camera Video via Landmark Cross-Correlation"
source_url: "https://ieeexplore.ieee.org/document/6288396/"
summary_access_level: "author-hosted conference paper; selected sections"
summary_source_url: "https://paris.cs.illinois.edu/pubs/bryan-icassp2012.pdf"
summary_source_locator: "https://paris.cs.illinois.edu/pubs/bryan-icassp2012.pdf"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Clustering and Synchronizing Multi-Camera Video via Landmark Cross-Correlation

**출판처·연도:** IEEE ICASSP, 2012
**공식 출처:** [https://ieeexplore.ieee.org/document/6288396/](https://ieeexplore.ieee.org/document/6288396/)

## 논문 내용 요약

**연구 질문:** Can a large unorganized collection of video/audio recordings be clustered by event and synchronized, including pairs that do not overlap in time?

**방법과 평가:** Landmark-based audio fingerprinting identifies recordings of the same event and estimates relative timing; a refinement stage resolves inconsistent pairwise estimates and aligns non-overlapping portions within clusters. The paper relates the technique to cross-correlation/TDOA on a nonlinear signal transform.

**SASL과의 관계:** Audio-assisted clustering and synchronization can inform retrospective alignment of SASL recordings if audio is available, but it does not directly calibrate exposure timestamps.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://paris.cs.illinois.edu/pubs/bryan-icassp2012.pdf)

## 탐색 연결

audio landmark로 분산 카메라 영상 묶기와 정렬 — 직접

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
