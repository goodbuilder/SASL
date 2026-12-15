---
색상그룹: "워크스테이션"
paper_id: "WS-010"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: matched
zotero_item_key: VX349XT2
year: 2017
venue_year: "Computer Vision and Image Understanding, 2017"
title: "Self-Calibration of Omnidirectional Multi-Cameras Including Synchronization and Rolling Shutter"
author_hint: "Nguyen & Lhuillier"
doi: "10.1016/j.cviu.2017.08.010"
source_url: "https://doi.org/10.1016/j.cviu.2017.08.010"
summary_access_level: "publisher abstract and selected full text"
summary_source_url: "https://www.sciencedirect.com/science/article/pii/S1077314217301492"
summary_source_locator: "https://www.sciencedirect.com/science/article/pii/S1077314217301492"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Self-Calibration of Omnidirectional Multi-Cameras Including Synchronization and Rolling Shutter

**Zotero:** [Zotero에서 열기](zotero://select/library/items/VX349XT2)

**출판처·연도:** Computer Vision and Image Understanding, 2017
**목록의 저자 표기:** Nguyen & Lhuillier
**공식 출처:** [https://doi.org/10.1016/j.cviu.2017.08.010](https://doi.org/10.1016/j.cviu.2017.08.010)

## 논문 내용 요약

**연구 질문:** Can an omnidirectional multi-camera rig be self-calibrated without a target while jointly accounting for inter-camera offsets and rolling shutter?

**방법과 평가:** Initialize camera intrinsics and rig layout using shared settings and roughly equiangular placement; estimate frame-level time offsets from monocular-SfM angular velocities; refine intrinsics/extrinsics with multi-camera SfM and bundle adjustment that also estimates sub-frame offsets and line delay. Tested on helmet-mounted cameras over long trajectories.

**확인된 결과:** The publisher abstract reports comparison against ground truth on helmet videos, but no numerical error is given in the abstract.

**SASL과의 관계:** Joint camera geometry, synchronization and rolling-shutter estimation is relevant to SASL camera calibration. The consumer 360° helmet rig differs from a fixed SASL stereo system.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.sciencedirect.com/science/article/pii/S1077314217301492)

## 탐색 연결

360° camera의 time offset, line delay, pose와 intrinsic parameter를 함께 추정한다.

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
