---
색상그룹: "워크스테이션"
paper_id: "WS-042"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2024
venue_year: "Sensors, 2024"
title: "Wand-Based Calibration of Unsynchronized Multiple Cameras for 3D Localization"
doi: "10.3390/s24010284"
source_url: "https://doi.org/10.3390/s24010284"
summary_access_level: "publisher full text"
summary_source_url: "https://www.mdpi.com/1424-8220/24/1/284"
summary_source_locator: "https://www.mdpi.com/1424-8220/24/1/284"
summary_coordinate_frames: "The paper explicitly distinguishes camera frames C0/C1/C2 and a manually defined world frame W with XYZ axes, generally placed on the ground. The IMU and body frame are not the focus."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Wand-Based Calibration of Unsynchronized Multiple Cameras for 3D Localization

**출판처·연도:** Sensors, 2024
**공식 출처:** [https://doi.org/10.3390/s24010284](https://doi.org/10.3390/s24010284)

## 논문 내용 요약

**연구 질문:** Can perspective/fisheye cameras with different frame rates and communication delays be calibrated and used for 3D localization without hardware synchronization?

**방법과 평가:** Matches timestamps and wand feature pixels under general motion for camera calibration, then uses an EKF for asynchronous 3D localization. A three-camera wired/Wi-Fi setup is tested across differing frame rates, wand reconstruction, and fixed-height flapping-wing MAV flight.

**확인된 결과:** MDPI reports the method handles frame-rate and communication-delay asynchrony. In its three-camera experiments, reconstructed point error stayed below 20 mm and fixed-height control errors remained within 20 mm.

**SASL과의 관계:** The wand-based asynchronous camera calibration and UAV fixed-height test are closely related to SASL stereo/flight validation, but the specific three-camera layout and camera models differ.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/1424-8220/24/1/284)

## 탐색 연결

wand 관측에서 카메라 시간·공간 정렬 — 직접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
