---
색상그룹: "참고문헌보강"
paper_id: "WS-139"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "Springer publisher abstract checked; the chapter is behind access control and its full text was not reviewed."
review_stage: abstract
zotero_match_status: no_match
year: 2014
venue_year: "Computer Vision—ECCV 2014. Springer, Cham, 2014"
title: "LSD-SLAM: Large-scale direct monocular SLAM"
author_hint: "Engel J; Schöps T; Cremers D"
doi: "10.1007/978-3-319-10605-2_54"
source_url: "https://doi.org/10.1007/978-3-319-10605-2_54"
citation_sources:
  - "WS-101 refs 33"
summary_access_level: "publisher abstract and metadata"
summary_source_url: "https://cvg.tum.de/research/vslam/lsdslam"
summary_source_locator: "https://cvg.tum.de/research/vslam/lsdslam"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# LSD-SLAM: Large-scale direct monocular SLAM

**인용 서지:** Engel J; Schöps T; Cremers D. *Computer Vision—ECCV 2014. Springer, Cham*, 2014.

## 논문 내용 요약

**연구 질문:** 특징점 검출 없이 단안 영상에서 대규모 환경의 일관된 semi-dense 지도를 실시간으로 구성할 수 있는가?

**방법과 평가:** 픽셀 밝기를 직접 정합하고 다수의 작은 baseline pixel-wise stereo 비교를 확률적으로 필터링해 keyframe별 semi-dense depth map을 만든다. Sim(3) 추적으로 scale drift를 검출·보정하고 pose graph에 정합한다.

**확인된 결과:** 저자 페이지와 논문 초록은 CPU에서 실시간 동작과 큰 scale 변화가 있는 어려운 시퀀스에서 일관된 맵 구성을 보고한다.

**SASL과의 관계:** 대규모 단안 시각 SLAM은 SASL 영상 위치추정과 방법론적으로 관련되지만 단안 scale drift 처리는 SASL의 스테레오/GNSS 거리 기준과 다르다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://cvg.tum.de/research/vslam/lsdslam)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 33

## 서지 링크

- [10.1007/978-3-319-10605-2_54](https://doi.org/10.1007/978-3-319-10605-2_54)

## 검토 범위

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

