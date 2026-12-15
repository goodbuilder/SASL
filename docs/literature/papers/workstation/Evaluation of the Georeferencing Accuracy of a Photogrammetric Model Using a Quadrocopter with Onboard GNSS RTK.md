---
색상그룹: "워크스테이션"
paper_id: "WS-097"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2020
venue_year: "Sensors, 2020"
title: "Evaluation of the Georeferencing Accuracy of a Photogrammetric Model Using a Quadrocopter with Onboard GNSS RTK"
doi: "10.3390/s20082318"
source_url: "https://doi.org/10.3390/s20082318"
summary_access_level: "selected full text"
summary_source_url: "https://www.mdpi.com/1424-8220/20/8/2318"
summary_source_locator: "MDPI abstract; Sections 3.3–3.5 and accuracy tables in the publisher PDF."
summary_coordinate_frames: "정확도를 XY 수평 및 Z 수직 성분으로 구분하지만, 특정 국가좌표계·축 관례는 이 자료에서 확인하지 않았다."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Evaluation of the Georeferencing Accuracy of a Photogrammetric Model Using a Quadrocopter with Onboard GNSS RTK

**출판처·연도:** Sensors, 2020
**공식 출처:** [https://doi.org/10.3390/s20082318](https://doi.org/10.3390/s20082318)

## 논문 내용 요약

**연구 질문:** 쿼드콥터의 탑재 GNSS RTK를 이용한 사진측량 모델은 농촌·도심에서 GCP 및 결합 방식과 비교해 어느 정도의 절대 지리참조 정확도를 보이는가?

**방법과 평가:** 3회 비행의 점군·DEM을 RTK 직접 지리참조, GCP, 결합 방식으로 처리하고 독립 체크점으로 수평·수직 오차를 비교했다. 도심과 농촌 자료를 나누고 이상적인 단일 비행 결과에만 의존하지 않도록 외부 검증을 수행했다.

**확인된 결과:** 본문은 도심의 한 RTK 비행에서 수평 위치의 체계오차 약 0.08 m를 확인했고, 농촌 RTK 처리에서는 수직 체계 편향이 최대 약 0.14 m였다고 보고한다. GCP/결합 방법의 수직 체크점 성능은 두 영역에서 더 안정적이었다.

**SASL과의 관계:** GNSS RTK 직접 지리참조를 독립 체크점으로 검증해야 한다는 점과 환경별 오차 차이가 관련된다. 이 사진측량 결과는 SASL의 카메라·GNSS 설정에 대한 검증으로 대체될 수 없다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/1424-8220/20/8/2318) — MDPI abstract; Sections 3.3–3.5 and accuracy tables in the publisher PDF.

## 탐색 연결

onboard GNSS-RTK와 camera image georeferencing — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
