---
색상그룹: "시뮬레이션"
paper_id: "SIM-049"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2022
venue_year: "Sensors, 2022"
title: "Influence of Pitch Angle Errors in 3D Scene Reconstruction Based on U-V Disparity: A Sensitivity Study"
doi: "10.3390/s22010079"
source_url: "https://doi.org/10.3390/s22010079"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s22010079"
summary_source_locator: "MDPI, Abstract/Results"
summary_coordinate_frames: "world-reference system 대비 stereo pitch angle과 reconstructed planes 명시; axis order/sign not checked."
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Influence of Pitch Angle Errors in 3D Scene Reconstruction Based on U-V Disparity: A Sensitivity Study

**출판처·연도:** Sensors, 2022
**공식 출처:** [https://doi.org/10.3390/s22010079](https://doi.org/10.3390/s22010079)

## 논문 내용 요약

**연구 질문:** pitch error가 U-V disparity 기반 3D plane reconstruction에 미치는 영향은 얼마인가?

**방법과 평가:** world-reference 대비 pitch error별 planes를 이상 조건과 해석적으로 비교.

**확인된 결과:** plane deviation은 pitch error 이하, 최대 편차 발생 확률이 높다고 보고.

**SASL과의 관계:** attitude sensitivity 테스트에 직접 참고; 구현 frame으로 재현 필요.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s22010079) — MDPI, Abstract/Results

## 탐색 연결

자세 오차 민감도와 disparity 기반 재구성 — 직접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
