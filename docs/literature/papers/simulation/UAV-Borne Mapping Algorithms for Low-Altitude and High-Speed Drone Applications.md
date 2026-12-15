---
색상그룹: "시뮬레이션"
paper_id: "SIM-059"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2024
venue_year: "Sensors, 2024"
title: "UAV-Borne Mapping Algorithms for Low-Altitude and High-Speed Drone Applications"
doi: "10.3390/s24072204"
source_url: "https://doi.org/10.3390/s24072204"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s24072204"
summary_source_locator: "MDPI, Abstract/Results"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - adjacent
---
# UAV-Borne Mapping Algorithms for Low-Altitude and High-Speed Drone Applications

**출판처·연도:** Sensors, 2024
**공식 출처:** [https://doi.org/10.3390/s24072204](https://doi.org/10.3390/s24072204)

## 논문 내용 요약

**연구 질문:** low-altitude/high-speed UAV mapping에서 algorithm별 성능 trade-off는 무엇인가?

**방법과 평가:** mapping algorithms를 geometric point-cloud quality와 processing/application constraints로 비교.

**확인된 결과:** 결과는 compute와 map density/accuracy 간 trade-off로 적용별 선택이 필요하다고 보고.

**SASL과의 관계:** SASL UAV mapping 성능 비교에 관련, flight envelope-specific.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s24072204) — MDPI, Abstract/Results

## 탐색 연결

UAV 이동 조건에서 stereo reconstruction과 mapping 비교 — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
