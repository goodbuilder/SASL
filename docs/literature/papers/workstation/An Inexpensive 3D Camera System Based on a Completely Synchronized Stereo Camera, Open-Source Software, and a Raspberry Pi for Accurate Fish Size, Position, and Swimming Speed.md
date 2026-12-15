---
색상그룹: "워크스테이션"
paper_id: "WS-054"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2025
venue_year: "Fishes, 2025"
title: "An Inexpensive 3D Camera System Based on a Completely Synchronized Stereo Camera, Open-Source Software, and a Raspberry Pi for Accurate Fish Size, Position, and Swimming Speed"
doi: "10.3390/fishes10040139"
source_url: "https://doi.org/10.3390/fishes10040139"
summary_access_level: "publisher full text"
summary_source_url: "https://www.mdpi.com/2410-3888/10/4/139"
summary_source_locator: "https://www.mdpi.com/2410-3888/10/4/139"
summary_coordinate_frames: "The paper identifies left (LC) and right (RC) cameras and 3D position relative to the camera setup; explicit axis directions are not provided in the abstract."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# An Inexpensive 3D Camera System Based on a Completely Synchronized Stereo Camera, Open-Source Software, and a Raspberry Pi for Accurate Fish Size, Position, and Swimming Speed

**출판처·연도:** Fishes, 2025
**공식 출처:** [https://doi.org/10.3390/fishes10040139](https://doi.org/10.3390/fishes10040139)

## 논문 내용 요약

**연구 질문:** Can a low-cost underwater stereo system with complete camera synchronization measure fish size, 3D position, and swimming speed with useful accuracy?

**방법과 평가:** Builds a synchronized global-shutter stereo camera hat with Raspberry Pi in a waterproof housing, records at 30 fps with per-frame timestamp logs, and uses open-source OpenCV/FFMPEG/VidSync processing. Tests known-length broomstick measurements and Atlantic cod in a tank.

**확인된 결과:** The publisher reports that broomstick measurements rarely differed by more than 5% from true values; cod estimates of 46–56 cm were compared with an approximate staff estimate of 50 cm. The authors emphasize complete synchronization for moving fish.

**SASL과의 관계:** Its synchronized stereo-camera and 3D measurement workflow is relevant to SASL’s stereo recording validation, but underwater refraction, Raspberry Pi capture, and fish motion differ from SASL flight conditions.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://www.mdpi.com/2410-3888/10/4/139)

## 탐색 연결

synchronized stereo acquisition을 실제 3D 측정에 적용 — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
