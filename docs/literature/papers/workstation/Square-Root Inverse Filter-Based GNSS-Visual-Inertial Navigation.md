---
색상그룹: "워크스테이션"
paper_id: "WS-093"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2024
venue_year: "IEEE ICRA, 2024"
title: "Square-Root Inverse Filter-Based GNSS-Visual-Inertial Navigation"
doi: "10.1109/icra57147.2024.10611666"
source_url: "https://doi.org/10.1109/ICRA57147.2024.10611666"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/abstract/document/10611666"
summary_source_locator: "IEEE Xplore abstract."
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Square-Root Inverse Filter-Based GNSS-Visual-Inertial Navigation

**출판처·연도:** IEEE ICRA, 2024
**공식 출처:** [https://doi.org/10.1109/ICRA57147.2024.10611666](https://doi.org/10.1109/ICRA57147.2024.10611666)

## 논문 내용 요약

**연구 질문:** GNSS 관측이 불연속·부정확한 환경에서 원시 GNSS, 영상, IMU를 결합해 VIO 누적 드리프트를 억제할 수 있는가?

**방법과 평가:** 원시 의사거리·도플러·단일차분 의사거리·이중차분 반송파 위상과 시각-관성 측정을 square-root inverse sliding-window filter에 긴밀 결합했다. 순차 기준좌표계 초기화와 온라인 GNSS-IMU 외부 파라미터 보정을 두고 자체 UAV 및 공개 데이터셋에서 평가했다.

**확인된 결과:** 초록은 자체 UAV 자료에서 실시간 VIO 드리프트 억제와 온라인 GNSS-IMU 보정의 효과를 보고하고, 공개 데이터셋에서 기존 방법보다 정확도와 계산 효율이 높았다고 서술한다.

**SASL과의 관계:** GNSS·카메라·IMU와 비행 자료를 결합하는 점은 SASL의 텔레메트리/영상 정합 연구와 직접 관련될 수 있다. SASL 데이터·프레임·실시간 요구에서 같은 결과가 재현된다는 근거는 없다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/abstract/document/10611666) — IEEE Xplore abstract.

## 탐색 연결

GNSS–visual–inertial calibration과 field UAV data — 인접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
