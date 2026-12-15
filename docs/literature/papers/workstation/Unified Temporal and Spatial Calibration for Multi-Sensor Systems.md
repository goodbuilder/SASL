---
색상그룹: "워크스테이션"
paper_id: "WS-020"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "publisher page blocked; abstract/text excerpt from mirror consulted; full text not independently verified"
review_stage: source_limited
zotero_match_status: matched
zotero_item_key: BPNC4TMP
year: 2013
venue_year: "IROS, 2013"
title: "Unified Temporal and Spatial Calibration for Multi-Sensor Systems"
author_hint: "Furgale et al."
doi: "10.1109/iros.2013.6696514"
source_url: "https://doi.org/10.1109/IROS.2013.6696514"
summary_access_level: "official proceedings paper (conference PDF mirror)"
summary_source_url: "https://vigir.missouri.edu/~gdesouza/Research/Conference_CDs/IEEE_IROS_2013/media/files/0240.pdf"
summary_source_locator: "https://vigir.missouri.edu/~gdesouza/Research/Conference_CDs/IEEE_IROS_2013/media/files/0240.pdf"
summary_coordinate_frames: "The paper labels a calibration-pattern inertial frame F_w, camera frame F_c, and IMU frame F_i. It estimates the 6-DoF transform between F_c and F_i; axis definitions are not detailed in the abstract."
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# Unified Temporal and Spatial Calibration for Multi-Sensor Systems

**Zotero:** [Zotero에서 열기](zotero://select/library/items/BPNC4TMP)

**출판처·연도:** IROS, 2013
**목록의 저자 표기:** Furgale et al.
**공식 출처:** [https://doi.org/10.1109/IROS.2013.6696514](https://doi.org/10.1109/IROS.2013.6696514)

## 논문 내용 요약

**연구 질문:** Can temporal offset and spatial displacement between complementary sensor measurements be estimated jointly within a statistically consistent framework?

**방법과 평가:** Continuous-time batch maximum-likelihood estimation jointly estimates inter-sensor time offset and spatial transformations. A camera-IMU experiment evaluates timing and extrinsic calibration.

**확인된 결과:** The proceedings abstract reports camera-IMU time-offset estimates accurate to a fraction of the smallest measurement period.

**SASL과의 관계:** Joint spatial-temporal camera-IMU calibration is directly relevant to SASL sensor setup. The paper’s sample system and timing sensors differ from SASL hardware.

**검토 근거:** 출판사 페이지가 막혀 색인·문서 미러에 공개된 초록/발췌를 확인했다. 전문 전체의 완전성을 확인하지 못했다. [출처](https://vigir.missouri.edu/~gdesouza/Research/Conference_CDs/IEEE_IROS_2013/media/files/0240.pdf)

## 탐색 연결

continuous-time batch maximum-likelihood framework에서 time offset과 spatial transform을 joint 추정한다.

## 검토 상태

- 출판사 페이지가 막혀 색인·문서 미러에 공개된 초록/발췌를 확인했다. 전문 전체의 완전성을 확인하지 못했다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
