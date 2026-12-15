---
색상그룹: "시뮬레이션"
paper_id: "SIM-041"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2010
venue_year: "ISPRS Journal of Photogrammetry and Remote Sensing, 2010"
title: "An integrated bundle adjustment approach to range camera geometric self-calibration"
source_url: "https://www.sciencedirect.com/science/article/pii/S0924271610000353"
summary_access_level: "publisher abstract"
summary_source_url: "https://www.sciencedirect.com/science/article/pii/S0924271610000353"
summary_source_locator: "ScienceDirect, Abstract"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# An integrated bundle adjustment approach to range camera geometric self-calibration

**출판처·연도:** ISPRS Journal of Photogrammetry and Remote Sensing, 2010
**공식 출처:** [https://www.sciencedirect.com/science/article/pii/S0924271610000353](https://www.sciencedirect.com/science/article/pii/S0924271610000353)

## 논문 내용 요약

**연구 질문:** range camera geometry와 rangefinder systematic errors를 동시에 self-calibrate할 수 있는가?

**방법과 평가:** signalized targets를 free-network bundle adjustment에 넣고 camera/range systematic parameters 동시 추정; 두 SwissRanger 모델로 실험.

**확인된 결과:** systematic error removal과 독립 accuracy assessment로 효과를 입증.

**SASL과의 관계:** joint sensor calibration 개념은 참고되나 range camera와 stereo 상이.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://www.sciencedirect.com/science/article/pii/S0924271610000353) — ScienceDirect, Abstract

## 탐색 연결

in-situ extrinsic calibration과 gauge-length 검증 — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Measurement uncertainty and validation|Simulation — Measurement uncertainty and validation]]
