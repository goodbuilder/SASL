---
색상그룹: "시뮬레이션"
paper_id: "SIM-018"
type: literature-paper-node
track: "Simulation"
list_status: "core-paper"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: matched
zotero_item_key: 7WTX37DV
year: 2000
venue_year: "Machine Vision and Applications, 2000"
title: "A Compact Algorithm for Rectification of Stereo Pairs"
author_hint: "Fusiello et al."
doi: "10.1007/s001380050003"
source_url: "https://doi.org/10.1007/s001380050003"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.1007/s001380050003"
summary_source_locator: "author manuscript PDF, Abstract/algorithm"
summary_coordinate_frames: "rectified image plane에서 대응 epipolar lines를 통상 horizontal image axis에 평행화; 3D world-frame contract not checked."
tags:
  - literature-paper
  - simulation
  - core-paper
  - adjacent
---
# A Compact Algorithm for Rectification of Stereo Pairs

**Zotero:** [Zotero에서 열기](zotero://select/library/items/7WTX37DV)

**출판처·연도:** Machine Vision and Applications, 2000
**목록의 저자 표기:** Fusiello et al.
**공식 출처:** [https://doi.org/10.1007/s001380050003](https://doi.org/10.1007/s001380050003)

## 논문 내용 요약

**연구 질문:** 제약 없는 stereo rig를 간결히 rectification할 수 있는가?

**방법과 평가:** 두 projection matrices로 rectifying cameras/homographies 계산해 conjugate epipolar lines를 한 이미지 축에 평행화.

**확인된 결과:** 대응점 검색을 한 축 방향으로 단순화한다고 설명.

**SASL과의 관계:** SASL stereo matching 전처리에 직접 관련; disparity 부호·축순서는 별도 계약 필요.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.1007/s001380050003) — author manuscript PDF, Abstract/algorithm

## 탐색 연결

임의 stereo rig의 rectification과 rectified image 기반 reconstruction 비교.

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - 30 papers|문헌 목록]]




## 주제 관계

- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Matching and disparity uncertainty|Simulation — Matching and disparity uncertainty]]
