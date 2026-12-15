---
색상그룹: "시뮬레이션"
paper_id: "SIM-066"
type: literature-paper-node
track: "Simulation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2026
venue_year: "Journal of Sensors, 2026"
title: "Long-Range Depth Estimation Using Learning-Based Hybrid Distortion Model for CCTV Cameras"
source_url: "https://onlinelibrary.wiley.com/doi/10.1155/js/9911829"
summary_access_level: "publisher abstract"
summary_source_url: "https://onlinelibrary.wiley.com/doi/10.1155/js/9911829"
summary_source_locator: "Wiley, Abstract/highlights"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - simulation
  - discovery-candidate
  - direct
---
# Long-Range Depth Estimation Using Learning-Based Hybrid Distortion Model for CCTV Cameras

**출판처·연도:** Journal of Sensors, 2026
**공식 출처:** [https://onlinelibrary.wiley.com/doi/10.1155/js/9911829](https://onlinelibrary.wiley.com/doi/10.1155/js/9911829)

## 논문 내용 요약

**연구 질문:** CCTV 장거리 stereo depth에서 렌즈 왜곡 모델의 한계를 어떻게 줄이는가?

**방법과 평가:** 해석 가능한 distortion model과 learned residual을 결합; 순수 NN 보정 안정성과 비교.

**확인된 결과:** Wiley 요약은 유사 hardware에서 최대 5km depth estimation을 주장; 조건 범위 주의.

**SASL과의 관계:** long-range calibration 주제는 관련되나 5km 성능은 별도 조건.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://onlinelibrary.wiley.com/doi/10.1155/js/9911829) — Wiley, Abstract/highlights

## 탐색 연결

telephoto CCTV의 장거리 depth와 distortion 모델 — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 좌표·측정 비교 시 확인

원문의 coordinate frame, axis order, unit, sign convention, calibration-time truth와 runtime input을 확인하기 전에는 SASL의 좌표 필드와 동일하다고 가정하지 않는다. SASL 기준은 stereo-center optical RDF `[right, down, forward]` m, PX4 local NED `[north, east, down]` m, public FRD+range `[forward, right, down, range]`다.

## 연결 목록

- [[Simulation - discovery 70|문헌 목록]]




## 주제 관계

- [[Simulation - Long-range and UAV stereo|Simulation — Long-range and UAV stereo]]
