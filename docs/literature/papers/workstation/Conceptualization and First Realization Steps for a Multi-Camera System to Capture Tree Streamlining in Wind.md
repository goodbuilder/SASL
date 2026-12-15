---
색상그룹: "워크스테이션"
paper_id: "WS-052"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2024
venue_year: "Forests, 2024"
title: "Conceptualization and First Realization Steps for a Multi-Camera System to Capture Tree Streamlining in Wind"
doi: "10.3390/f15111846"
source_url: "https://doi.org/10.3390/f15111846"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/f15111846"
summary_source_locator: "https://www.mdpi.com/1999-4907/15/11/1846"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Conceptualization and First Realization Steps for a Multi-Camera System to Capture Tree Streamlining in Wind

**출판처·연도:** Forests, 2024
**공식 출처:** [https://doi.org/10.3390/f15111846](https://doi.org/10.3390/f15111846)

## 논문 내용 요약

**연구 질문:** 질문: 바람에 의한 수목 변형을 자동 3D 모델로 포착하기 위한 다중카메라 시스템을 설계할 수 있는가?

**방법과 평가:** 다중카메라 배치와 영상처리 파이프라인을 개념화하고 촬영 영상에서 나무 줄기 3D 모델을 만드는 절차를 제시한다.

**확인된 결과:** MDPI 본문은 카메라 내부·외부 파라미터가 3D 삼각측량에 필요하다고 명시한다. 제목의 단계적 실현은 구축 개념이지 SASL 성능 결과가 아니다.

**SASL과의 관계:** 다중카메라 보정·3D 재구성은 SASL 계측과 주제상 인접하지만 산림 수목 변형 응용과 SASL 측정 검증은 별개다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/f15111846) — https://www.mdpi.com/1999-4907/15/11/1846

## 탐색 연결

PTP 동기화 카메라 배열과 exposure skew의 공간 오차 — 직접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
