---
색상그룹: "워크스테이션"
paper_id: "WS-080"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2026
venue_year: "Measurement, 2026"
title: "Correcting Time Offsets and Enclosure-Induced Measurement Distortions in LiDAR–Camera Systems"
doi: "10.1016/j.measurement.2026.122285"
source_url: "https://doi.org/10.1016/j.measurement.2026.122285"
summary_access_level: "publisher full text"
summary_source_url: "https://www.sciencedirect.com/science/article/pii/S0263224126019949"
summary_source_locator: "https://www.sciencedirect.com/science/article/pii/S0263224126019949"
summary_coordinate_frames: "The article discusses LiDAR and camera extrinsics; axis conventions are not stated in the abstract."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Correcting Time Offsets and Enclosure-Induced Measurement Distortions in LiDAR–Camera Systems

**출판처·연도:** Measurement, 2026
**공식 출처:** [https://doi.org/10.1016/j.measurement.2026.122285](https://doi.org/10.1016/j.measurement.2026.122285)

## 논문 내용 요약

**연구 질문:** How can LiDAR–camera time offset and refraction through a protective polycarbonate enclosure be corrected in multi-sensor systems?

**방법과 평가:** A rotating flywheel observed by LiDAR and camera estimates inter-sensor delay without external triggers. Analytical ray tracing models LiDAR refraction through a 6 mm dome; an enclosure-aware lookup-table correction and intrinsic/extrinsic calibration treat the enclosure as part of the optical system.

**확인된 결과:** Elsevier reports delay reduced from about 32 ms to under 3 ms, 43% better LiDAR dimensional accuracy at 5 m, about 58% lower mean reprojection error, and projection error reduced from about 10 to 2 pixels.

**SASL과의 관계:** Joint timing and enclosure-aware calibration directly concern sensor fusion and optical distortion; SASL’s camera housing and LiDAR arrangement differ from the mining enclosure tested.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.sciencedirect.com/science/article/pii/S0263224126019949)

## 탐색 연결

trigger 없는 LiDAR–camera temporal offset 보정 — 인접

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
