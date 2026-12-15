---
색상그룹: "시뮬레이션"
paper_id: "SIM-062"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2023
venue_year: "Remote Sensing, 2023"
title: "Vision-Aided Localization and Mapping in Forested Environments Using Stereo Images"
doi: "10.3390/rs23167043"
source_url: "https://doi.org/10.3390/rs23167043"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/rs23167043"
summary_source_locator: "MDPI/PMC, Abstract/Experiments"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - adjacent
---
# Vision-Aided Localization and Mapping in Forested Environments Using Stereo Images

**출판처·연도:** Remote Sensing, 2023
**공식 출처:** [https://doi.org/10.3390/rs23167043](https://doi.org/10.3390/rs23167043)

## 논문 내용 요약

**연구 질문:** 산림에서 stereo VO·tree detection·GNSS를 결합해 정확한 stem map을 만들 수 있는가?

**방법과 평가:** 1115m forest route에서 low-cost stereo motion, tree detection, GNSS integration 시험.

**확인된 결과:** stem map 정확도가 consumer GNSS 단독보다 2배 높다고 보고.

**SASL과의 관계:** forest mapping/localization에 관련되나 SASL 비행 환경과 다름.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/rs23167043) — MDPI/PMC, Abstract/Experiments

## 탐색 연결

저질감 outdoor 환경의 stereo localization — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
