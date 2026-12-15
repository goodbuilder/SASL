---
색상그룹: "시뮬레이션"
paper_id: "SIM-051"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: matched
zotero_item_key: WLZ83MCV
year: 2022
venue_year: "Journal of Sensors, 2022"
title: "Camera Calibration for Long-Distance Photogrammetry Using Unmanned Aerial Vehicles"
doi: "10.1155/2022/8573315"
source_url: "https://doi.org/10.1155/2022/8573315"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.1155/2022/8573315"
summary_source_locator: "Wiley, Methods/Experiments"
summary_coordinate_frames: "world, camera, camera-physical, image-pixel coordinate systems 명시; 변환축·부호 not checked."
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Camera Calibration for Long-Distance Photogrammetry Using Unmanned Aerial Vehicles

**Zotero:** [Zotero에서 열기](zotero://select/library/items/WLZ83MCV)

**출판처·연도:** Journal of Sensors, 2022
**공식 출처:** [https://doi.org/10.1155/2022/8573315](https://doi.org/10.1155/2022/8573315)

## 논문 내용 요약

**연구 질문:** 500–1000m 장거리 photogrammetry용 telephoto stereo camera를 어떻게 보정하는가?

**방법과 평가:** 저왜곡 telephoto pinhole model, 다섯 camera-lens 조합 및 거리표식 재구성 시험.

**확인된 결과:** 저자 페이지는 calibration experiment를 설명; 정량 결과 not checked.

**SASL과의 관계:** 장거리 camera calibration에 직접 관련되나 SASL baseline·거리 별 검증 필요.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.1155/2022/8573315) — Wiley, Methods/Experiments

## 탐색 연결

500–1000 m 관측거리의 camera calibration과 RTK 비교 — 직접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Cross-track - Candidate error pathways|Cross-track — Error pathways to compare (unranked)]]
- [[Simulation - Calibration and geometry|Simulation — Calibration and geometry]]
- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
