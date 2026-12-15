---
색상그룹: "워크스테이션"
paper_id: "WS-068"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2018
venue_year: "Sensors, 2018"
title: "A User-Configurable Timing and Navigation System for UAVs"
doi: "10.3390/s18082468"
source_url: "https://doi.org/10.3390/s18082468"
summary_access_level: "publisher full text"
summary_source_url: "https://www.mdpi.com/1424-8220/18/8/2468"
summary_source_locator: "https://www.mdpi.com/1424-8220/18/8/2468"
summary_coordinate_frames: "The paper associates camera-line TOV with UAV position and attitude; it does not specify SASL-compatible axis conventions in the abstract."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# A User-Configurable Timing and Navigation System for UAVs

**출판처·연도:** Sensors, 2018
**공식 출처:** [https://doi.org/10.3390/s18082468](https://doi.org/10.3390/s18082468)

## 논문 내용 요약

**연구 질문:** How can a UAV sensor-timing/navigation system remain highly accurate while allowing sensors to be swapped or reconfigured without redesigning the hardware?

**방법과 평가:** Defines a reconfigurable sensor-timing architecture that timestamps time-of-validity (TOV), separates TOV/TOT/TOA, captures sensor PPS/trigger signals in hardware, and provides a configurable data envelope and navigation software. SenTiBoard uses a 100 MHz timer and is tested in lab and on a fixed-wing UAV.

**확인된 결과:** The paper reports 10 ns timer resolution, about 7.6 MB/s transfer capacity, 1.9 μs/s RMS clock drift with GNSS PPS, and fourfold reduction in infrared-image georeferencing error versus software synchronization.

**SASL과의 관계:** This UAV timing board and exposure/TOV association are directly relevant to SASL sensor-timing design. The hardware implementation and imagery are not the SASL camera/payload.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/1424-8220/18/8/2468)

## 탐색 연결

TOV/TOT/TOA와 sensor capture timestamp design — 인접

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
