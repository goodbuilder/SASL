---
색상그룹: "워크스테이션"
paper_id: "WS-069"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2024
venue_year: "Drones, 2024"
title: "Impact Analysis of Time Synchronization Error in Airborne Target Tracking Using a Heterogeneous Sensor Network"
doi: "10.3390/drones8050167"
source_url: "https://doi.org/10.3390/drones8050167"
summary_access_level: "publisher full text"
summary_source_url: "https://www.mdpi.com/2504-446X/8/5/167"
summary_source_locator: "https://www.mdpi.com/2504-446X/8/5/167"
summary_coordinate_frames: "The simulation specifies sensor positions and 3D target state, but no SASL frame contract; detailed axis convention not checked."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Impact Analysis of Time Synchronization Error in Airborne Target Tracking Using a Heterogeneous Sensor Network

**출판처·연도:** Drones, 2024
**공식 출처:** [https://doi.org/10.3390/drones8050167](https://doi.org/10.3390/drones8050167)

## 논문 내용 요약

**연구 질문:** How do local clock offsets and holdover drift affect association, local filtering, track-to-track association, and fusion performance in an airborne heterogeneous-sensor tracking system?

**방법과 평가:** Models local clock offset and drift in a track-to-track fusion network with active radar and passive RF sensors. Simulation tests synchronization errors, holdover duration, target maneuvers, and speed; performance uses RMSE, GOSPA, and track consistency/completeness metrics.

**확인된 결과:** The MDPI study reports visible degradation above roughly 100 ms synchronization error. In one 0.5 s-offset case fused RMSE rose from 0.78 m ideally to about 7.0 m; faster targets narrowed the tolerable error further.

**SASL과의 관계:** Airborne tracking and timing-error propagation are directly relevant to SASL’s multi-sensor time alignment. The study simulates radar/RF track fusion, not SASL cameras and Pixhawk telemetry.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/2504-446X/8/5/167)

## 탐색 연결

sensor time error가 airborne tracking에 미치는 영향 — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
