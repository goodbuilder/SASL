---
색상그룹: "워크스테이션"
paper_id: "WS-009"
type: literature-paper-node
track: "Workstation"
list_status: "core-paper"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2020
venue_year: "Sensors, 2020"
title: "VersaVIS—An Open Versatile Multi-Camera Visual-Inertial Sensor Suite"
author_hint: "Tschopp et al."
doi: "10.3390/s20051439"
source_url: "https://doi.org/10.3390/s20051439"
summary_access_level: "selected full text"
summary_source_url: "https://doi.org/10.3390/s20051439"
summary_source_locator: "https://www.mdpi.com/1424-8220/20/5/1439"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - core-paper
  - adjacent
---
# VersaVIS—An Open Versatile Multi-Camera Visual-Inertial Sensor Suite

**출판처·연도:** Sensors, 2020
**목록의 저자 표기:** Tschopp et al.
**공식 출처:** [https://doi.org/10.3390/s20051439](https://doi.org/10.3390/s20051439)

## 논문 내용 요약

**연구 질문:** 질문: 여러 카메라와 IMU를 하드웨어 트리거와 타임스탬프로 동기화하는 범용 센서 제품군을 만들 수 있는가?

**방법과 평가:** MCU, ROS 호스트 드라이버, 트리거 보드로 구성하고 노출 피드백을 이용해 중간 노출시각을 기록했다. LED 시간판, 카메라-카메라 및 카메라-IMU 설정으로 평가했다.

**확인된 결과:** 두 카메라 400쌍에서 불일치가 없었고 동기 오차 0.5 ms 미만, 호스트-장치 시각 변환 오차 약 ±0.2 ms를 보고한다.

**SASL과의 관계:** 하드웨어 트리거와 시각 보정은 SASL 영상 기록 설계 비교에 참고가 될 수 있다. 같은 장치·조건에서의 재현성은 확인되지 않았다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://doi.org/10.3390/s20051439) — https://www.mdpi.com/1424-8220/20/5/1439

## 탐색 연결

다중 camera/IMU triggering, exposure compensation, host-clock translation을 가진 hardware/software suite.

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - 30 papers|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
