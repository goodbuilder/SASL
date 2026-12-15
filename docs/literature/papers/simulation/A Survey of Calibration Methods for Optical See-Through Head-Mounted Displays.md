---
색상그룹: "시뮬레이션"
paper_id: "SIM-096"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_doi
year: 2017
venue_year: "IEEE, 2017"
title: "A Survey of Calibration Methods for Optical See-Through Head-Mounted Displays"
source_url: "https://ieeexplore.ieee.org/ielx7/2945/8423330/08052554.pdf"
summary_access_level: "selected full text"
summary_source_url: "https://ieeexplore.ieee.org/ielx7/2945/8423330/08052554.pdf"
summary_source_locator: "IEEE PDF, Abstract/Sections"
summary_coordinate_frames: "eye position을 external/embedded 6-DOF tracking-system coordinate frame에서 정의."
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - adjacent
---
# A Survey of Calibration Methods for Optical See-Through Head-Mounted Displays

**출판처·연도:** IEEE, 2017
**공식 출처:** [https://ieeexplore.ieee.org/ielx7/2945/8423330/08052554.pdf](https://ieeexplore.ieee.org/ielx7/2945/8423330/08052554.pdf)

## 논문 내용 요약

**연구 질문:** optical see-through HMD calibration 방법·요건·평가는 어떻게 분류되는가?

**방법과 평가:** 수동·자동 calibration 및 evaluation metrics를 survey.

**확인된 결과:** 종합 обзор과 future research gaps; 단일 성능 결론 없음.

**SASL과의 관계:** coordinate alignment 개념만 간접 참고; HMD eye calibration은 다른 문제.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://ieeexplore.ieee.org/ielx7/2945/8423330/08052554.pdf) — IEEE PDF, Abstract/Sections

## 탐색 연결

stereo calibration 평가 지표의 인접 사례 — 인접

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
