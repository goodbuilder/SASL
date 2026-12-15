---
색상그룹: "참고문헌보강"
paper_id: "WS-118"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2002
venue_year: "Am Assoc Artific Intell., 2002"
title: "FastSLAM: A factored solution to the simultaneous localization and mapping problem"
author_hint: "Montemerlo M; Thrun S; Koller D; Wegbreit B"
doi: "10.5555/777092.777184"
source_url: "https://doi.org/10.5555/777092.777184"
citation_sources:
  - "WS-101 refs 9, 17"
bibliography_notes:
  - "Souza 참고문헌 9는 이 항목을 Tech Rep.로 표기하지만 DOI 10.5555/777092.777184를 연결한다. 참고문헌 17의 같은 제목·저자·연도 AAAI 항목과 하나의 논문 노드로 묶고 두 인용 번호와 venue 표기를 보존했다."
summary_access_level: "official proceedings full text"
summary_source_url: "https://cdn.aaai.org/AAAI/2002/AAAI02-089.pdf"
summary_source_locator: "https://cdn.aaai.org/AAAI/2002/AAAI02-089.pdf"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# FastSLAM: A factored solution to the simultaneous localization and mapping problem

**인용 서지:** Montemerlo M; Thrun S; Koller D; Wegbreit B. *Am Assoc Artific Intell.*, 2002.

## 논문 내용 요약

**연구 질문:** 동시 위치추정·지도작성에서 많은 랜드마크를 다룰 때 추정 비용을 줄이면서 로봇 자세와 랜드마크의 사후분포를 유지할 수 있는가?

**방법과 평가:** FastSLAM은 사후분포를 로봇 경로 분포와 조건부 독립인 랜드마크 분포의 곱으로 분해하는 Rao-Blackwellized particle filter다. 시뮬레이션 및 실제 데이터에서 정확도·확장성을 평가했다.

**확인된 결과:** 저자들은 랜드마크 수에 대해 로그 수준으로 확장하며 최대 50,000개 랜드마크에서 실행했다고 보고한다. 실험은 기존 방법이 다루기 힘든 규모에서 장점과 한계를 보였다고 설명한다.

**SASL과의 관계:** 확률적 상태추정과 스케일 문제의 배경으로 SASL 위치추정에 참고될 수 있다. FastSLAM의 결과가 SASL 센서 구성이나 NED/카메라 좌표 변환을 검증하지 않는다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://cdn.aaai.org/AAAI/2002/AAAI02-089.pdf)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 9, 17

## 서지 링크

- [10.5555/777092.777184](https://doi.org/10.5555/777092.777184)

## 서지 주의

Souza 참고문헌 9는 Tech Rep.로, 참고문헌 17은 AAAI 논문으로 표기한다. 9번의 DOI와 두 항목의 제목·저자·연도가 같은 논문을 가리켜 한 노드에 합치고 두 인용 번호를 보존했다.

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

