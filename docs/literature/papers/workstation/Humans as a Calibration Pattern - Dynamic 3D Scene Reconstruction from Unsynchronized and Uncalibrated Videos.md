---
색상그룹: "워크스테이션"
paper_id: "WS-039"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_doi
year: 2025
venue_year: "ICCV, 2025"
title: "Humans as a Calibration Pattern: Dynamic 3D Scene Reconstruction from Unsynchronized and Uncalibrated Videos"
source_url: "https://openaccess.thecvf.com/content/ICCV2025/papers/Choi_Humans_as_a_Calibration_Pattern_Dynamic_3D_Scene_Reconstruction_from_ICCV_2025_paper.pdf"
summary_access_level: "selected full text"
summary_source_url: "https://openaccess.thecvf.com/content/ICCV2025/papers/Choi_Humans_as_a_Calibration_Pattern_Dynamic_3D_Scene_Reconstruction_from_ICCV_2025_paper.pdf"
summary_source_locator: "https://openaccess.thecvf.com/content/ICCV2025/papers/Choi_Humans_as_a_Calibration_Pattern_Dynamic_3D_Scene_Reconstruction_from_ICCV_2025_paper.pdf"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# Humans as a Calibration Pattern: Dynamic 3D Scene Reconstruction from Unsynchronized and Uncalibrated Videos

**출판처·연도:** ICCV, 2025
**공식 출처:** [https://openaccess.thecvf.com/content/ICCV2025/papers/Choi_Humans_as_a_Calibration_Pattern_Dynamic_3D_Scene_Reconstruction_from_ICCV_2025_paper.pdf](https://openaccess.thecvf.com/content/ICCV2025/papers/Choi_Humans_as_a_Calibration_Pattern_Dynamic_3D_Scene_Reconstruction_from_ICCV_2025_paper.pdf)

## 논문 내용 요약

**연구 질문:** 질문: 카메라 포즈와 시각이 알려지지 않은 여러 영상에서 사람 움직임을 기준 패턴으로 삼아 동적 3D 장면을 복원할 수 있는가?

**방법과 평가:** 사람 형상·포즈 추정치를 초기화로 써서 영상 간 시간 오프셋과 카메라 자세를 추정하고 neural field 최적화 중 이를 함께 정련한다. 점진적 학습으로 최적화를 안정화한다.

**확인된 결과:** CVF 초록은 어려운 조건에서 공간·시간 보정과 고품질 재구성을 보고한다.

**SASL과의 관계:** 동적 3D 복원은 SASL 영상 측정과 인접하지만 사람 포즈 prior 기반 재구성은 측정용 스테레오·GNSS/IMU 좌표 검증과 다르다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://openaccess.thecvf.com/content/ICCV2025/papers/Choi_Humans_as_a_Calibration_Pattern_Dynamic_3D_Scene_Reconstruction_from_ICCV_2025_paper.pdf)

## 탐색 연결

인간 움직임으로 time offset과 카메라 pose 초기화 — 인접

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
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
