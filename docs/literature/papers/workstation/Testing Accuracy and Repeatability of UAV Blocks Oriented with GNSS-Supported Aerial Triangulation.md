---
색상그룹: "워크스테이션"
paper_id: "WS-084"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2017
venue_year: "Remote Sensing, 2017"
title: "Testing Accuracy and Repeatability of UAV Blocks Oriented with GNSS-Supported Aerial Triangulation"
doi: "10.3390/rs9020172"
source_url: "https://doi.org/10.3390/rs9020172"
summary_access_level: "publisher full text"
summary_source_url: "https://www.mdpi.com/2072-4292/9/2/172"
summary_source_locator: "https://www.mdpi.com/2072-4292/9/2/172"
summary_coordinate_frames: "The paper reports object-space horizontal and elevation components (XY/Z) and camera projection centers; exact geodetic/local axes are not specified in the abstract."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Testing Accuracy and Repeatability of UAV Blocks Oriented with GNSS-Supported Aerial Triangulation

**출판처·연도:** Remote Sensing, 2017
**공식 출처:** [https://doi.org/10.3390/rs9020172](https://doi.org/10.3390/rs9020172)

## 논문 내용 요약

**연구 질문:** How accurate and repeatable is UAV photogrammetric block orientation using onboard RTK GNSS without ground control points, across software packages and repeated flights?

**방법과 평가:** Processes four repeated eBee RTK survey blocks over a test field using MicMac, PhotoScan, Pix4D, and an in-house bundle adjustment. Compares checkpoint error and the effect of camera-center weights with and without GCPs.

**확인된 결과:** MDPI reports 2–3 cm horizontal RMSE without GCPs and 2–10 cm vertical RMSE across flights. At least one GCP brought XY accuracy close to conventional GCP orientation and made Z slightly worse; dense GCP still performed better overall.

**SASL과의 관계:** The study provides directly relevant context for UAV photogrammetry georeferencing and GCP/RTK accuracy tradeoffs, but it is not a validation of SASL’s onboard pose or camera-exposure chain.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/2072-4292/9/2/172)

## 탐색 연결

camera–navigation synchronization과 georeferencing calibration — 인접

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
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
