---
색상그룹: "워크스테이션"
paper_id: "WS-088"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2021
venue_year: "Sensors, 2021"
title: "Development and Testing of a UAV Laser Scanner and Multispectral Camera System for Eco-Geomorphic Applications"
doi: "10.3390/s21227719"
source_url: "https://doi.org/10.3390/s21227719"
summary_access_level: "selected full text"
summary_source_url: "https://www.mdpi.com/1424-8220/21/22/7719"
summary_source_locator: "MDPI abstract; Sections 4–6 and conclusions."
summary_coordinate_frames: "체크점 오차를 X/Y 평면과 Z 수직 성분으로 보고하지만, 해당 좌표계와 축의 기준은 초록에서 특정하지 않는다."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Development and Testing of a UAV Laser Scanner and Multispectral Camera System for Eco-Geomorphic Applications

**출판처·연도:** Sensors, 2021
**공식 출처:** [https://doi.org/10.3390/s21227719](https://doi.org/10.3390/s21227719)

## 논문 내용 요약

**연구 질문:** 식생 때문에 SfM만으로 지형을 복원하기 어려운 하천 환경을 위해 저비용 UAV LiDAR·다중분광 시스템과 처리 흐름을 만들고 정확도·반복성을 평가할 수 있는가?

**방법과 평가:** UAV에 LiDAR, 다중분광 카메라, INS/GNSS와 저장 컴퓨터를 탑재하고 다섯 차례 하천 조사에서 산출한 점군·영상 제품을 GNSS 체크점 및 안정 지표면과 비교했다. SfM 제품과도 지형·식생 표현 및 조사 간 반복성을 대조했다.

**확인된 결과:** 저자들은 LiDAR가 SfM 단독보다 식생 구조와 지표면을 더 잘 분리하고 제품이 더 정확·반복적이었다고 보고하며, 반복 비교의 검출한계는 0.1 m 미만(대부분 0.05 m 미만)이었다. 체크점의 수직 평균오차는 LiDAR −0.182 m, 다중분광 SfM −0.469 m로 제시됐다.

**SASL과의 관계:** UAV 센서 탑재와 GNSS/INS 기반 시간·공간 정합, 독립 체크점 검증이 포함되어 지리참조 품질관리 사례로 볼 수 있다. 하천 지형·식생 결과가 SASL의 표적 추적이나 삼각측량에 직접 적용된 것은 아니다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/1424-8220/21/22/7719) — MDPI abstract; Sections 4–6 and conclusions.

## 탐색 연결

event timestamp와 multisensor acquisition chain — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
