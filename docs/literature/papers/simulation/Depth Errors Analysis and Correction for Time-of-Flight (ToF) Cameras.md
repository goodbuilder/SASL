---
색상그룹: "시뮬레이션"
paper_id: "SIM-094"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2017
venue_year: "Sensors, 2017"
title: "Depth Errors Analysis and Correction for Time-of-Flight (ToF) Cameras"
doi: "10.3390/s17010092"
source_url: "https://doi.org/10.3390/s17010092"
summary_access_level: "publisher abstract"
summary_source_url: "https://doi.org/10.3390/s17010092"
summary_source_locator: "PMC/MDPI, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - adjacent
---
# Depth Errors Analysis and Correction for Time-of-Flight (ToF) Cameras

**출판처·연도:** Sensors, 2017
**공식 출처:** [https://doi.org/10.3390/s17010092](https://doi.org/10.3390/s17010092)

## 논문 내용 요약

**연구 질문:** ToF camera depth error가 material, color, distance, illumination에 따라 어떻게 바뀌는가?

**방법과 평가:** 외부 환경요인별 ToF depth error 분석 및 correction 접근을 평가.

**확인된 결과:** 요인 영향을 분석한다고 보고; 정량 결과 not checked.

**SASL과의 관계:** 오차시험 설계에 간접 참고되나 ToF physics와 passive stereo는 다름.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://doi.org/10.3390/s17010092) — PMC/MDPI, Abstract

## 탐색 연결

stereo와 다른 depth modality에서 error correction 평가 — 인접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Error correction and observation fusion|Simulation — Error correction and observation fusion]]
- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
