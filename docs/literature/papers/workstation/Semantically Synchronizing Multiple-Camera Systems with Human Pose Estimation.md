---
색상그룹: "워크스테이션"
paper_id: "WS-040"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2021
venue_year: "Sensors, 2021"
title: "Semantically Synchronizing Multiple-Camera Systems with Human Pose Estimation"
doi: "10.3390/s21072464"
source_url: "https://doi.org/10.3390/s21072464"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s21072464"
summary_source_locator: "https://www.mdpi.com/1424-8220/21/7/2464"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Semantically Synchronizing Multiple-Camera Systems with Human Pose Estimation

**출판처·연도:** Sensors, 2021
**공식 출처:** [https://doi.org/10.3390/s21072464](https://doi.org/10.3390/s21072464)

## 논문 내용 요약

**연구 질문:** 질문: 사람 포즈 추정치를 활용해 단일·다중 인물이 보이는 카메라 네트워크를 동기화할 수 있는가?

**방법과 평가:** 2D 인체 포즈를 대응 특징으로 이용하고 2-view 이후 multi-view 단계로 확장해 계산량을 줄인다. 여러 실제 데이터셋과 ablation을 평가했다.

**확인된 결과:** MDPI 본문은 포즈 예측 품질이 나쁜 경우에도 개선된 에너지 함수가 견고했다고 보고한다.

**SASL과의 관계:** 사람 자세 기반 시간 정렬은 SASL 영상 정합과 개념상 관련되지만 노출시각이나 영상 기반 거리값을 직접 보정하지 않는다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s21072464) — https://www.mdpi.com/1424-8220/21/7/2464

## 탐색 연결

pose·epipolar cost로 multi-camera sub-frame alignment — 직접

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
