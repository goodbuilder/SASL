---
색상그룹: "워크스테이션"
paper_id: "WS-082"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2019
venue_year: "Remote Sensing, 2019"
title: "New Strategies for Time Delay Estimation during System Calibration for UAV-Based GNSS/INS-Assisted Imaging Systems"
doi: "10.3390/rs11151811"
source_url: "https://doi.org/10.3390/rs11151811"
summary_access_level: "publisher full text"
summary_source_url: "https://www.mdpi.com/2072-4292/11/15/1811"
summary_source_locator: "https://www.mdpi.com/2072-4292/11/15/1811"
summary_coordinate_frames: "The paper distinguishes the GNSS/INS body frame from camera frame and models lever arm, boresight, event-marker time, and mid-exposure time. Axis directions are not specified in the abstract."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# New Strategies for Time Delay Estimation during System Calibration for UAV-Based GNSS/INS-Assisted Imaging Systems

**출판처·연도:** Remote Sensing, 2019
**공식 출처:** [https://doi.org/10.3390/rs11151811](https://doi.org/10.3390/rs11151811)

## 논문 내용 요약

**연구 질문:** How can camera mid-exposure time be aligned with GNSS/INS event markers during UAV system calibration to preserve direct-georeferencing accuracy?

**방법과 평가:** Presents direct delay estimation as an extra unknown in bundle adjustment and an indirect method inferred from along-track lever-arm deviation and speed/time/distance. Evaluated with GNSS/INS-assisted UAV datasets and check points; discusses flight configurations for decoupling calibration parameters.

**확인된 결과:** MDPI reports both methods can correct delay; direct estimation is more rigorous. With delay modeled, horizontal accuracy of about 1–3×GSD is reported without GCPs or changing the original GNSS/INS trajectory. The paper notes its indirect method assumes little rotation during the delay.

**SASL과의 관계:** Camera exposure-to-GNSS/INS timing and UAV direct georeferencing are directly relevant to SASL measurement timing. The tested aircraft, sensors, and calibration configuration are not the SASL platform.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/2072-4292/11/15/1811)

## 탐색 연결

GNSS/INS event marker와 image mid-exposure delay 추정 — 직접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Cross-track - Candidate error pathways|Cross-track — Error pathways to compare (unranked)]]
- [[Workstation - Camera clock and stream timing|Workstation — Camera clock and stream timing]]
- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
