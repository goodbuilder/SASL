---
색상그룹: "워크스테이션"
paper_id: "WS-045"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2013
venue_year: "Sensors, 2013"
title: "Frame Synchronization of High-Speed Vision Sensors with Respect to Temporally Encoded Illumination in Highly Dynamic Environments"
doi: "10.3390/s130404102"
source_url: "https://doi.org/10.3390/s130404102"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s130404102"
summary_source_locator: "https://www.mdpi.com/1424-8220/13/4/4102/pdf?version=1403325827"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Frame Synchronization of High-Speed Vision Sensors with Respect to Temporally Encoded Illumination in Highly Dynamic Environments

**출판처·연도:** Sensors, 2013
**공식 출처:** [https://doi.org/10.3390/s130404102](https://doi.org/10.3390/s130404102)

## 논문 내용 요약

**연구 질문:** 질문: 고속 비전 프레임에 시간 부호를 담은 조명을 이용해 동적 장면에서 프레임 시각을 확정할 수 있는가?

**방법과 평가:** Manchester 방식으로 변조한 LED 참조 신호를 영상 프레임에 기록하고 정규화한 패턴으로 프레임 인덱스를 산출한다.

**확인된 결과:** 출판사 자료는 1000 Hz 비전 센서를 500 Hz 조명과 잠금해 약 24 μs 지터를 얻었다고 보고한다.

**SASL과의 관계:** 외부 조명 기준으로 프레임 시각을 검증하는 방식은 SASL 기록 검증에 참고될 수 있으나 카메라 노출·장착 조건이 다르다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s130404102) — https://www.mdpi.com/1424-8220/13/4/4102/pdf?version=1403325827

## 탐색 연결

temporally encoded illumination으로 고속 frame timing — 직접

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
