---
색상그룹: "시뮬레이션"
paper_id: "SIM-040"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2024
venue_year: "Experimental Mechanics, 2024"
title: "Stereo-DIC Challenge 1.0 – Rigid Body Motion of a Complex Shape"
doi: "10.1007/s11340-024-01077-7"
source_url: "https://doi.org/10.1007/s11340-024-01077-7"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.1007/s11340-024-01077-7"
summary_source_locator: "Springer/Aalto, Abstract/benchmark"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - adjacent
---
# Stereo-DIC Challenge 1.0 – Rigid Body Motion of a Complex Shape

**출판처·연도:** Experimental Mechanics, 2024
**공식 출처:** [https://doi.org/10.1007/s11340-024-01077-7](https://doi.org/10.1007/s11340-024-01077-7)

## 논문 내용 요약

**연구 질문:** complex-shape rigid motion에서 stereo-DIC 코드들을 어떻게 공통 비교할 것인가?

**방법과 평가:** 통제된 3D experiment, multiple calibration targets, laser-scan reference를 갖춘 challenge dataset.

**확인된 결과:** 여러 구현 비교 자료를 제공; 단일 최적법 결론 not checked.

**SASL과의 관계:** SASL measurement validation 설계에 참고; DIC pipeline은 다름.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.1007/s11340-024-01077-7) — Springer/Aalto, Abstract/benchmark

## 탐색 연결

stereo-DIC 3D 재구성과 calibration uncertainty 평가 — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
