---
색상그룹: "워크스테이션"
paper_id: "WS-060"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2025
venue_year: "IEEE Transactions on Intelligent Vehicles, 2025"
title: "Precise Synchronization Between LiDAR and Multiple Cameras for Autonomous Driving: An Adaptive Approach"
doi: "10.1109/tiv.2024.3444780"
source_url: "https://doi.org/10.1109/TIV.2024.3444780"
summary_access_level: "author institutional abstract and accepted full text"
summary_source_url: "https://scholar.dgist.ac.kr/handle/20.500.11750/57214"
summary_source_locator: "https://scholar.dgist.ac.kr/handle/20.500.11750/57214"
summary_coordinate_frames: "The accepted manuscript describes the LiDAR-to-camera extrinsic transform and projection to the camera image; axis directions are not stated in the abstract."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Precise Synchronization Between LiDAR and Multiple Cameras for Autonomous Driving: An Adaptive Approach

**출판처·연도:** IEEE Transactions on Intelligent Vehicles, 2025
**공식 출처:** [https://doi.org/10.1109/TIV.2024.3444780](https://doi.org/10.1109/TIV.2024.3444780)

## 논문 내용 요약

**연구 질문:** Can a hardware-level synchronization system align LiDAR and multiple camera triggers accurately for real-time object-detection data fusion in autonomous driving?

**방법과 평가:** Proposes automatic hardware-trigger delay estimation to match LiDAR and camera capture times, then validates the synchronization in multiple real-road driving scenarios and compares synchronization approaches.

**확인된 결과:** The author abstract says validation experiments assess synchronization accuracy across driving scenarios; it does not provide a headline numeric error.

**SASL과의 관계:** LiDAR-camera timing and trigger-delay calibration are directly relevant to SASL multisensor fusion if such sensors share a capture chain. The study is an automotive system, not SASL hardware.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://scholar.dgist.ac.kr/handle/20.500.11750/57214)

## 탐색 연결

다중 카메라와 LiDAR 간 hardware trigger delay 추정 — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
