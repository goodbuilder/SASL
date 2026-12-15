---
색상그룹: "참고문헌보강"
paper_id: "WS-160"
type: "literature-paper-node"
track: "Workstation"
list_status: "reference-backfill"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_match
year: 2019
venue_year: "2019 IEEE/RSJ international conference on intelligent robots and systems (IROS), 2019"
title: "DeepVIO: Self-supervised deep learning of monocular visual inertial odometry using 3D geometric constraints"
author_hint: "Han L; Lin Y; Du G; Lian S"
doi: "10.1109/iros40897.2019.8968467"
source_url: "https://doi.org/10.1109/IROS40897.2019.8968467"
citation_sources:
  - "WS-101 refs 55"
summary_access_level: "author repository abstract"
summary_source_url: "https://arxiv.org/abs/1906.11435"
summary_source_locator: "https://arxiv.org/abs/1906.11435"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - reference-backfill
---
# DeepVIO: Self-supervised deep learning of monocular visual inertial odometry using 3D geometric constraints

**인용 서지:** Han L; Lin Y; Du G; Lian S. *2019 IEEE/RSJ international conference on intelligent robots and systems (IROS)*, 2019.

## 논문 내용 요약

**연구 질문:** monocular VIO를 self-supervised 학습으로 만들어 부정확한 camera-IMU calibration, 비동기·누락 데이터와 동적/저텍스처 장면에 강건하게 할 수 있는가?

**방법과 평가:** stereo 시퀀스로 depth와 dense point cloud를 만들고 3D optical flow·6-DoF pose를 supervisory signal로 쓴다. 2D optical flow와 IMU preintegration/LSTM을 ego-motion 제약으로 결합하며 gyroscope·accelerometer bias도 갱신한다. KITTI·EuRoC에서 학습 기반 기법과 비교한다.

**확인된 결과:** 저자 초록은 학습 기반 최신 방법보다 정확도와 데이터 적응성이 높으며, calibration 오차·비동기·누락 데이터 영향이 줄었다고 보고한다.

**SASL과의 관계:** monocular visual-inertial 추정과 시간·보정 오차 강건성은 SASL에 개념상 관련되지만 해당 network가 SASL RTSP/telemetry 입력을 처리한다는 증거는 없다.

**검토 근거:** 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다. [출처](https://arxiv.org/abs/1906.11435)

## 인용 관계

- [[Localization for car-like vehicles using loosely coupled dual-GNSS integration|Souza et al. (2026)]] — reference 55

## 서지 링크

- [10.1109/iros40897.2019.8968467](https://doi.org/10.1109/iros40897.2019.8968467)

## 검토 범위

- 출판사 또는 공식 기관 색인·저자 공개본의 초록을 확인했다. 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

