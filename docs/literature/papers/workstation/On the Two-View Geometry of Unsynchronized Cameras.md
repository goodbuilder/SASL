---
색상그룹: "워크스테이션"
paper_id: "WS-026"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: 793WPKKH
year: 2017
venue_year: "CVPR, 2017"
title: "On the Two-View Geometry of Unsynchronized Cameras"
author_hint: "Albl et al."
doi: "10.1109/cvpr.2017.593"
source_url: "https://doi.org/10.1109/CVPR.2017.593"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1109/CVPR.2017.593"
summary_source_locator: "https://openaccess.thecvf.com/content_cvpr_2017/html/Albl_On_the_Two-View_CVPR_2017_paper.html"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# On the Two-View Geometry of Unsynchronized Cameras

**Zotero:** [Zotero에서 열기](zotero://select/library/items/793WPKKH)

**출판처·연도:** CVPR, 2017
**목록의 저자 표기:** Albl et al.
**공식 출처:** [https://doi.org/10.1109/CVPR.2017.593](https://doi.org/10.1109/CVPR.2017.593)

## 논문 내용 요약

**연구 질문:** 질문: 비동기 카메라 두 대의 영상에서 시간 이동과 카메라 기하를 동시에 추정할 수 있는가?

**방법과 평가:** 시간 오프셋을 모르는 상태의 기본행렬·호모그래피 추정을 최소 대응집합과 RANSAC에 적합한 방식으로 구성하고 반복 확장법을 제시했다. 합성·실제 데이터로 평가했다.

**확인된 결과:** 초록은 수 초까지의 시간 이동을 찾을 수 있고 광범위한 실제 데이터에서 적용성을 보였다고 보고한다.

**SASL과의 관계:** 비동기 스테레오 기하 정합은 SASL 영상 삼각측량과 주제상 관련되나 SASL 좌표계·실시간 성능에 대한 증거는 아니다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1109/CVPR.2017.593) — https://openaccess.thecvf.com/content_cvpr_2017/html/Albl_On_the_Two-View_CVPR_2017_paper.html

## 탐색 연결

unknown temporal shift를 포함한 two-view fundamental matrix/homography 추정.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
