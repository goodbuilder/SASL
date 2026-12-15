---
색상그룹: "워크스테이션"
paper_id: "WS-049"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "Springer publisher abstract checked; full paper method/results sections were not verified in this review."
review_stage: abstract
zotero_match_status: no_doi
year: 2018
venue_year: "ECCV, 2018"
title: "Realtime Time Synchronized Event-Based Stereo"
source_url: "https://openaccess.thecvf.com/content_ECCV_2018/papers/Alex_Zhu_Realtime_Time_Synchronized_ECCV_2018_paper.pdf"
summary_access_level: "official publisher abstract"
summary_source_url: "https://link.springer.com/chapter/10.1007/978-3-030-01231-1_27"
summary_source_locator: "https://link.springer.com/chapter/10.1007/978-3-030-01231-1_27"
summary_coordinate_frames: "The paper describes event records with pixel coordinates (x,y), timestamp t, and polarity p, and disparity volumes; a named world-frame convention is not stated in the abstract."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Realtime Time Synchronized Event-Based Stereo

**출판처·연도:** ECCV, 2018
**공식 출처:** [https://openaccess.thecvf.com/content_ECCV_2018/papers/Alex_Zhu_Realtime_Time_Synchronized_ECCV_2018_paper.pdf](https://openaccess.thecvf.com/content_ECCV_2018/papers/Alex_Zhu_Realtime_Time_Synchronized_ECCV_2018_paper.pdf)

## 논문 내용 요약

**연구 질문:** Can moving event cameras produce stereo depth without the motion blur that arises when asynchronous events from different positions are compared directly?

**방법과 평가:** Uses camera velocity and disparity hypotheses to warp event positions to a common time, forms synchronized event disparity volumes, and scores matching by similarity while penalizing blur. Evaluated on the Multi Vehicle Stereo Event Camera dataset.

**확인된 결과:** The proceedings abstract reports better performance than more computationally expensive smoothing-based event-stereo methods on the cited dataset.

**SASL과의 관계:** Asynchronous event-stereo timing and depth are relevant to understanding the effect of temporal offsets in stereo measurement, but SASL uses frame cameras and its own calibration contracts.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://link.springer.com/chapter/10.1007/978-3-030-01231-1_27)

## 탐색 연결

event stereo의 실시간 시간축 정렬 — 인접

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
