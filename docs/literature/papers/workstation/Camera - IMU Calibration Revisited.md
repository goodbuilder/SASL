---
색상그룹: "워크스테이션"
paper_id: "WS-071"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2017
venue_year: "IEEE Sensors Journal, 2017"
title: "Camera/IMU Calibration Revisited"
doi: "10.1109/jsen.2017.2674307"
source_url: "https://doi.org/10.1109/JSEN.2017.2674307"
summary_access_level: "publisher abstract"
summary_source_url: "https://ieeexplore.ieee.org/document/7862843/"
summary_source_locator: "https://ieeexplore.ieee.org/document/7862843/"
summary_coordinate_frames: "Camera–IMU transformation and per-axis accelerometer offsets are discussed; the abstract does not specify axis labels or handedness."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Camera/IMU Calibration Revisited

**출판처·연도:** IEEE Sensors Journal, 2017
**공식 출처:** [https://doi.org/10.1109/JSEN.2017.2674307](https://doi.org/10.1109/JSEN.2017.2674307)

## 논문 내용 요약

**연구 질문:** Do conventional camera/IMU calibration models omit physical effects—accelerometer-axis offsets, blur, and defocus—that materially affect calibration accuracy?

**방법과 평가:** Extends the IMU model to include individual accelerometer-axis displacement and proposes an image-intensity camera model that accounts for motion blur and defocus. Calibration was tested on datasets about 20 s long.

**확인된 결과:** IEEE reports camera–IMU transformation precision better than 0.2 mm and 0.01°, temporal offsets at microsecond precision, and exposure time accuracy around 0.02 ms inferred from motion blur.

**SASL과의 관계:** The paper directly concerns camera–IMU calibration and exposure timing, both relevant to SASL. Its reported accuracy should not be treated as SASL performance without reproducing the sensor setup.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://ieeexplore.ieee.org/document/7862843/)

## 탐색 연결

motion blur로 camera exposure time과 IMU offset 추정 — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Cross-track - Candidate error pathways|Cross-track — Error pathways to compare (unranked)]]
- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
