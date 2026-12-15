---
색상그룹: "참고문헌보강"
paper_id: "WS-157"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2022
venue_year: "IEEE Trans Rob., 2022"
title: "GVINS: tightly coupled GNSS-visual-inertial fusion for smooth and consistent state estimation"
author_hint: "Cao S; Lu X; Shen S"
doi: "10.1109/tro.2021.3133730"
source_url: "https://doi.org/10.1109/TRO.2021.3133730"
citation_sources:
  - "WS-101 refs 52"
summary_access_level: "author institutional repository full text"
summary_source_url: "https://repository.hkust.edu.hk/ir/bitstream/1783.1-115906/1/039430_1.pdf"
summary_source_locator: "https://repository.hkust.edu.hk/ir/bitstream/1783.1-115906/1/039430_1.pdf"
summary_coordinate_frames: "저자 저장소는 global output을 ECEF frame으로, online local alignment를 ENU frame으로 명시한다. 축·원점 정의는 이 요약에서 추가 확인하지 않음."
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# GVINS: tightly coupled GNSS-visual-inertial fusion for smooth and consistent state estimation

**인용 서지:** Cao S; Lu X; Shen S. *IEEE Trans Rob.*, 2022.

## 논문 내용 요약

**연구 질문:** GNSS가 간헐적이거나 끊기는 환경에서 GNSS raw measurement를 visual-inertial factor graph에 직접 융합해 매끄럽고 전역 일관된 6-DoF 위치추정을 할 수 있는가?

**방법과 평가:** coarse-to-fine 초기화로 변환과 GNSS 상태를 온라인 추정하고 pseudorange·Doppler 및 시각·관성 측정을 factor graph에 넣는다. 시뮬레이션과 복잡한 실환경/도심 indoor-outdoor 전환 자료로 평가한다.

**확인된 결과:** 저자 초록은 VIO drift를 크게 억제하고 noisy GNSS에도 local accuracy를 유지하며, 단일 satellite 신호만으로도 이득을 얻을 수 있다고 보고한다.

**SASL과의 관계:** raw GNSS·camera·IMU tightly-coupled 융합은 SASL 항법 설계와 직접 인접하다. 실험은 해당 SASL 기체·GPS 수신기에서 검증되지 않았다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://repository.hkust.edu.hk/ir/bitstream/1783.1-115906/1/039430_1.pdf)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 52

## 서지 링크

- [10.1109/tro.2021.3133730](https://doi.org/10.1109/tro.2021.3133730)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

