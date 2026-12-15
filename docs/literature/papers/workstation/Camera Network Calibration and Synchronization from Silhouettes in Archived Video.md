---
색상그룹: "워크스테이션"
paper_id: "WS-023"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: matched
zotero_item_key: T2F8ZB8M
year: 2010
venue_year: "International Journal of Computer Vision, 2010"
title: "Camera Network Calibration and Synchronization from Silhouettes in Archived Video"
author_hint: "Sinha & Pollefeys"
doi: "10.1007/s11263-009-0269-2"
source_url: "https://doi.org/10.1007/s11263-009-0269-2"
summary_access_level: "author repository full text"
summary_source_url: "https://people.inf.ethz.ch/~pomarc/pubs/SinhaIJCV09draft.pdf"
summary_source_locator: "https://people.inf.ethz.ch/~pomarc/pubs/SinhaIJCV09draft.pdf"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Camera Network Calibration and Synchronization from Silhouettes in Archived Video

**Zotero:** [Zotero에서 열기](zotero://select/library/items/T2F8ZB8M)

**출판처·연도:** International Journal of Computer Vision, 2010
**목록의 저자 표기:** Sinha & Pollefeys
**공식 출처:** [https://doi.org/10.1007/s11263-009-0269-2](https://doi.org/10.1007/s11263-009-0269-2)

## 논문 내용 요약

**연구 질문:** Can camera-network calibration and video synchronization be recovered from archived footage when pre-calibration is impossible?

**방법과 평가:** A RANSAC-based method uses silhouette motion to jointly estimate pairwise epipolar geometry and timing; pairwise results are combined for network-wide calibration/synchronization, followed by visual-hull reconstruction. Sub-frame offsets are handled by interpolating silhouettes between frames; several indoor archived networks are tested.

**SASL과의 관계:** Archived-video synchronization and camera-network geometry are relevant to SASL multi-camera analysis, but silhouette-only reconstruction is not a direct validation of SASL stereo point tracking.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://people.inf.ethz.ch/~pomarc/pubs/SinhaIJCV09draft.pdf)

## 탐색 연결

archived video의 silhouette motion에서 camera geometry와 synchronization을 함께 복원한다.

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
