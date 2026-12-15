---
색상그룹: "참고문헌보강"
paper_id: "WS-125"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_doi
year: 2003
venue_year: "Proceedings of the 18th international joint conference on artificial intelligence. IJCAI’03. Morgan Kaufmann Publishers Inc., San Francisco, CA, USA, 2003"
title: "FastSLAM 2.0: an improved particle filtering algorithm for simultaneous localization and mapping that provably converges"
author_hint: "Montemerlo M; Thrun S; Roller D; Wegbreit B"
source_url: "https://ijcai.org/proceedings/2003/164"
citation_sources:
  - "WS-101 refs 18"
summary_access_level: "official proceedings full text"
summary_source_url: "https://ijcai.org/proceedings/2003/164"
summary_source_locator: "https://ijcai.org/proceedings/2003/164"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# FastSLAM 2.0: an improved particle filtering algorithm for simultaneous localization and mapping that provably converges

**인용 서지:** Montemerlo M; Thrun S; Roller D; Wegbreit B. *Proceedings of the 18th international joint conference on artificial intelligence. IJCAI’03. Morgan Kaufmann Publishers Inc., San Francisco, CA, USA*, 2003.

## 논문 내용 요약

**연구 질문:** FastSLAM에서 관측 정보가 유용한 particle proposal을 만들어 적은 입자 수로 수렴과 정확도를 개선할 수 있는가?

**방법과 평가:** 새 자세 제안 분포가 odometry뿐 아니라 최신 센서 관측도 사용하도록 FastSLAM particle filter를 수정한다. 선형 SLAM 단일 입자 조건에 대해 수렴을 분석·증명하고 어려운 실세계 benchmark에서 기존 FastSLAM과 비교했다.

**확인된 결과:** IJCAI 원문은 선형 SLAM에서 단일 particle 수렴과 상수 갱신시간을 주장하며, 실험에서 단일 particle 버전이 benchmark상 이전 FastSLAM보다 정확했다고 보고한다.

**SASL과의 관계:** 확률적 지도·위치추정과 관측·운동모델 결합은 SASL localization 설계 배경으로 관련될 수 있다. 특정 UAV 센서·좌표 변환 검증은 아니다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://ijcai.org/proceedings/2003/164)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 18

## 서지 링크

- [출처 페이지](https://ijcai.org/proceedings/2003/164)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

