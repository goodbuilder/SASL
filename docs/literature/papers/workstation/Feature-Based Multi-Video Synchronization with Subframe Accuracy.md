---
색상그룹: "워크스테이션"
paper_id: "WS-025"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: CN8YMBY8
year: 2012
venue_year: "DAGM/GCPR, 2012"
title: "Feature-Based Multi-Video Synchronization with Subframe Accuracy"
author_hint: "Elhayek et al."
doi: "10.1007/978-3-642-32717-9_27"
source_url: "https://doi.org/10.1007/978-3-642-32717-9_27"
summary_access_level: "author institutional abstract"
summary_source_url: "https://research.lancaster-university.uk/en/publications/feature-based-multi-video-synchronization-with-subframe-accuracy/"
summary_source_locator: "https://research.lancaster-university.uk/en/publications/feature-based-multi-video-synchronization-with-subframe-accuracy/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Feature-Based Multi-Video Synchronization with Subframe Accuracy

**Zotero:** [Zotero에서 열기](zotero://select/library/items/CN8YMBY8)

**출판처·연도:** DAGM/GCPR, 2012
**목록의 저자 표기:** Elhayek et al.
**공식 출처:** [https://doi.org/10.1007/978-3-642-32717-9_27](https://doi.org/10.1007/978-3-642-32717-9_27)

## 논문 내용 요약

**연구 질문:** Can multiple videos of a complex dynamic scene be synchronized to sub-frame accuracy without tracking a particular object?

**방법과 평가:** General image features are converted into trajectories; filtering and matching identify inlier trajectory pairs from candidate correspondences. A stable RANSAC-based optimizer finds globally consistent timing parameters and selects an informative subset of video pairs. Two- and multi-camera experiments are reported.

**확인된 결과:** The publication is titled for sub-frame accuracy and reports experiments demonstrating synchronization performance; the abstract gives no numeric error.

**SASL과의 관계:** Post-hoc multivideo timing alignment may help compare SASL camera streams, but it does not measure exposure time or hardware-clock accuracy directly.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://research.lancaster-university.uk/en/publications/feature-based-multi-video-synchronization-with-subframe-accuracy/)

## 탐색 연결

feature trajectory와 RANSAC으로 여러 비디오의 subframe alignment를 구한다.

## 검토 상태

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
