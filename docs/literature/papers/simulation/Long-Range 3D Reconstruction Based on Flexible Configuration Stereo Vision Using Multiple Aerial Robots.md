---
색상그룹: "시뮬레이션"
paper_id: "SIM-057"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2024
venue_year: "Remote Sensing, 2024"
title: "Long-Range 3D Reconstruction Based on Flexible Configuration Stereo Vision Using Multiple Aerial Robots"
doi: "10.3390/rs16020234"
source_url: "https://doi.org/10.3390/rs16020234"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.3390/rs16020234"
summary_source_locator: "MDPI, Abstract"
summary_coordinate_frames: "각 UAV의 T265 자체 localization origin 기준 자세 언급; UAV 간 공통 프레임 변환 not checked."
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Long-Range 3D Reconstruction Based on Flexible Configuration Stereo Vision Using Multiple Aerial Robots

**출판처·연도:** Remote Sensing, 2024
**공식 출처:** [https://doi.org/10.3390/rs16020234](https://doi.org/10.3390/rs16020234)

## 논문 내용 요약

**연구 질문:** multiple aerial robots의 flexible wide-baseline stereo로 장거리 3D reconstruction이 가능한가?

**방법과 평가:** 비평행 stereo와 가변 baseline을 복수 UAV에 적용해 movement-efficient mapping을 제안.

**확인된 결과:** abstract는 빠른 장거리 reconstruction을 목표로 설명; 수치 결과 not checked.

**SASL과의 관계:** multi-UAV geometry 참고지만 단일 onboard stereo와 시스템 구성이 다름.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.3390/rs16020234) — MDPI, Abstract

## 탐색 연결

가변 baseline·다중 aerial robot의 장거리 stereo — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
