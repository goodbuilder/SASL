---
색상그룹: "참고문헌보강"
paper_id: "WS-164"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2023
venue_year: "Proceedings of the 37th international conference on neural information processing systems, 2023"
title: "Deep patch visual odometry"
author_hint: "Teed Z; Lipson L; Deng J"
doi: "10.48550/arxiv.2208.04726"
additional_dois:
  - "10.5555/3666122.3667818"
source_url: "https://doi.org/10.48550/arXiv.2208.04726"
additional_source_urls:
  - "https://doi.org/10.5555/3666122.3667818"
citation_sources:
  - "WS-101 refs 59, 62"
summary_access_level: "official proceedings full text"
summary_source_url: "https://proceedings.neurips.cc/paper_files/paper/2023/file/7ac484b0f1a1719ad5be9aa8c8455fbb-Paper-Conference.pdf"
summary_source_locator: "https://proceedings.neurips.cc/paper_files/paper/2023/file/7ac484b0f1a1719ad5be9aa8c8455fbb-Paper-Conference.pdf"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# Deep patch visual odometry

**인용 서지:** Teed Z; Lipson L; Deng J. *Proceedings of the 37th international conference on neural information processing systems*, 2023.

## 논문 내용 요약

**연구 질문:** Can sparse patch matching replace dense optical-flow prediction in learned monocular VO while retaining high accuracy and reducing computation?

**방법과 평가:** DPVO tracks image patches over time with a recurrent update operator and differentiable bundle adjustment. It is evaluated on standard VO benchmarks against prior geometry- and learning-based methods.

**확인된 결과:** NeurIPS proceedings report that DPVO outperforms prior work, including DROID, while using about one-third the memory and running three times faster on average.

**SASL과의 관계:** Learned monocular VO efficiency is relevant to SASL onboard vision exploration, but it does not establish the system’s metric scale, stereo precision, or camera/GNSS alignment.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://proceedings.neurips.cc/paper_files/paper/2023/file/7ac484b0f1a1719ad5be9aa8c8455fbb-Paper-Conference.pdf)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 59, 62

## 서지 링크

- [10.48550/arxiv.2208.04726](https://doi.org/10.48550/arxiv.2208.04726)
- [10.5555/3666122.3667818](https://doi.org/10.5555/3666122.3667818)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

