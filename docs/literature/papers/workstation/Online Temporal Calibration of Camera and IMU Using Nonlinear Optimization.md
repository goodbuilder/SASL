---
색상그룹: "워크스테이션"
paper_id: "WS-019"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: matched
zotero_item_key: N9S97RM4
year: 2018
venue_year: "ICPR, 2018"
title: "Online Temporal Calibration of Camera and IMU Using Nonlinear Optimization"
author_hint: "Liu et al."
doi: "10.1109/icpr.2018.8546297"
source_url: "https://doi.org/10.1109/ICPR.2018.8546297"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.1109/ICPR.2018.8546297"
summary_source_locator: "https://ieeexplore.ieee.org/document/8546297/"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Online Temporal Calibration of Camera and IMU Using Nonlinear Optimization

**Zotero:** [Zotero에서 열기](zotero://select/library/items/N9S97RM4)

**출판처·연도:** ICPR, 2018
**목록의 저자 표기:** Liu et al.
**공식 출처:** [https://doi.org/10.1109/ICPR.2018.8546297](https://doi.org/10.1109/ICPR.2018.8546297)

## 논문 내용 요약

**연구 질문:** 질문: 저가 Android 카메라와 IMU의 시간 지연을 온라인에서 빠르게 정밀 추정할 수 있는가?

**방법과 평가:** 슬라이딩 윈도우 비선형 최적화에서 IMU 사전적분 항에 시간지연 항을 넣었다. 기존 시스템과 실험 비교를 수행했다.

**확인된 결과:** 초록은 기준값에 더 가까운 추정, 더 빠른 수렴, 급회전·급정지 시 VIO 강건성 향상을 보고한다.

**SASL과의 관계:** 저가 카메라-IMU 동기 보정은 SASL 저비용 센서 조합에 개념상 관련되지만 동일한 하드웨어나 항법 상황의 검증은 아니다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.1109/ICPR.2018.8546297) — https://ieeexplore.ieee.org/document/8546297/

## 탐색 연결

sliding-window nonlinear optimization으로 low-cost camera/IMU timestamp delay를 추정한다.

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
