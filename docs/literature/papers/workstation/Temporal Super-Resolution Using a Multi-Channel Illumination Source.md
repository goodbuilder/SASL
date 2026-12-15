---
색상그룹: "워크스테이션"
paper_id: "WS-048"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2024
venue_year: "Sensors, 2024"
title: "Temporal Super-Resolution Using a Multi-Channel Illumination Source"
doi: "10.3390/s24030857"
source_url: "https://doi.org/10.3390/s24030857"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s24030857"
summary_source_locator: "https://www.mdpi.com/1424-8220/24/3/857"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Temporal Super-Resolution Using a Multi-Channel Illumination Source

**출판처·연도:** Sensors, 2024
**공식 출처:** [https://doi.org/10.3390/s24030857](https://doi.org/10.3390/s24030857)

## 논문 내용 요약

**연구 질문:** 질문: 다중 채널 조명 신호를 이용해 보통 프레임률 카메라의 시간 해상도를 높일 수 있는가?

**방법과 평가:** 서로 다른 시간 패턴의 다중 조명을 카메라 프레임과 결합해 고속 움직임을 복원하고 초해상도·조명 세기 조건을 실험했다.

**확인된 결과:** MDPI 본문은 채널 수·조명 조건이 시간 복원 품질에 영향을 준다고 보고한다. 구체적인 최대 해상도 수치는 여기서 확정하지 않았다.

**SASL과의 관계:** 시간 해상도 확장은 SASL 영상 기록 관심사와 연결되지만 발광 코딩 재구성은 일반 영상 타임스탬프 교정과 다른 방법이다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s24030857) — https://www.mdpi.com/1424-8220/24/3/857

## 탐색 연결

여러 LED 채널의 exposure code로 temporal sampling 확장 — 인접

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
