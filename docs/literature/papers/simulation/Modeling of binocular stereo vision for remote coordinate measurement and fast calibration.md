---
색상그룹: "시뮬레이션"
paper_id: "SIM-056"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_doi
year: 2014
venue_year: "Optics and Lasers in Engineering, 2014"
title: "Modeling of binocular stereo vision for remote coordinate measurement and fast calibration"
source_url: "https://www.sciencedirect.com/science/article/abs/pii/S0143816613002376"
summary_access_level: "selected full text"
summary_source_url: "https://www.sciencedirect.com/science/article/abs/pii/S0143816613002376"
summary_source_locator: "ScienceDirect, Abstract/Methods"
summary_coordinate_frames: "physical-world coordinate system 및 X/Y plane 명시; 전체 축 순서·부호 not checked."
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Modeling of binocular stereo vision for remote coordinate measurement and fast calibration

**출판처·연도:** Optics and Lasers in Engineering, 2014
**공식 출처:** [https://www.sciencedirect.com/science/article/abs/pii/S0143816613002376](https://www.sciencedirect.com/science/article/abs/pii/S0143816613002376)

## 논문 내용 요약

**연구 질문:** 공항 원거리 표적의 physical-world coordinates를 stereo workstation으로 어떻게 측정하는가?

**방법과 평가:** 두 workstation 좌표·거리·광축/base-line 각을 사용하는 model 및 calibration; simulation·real data 검증.

**확인된 결과:** 저자는 airport surface surveillance 적용을 설명; 정량값 not checked.

**SASL과의 관계:** 원거리 위치 측정과 관련되나 공항 고정 rig 구조 다름.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.sciencedirect.com/science/article/abs/pii/S0143816613002376) — ScienceDirect, Abstract/Methods

## 탐색 연결

원거리 target 좌표 측정과 빠른 calibration — 직접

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
- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
