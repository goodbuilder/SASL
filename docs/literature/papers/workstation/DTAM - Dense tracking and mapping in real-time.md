---
색상그룹: "참고문헌보강"
paper_id: "WS-136"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2011
venue_year: "2011 International conference on computer vision, 2011"
title: "DTAM: Dense tracking and mapping in real-time"
author_hint: "Newcombe RA; Lovegrove SJ; Davison AJ"
doi: "10.1109/iccv.2011.6126513"
source_url: "https://doi.org/10.1109/ICCV.2011.6126513"
citation_sources:
  - "WS-101 refs 30"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/abstract/document/6126513"
summary_source_locator: "https://ieeexplore.ieee.org/abstract/document/6126513"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# DTAM: Dense tracking and mapping in real-time

**인용 서지:** Newcombe RA; Lovegrove SJ; Davison AJ. *2011 International conference on computer vision*, 2011.

## 논문 내용 요약

**연구 질문:** 단일 RGB 카메라로 dense 장면 모델을 구성하고 그 모델을 사용해 실시간으로 카메라 추적과 3D 재구성을 할 수 있는가?

**방법과 평가:** 특징 추출 대신 모든 픽셀을 쓰고 선택된 keyframe의 textured depth map을 전역 공간 정규화 에너지로 최적화한다. 전체 dense 모델과 영상 정합으로 6DoF 카메라 운동을 추정하고 GPU 병렬화를 사용한다.

**확인된 결과:** IEEE 초록은 급격한 카메라 운동에서 feature 기반 최신 방법보다 추적이 우수하며 실시간 AR 상호작용에 dense 모델이 유용하다고 보고한다.

**SASL과의 관계:** Dense 단안 추적은 SASL 영상 알고리즘과 방법론적으로 인접하지만 고정 장면·RGB 카메라 가정 및 metric scale 검증은 SASL 조건과 다를 수 있다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/abstract/document/6126513)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 30

## 서지 링크

- [10.1109/iccv.2011.6126513](https://doi.org/10.1109/iccv.2011.6126513)

## 검토 범위

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

