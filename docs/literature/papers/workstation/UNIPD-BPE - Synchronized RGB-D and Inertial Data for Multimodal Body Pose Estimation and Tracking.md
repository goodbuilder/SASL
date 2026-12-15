---
색상그룹: "워크스테이션"
paper_id: "WS-089"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2022
venue_year: "Data, 2022"
title: "UNIPD-BPE: Synchronized RGB-D and Inertial Data for Multimodal Body Pose Estimation and Tracking"
doi: "10.3390/data7060079"
source_url: "https://doi.org/10.3390/data7060079"
summary_access_level: "selected full text"
summary_source_url: "https://research.unipd.it/handle/11577/3451909"
summary_source_locator: "University of Padova repository abstract and deposited publisher-version PDF, Section 3.4 and conclusions."
summary_coordinate_frames: "카메라별 상대 자세를 관성 기준 프레임에 대해 보정한다고 명시한다. 본문은 인체 자세 자료도 제공하지만 좌표축 관례는 확인하지 않았다."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
  - graph-overview
---
# UNIPD-BPE: Synchronized RGB-D and Inertial Data for Multimodal Body Pose Estimation and Tracking

**출판처·연도:** Data, 2022
**공식 출처:** [https://doi.org/10.3390/data7060079](https://doi.org/10.3390/data7060079)

## 논문 내용 요약

**연구 질문:** 다중 RGB-D 기반 비마커 인체 자세 추정과 시각·관성 융합을 평가할 수 있는 동기화·보정된 데이터셋이 필요한가?

**방법과 평가:** 5대 Azure Kinect를 데이지체인 하드웨어 동기화해 단일·다중 인물 RGB-D 장면을 수집하고, Xsens MVN Awinda 관성 모캡을 기준 자료로 함께 기록했다. 카메라 네트워크는 인체 자세 추정 SDK 결과와 관성 자세를 제공하며, 데이터셋은 알고리즘 비교용 기준 자료로 설계됐다.

**확인된 결과:** 데이터셋은 13.3시간의 RGB-D(약 140만 프레임), 최대 4인 상호작용 시퀀스, 17개 IMU를 쓰는 관성 자료를 포함한다. 카메라 사이 최대 지연은 640 μs이며, Xsens가 카메라 취득을 시작시키는 하드웨어 동기 마스터로 사용됐다.

**SASL과의 관계:** 다중 센서 동기화·상대 보정 및 기준자료 구축 관행을 참고할 수 있다. 인체 포즈 데이터셋이며 UAV·GNSS·SASL 표적 측정의 성능 근거는 아니다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://research.unipd.it/handle/11577/3451909) — University of Padova repository abstract and deposited publisher-version PDF, Section 3.4 and conclusions.

## 탐색 연결

synchronized camera–IMU dataset와 acquisition setup — 인접

## 검토 상태

- 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Field timing validation|Workstation — Field timing validation]]
- [[Workstation - Network clocks and acquisition|Workstation — Network clocks and acquisition]]
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
