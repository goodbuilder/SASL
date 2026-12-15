---
색상그룹: "워크스테이션"
paper_id: "WS-029"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: 2KDVACBG
year: 2019
venue_year: "ICCP, 2019"
title: "Wireless Software Synchronization of Multiple Distributed Cameras"
author_hint: "Ansari et al."
doi: "10.1109/iccphot.2019.8747340"
source_url: "https://doi.org/10.1109/ICCPHOT.2019.8747340"
summary_access_level: "author repository abstract and code"
summary_source_url: "https://arxiv.org/abs/1812.09366"
summary_source_locator: "https://arxiv.org/abs/1812.09366"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Wireless Software Synchronization of Multiple Distributed Cameras

**Zotero:** [Zotero에서 열기](zotero://select/library/items/2KDVACBG)

**출판처·연도:** ICCP, 2019
**목록의 저자 표기:** Ansari et al.
**공식 출처:** [https://doi.org/10.1109/ICCPHOT.2019.8747340](https://doi.org/10.1109/ICCPHOT.2019.8747340)

## 논문 내용 요약

**연구 질문:** Can distributed smartphone cameras synchronize capture before recording over Wi-Fi without special synchronization hardware or image-content matching?

**방법과 평가:** A leader estimates client clock offsets from network-delay measurements; after clock alignment, it estimates frame-timestamp phase and shifts streams into alignment. Tested with an LED timing array and dynamic-scene stereo/stitching demonstrations.

**확인된 결과:** Authors report less than 250 μs timing error on unmodified commodity hardware and qualitative improvements in multi-view stereo and dynamic-scene stitching.

**SASL과의 관계:** Software pre-capture synchronization is relevant to SASL multi-camera recording, but the Wi-Fi smartphone timing pipeline differs from SASL camera/host acquisition.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://arxiv.org/abs/1812.09366)

## 탐색 연결

Wi-Fi network delay로 device clock을 맞춘 뒤 camera timestamp phase를 정렬한다.

## 검토 상태

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
