---
색상그룹: "교차트랙"
paper_id: "SIM-103"
type: literature-paper-node
track: "Simulation"
related_tracks:
  - Workstation
relevance_by_track:
  Simulation: direct
  Workstation: adjacent
list_status: "focused-comparator"
review_status: "publisher metadata, abstract, model, observability, degenerate-motion, and selected experiment sections checked; full paper not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2023
venue_year: "IEEE Transactions on Robotics, 39(5), 3479–3498, 2023"
title: "Online Self-Calibration for Visual-Inertial Navigation: Models, Analysis, and Degeneracy"
author_hint: "Yang, Geneva, Zuo, and Huang"
doi: "10.1109/TRO.2023.3275878"
source_url: "https://doi.org/10.1109/TRO.2023.3275878"
summary_access_level: "publisher metadata and author manuscript PDF, selected sections"
summary_source_url: "https://yangyulin.net/papers/2023_tro_full_calib.pdf"
summary_source_locator: "Abstract; Sections VI and X–XI (degenerate motion and simulation/real-world evaluation); conclusion"
summary_coordinate_frames: "Global {G}, IMU {I}, camera {C}; image measurements are [u,v] pixels and 3-D feature positions are expressed in the paper's camera/global frames. Extrinsic, intrinsics, IMU-camera time offset, and rolling-shutter readout retain the paper's native conventions; no axis or time field aliases SASL NED, body FRD, optical RDF, baseline_center_frd, exposure time, RTCP/RTP, or host monotonic time."
tags:
  - literature-paper
  - simulation
  - workstation
  - cross-track
  - focused-comparator
  - graph-overview
---
# Online Self-Calibration for Visual-Inertial Navigation: Models, Analysis, and Degeneracy

**출판처·연도:** IEEE Transactions on Robotics, 39(5), 3479–3498, 2023  
**저자:** Yulin Yang, Patrick Geneva, Xingxing Zuo, Guoquan Huang  
**DOI:** [10.1109/TRO.2023.3275878](https://doi.org/10.1109/TRO.2023.3275878)

## 논문 내용 요약

**연구 질문:** VINS에서 IMU/camera intrinsic, IMU-camera spatial·temporal extrinsic, rolling-shutter readout을 함께 추정할 때 어떤 값이 관측 가능하고 어떤 궤적이 퇴화를 일으키는가?

**방법:** 저자들은 여러 IMU 모델과 full-calibration VINS의 선형화 관측성을 분석하고, 추정기를 OpenVINS 기반 filter에 구현한다. fully excited motion, one-axis rotation, constant local acceleration, planar motion 등의 조건을 시뮬레이션과 실제 데이터로 비교한다.

**확인한 근거:** 논문은 global yaw와 global translation에 해당하는 네 gauge 방향은 남지만, 완전히 들뜬 6-DoF 움직임에서는 calibration 파라미터들이 관측 가능하다고 분석한다. 선택한 퇴화 운동에서는 IMU-camera translation이나 일부 IMU intrinsic 추정이 수렴하지 않을 수 있다고 실험 절에서 보인다. 저자들은 underactuated motion에서 online calibration이 오히려 성능을 해칠 수 있다고 경고한다.

**SASL과의 관계:** camera–IMU calibration의 관측 가능성을 궤적 조건과 연결하는 가장 직접적인 새 비교 자료다. 다만 paper의 VINS 상태·관측 모델은 SASL stereo/RTK calibration 후보와 같지 않으며, 이 결과가 SASL의 position RMSE나 stereo accuracy를 검증하지 않는다.

## 좌표·시간 계약

원문은 global `{G}`, IMU `{I}`, camera `{C}` 프레임, 카메라 영상 좌표 `[u,v]`, camera-frame 3-D feature coordinates를 사용한다. IMU-camera extrinsic, 시간 offset, rolling-shutter row readout은 paper-specific parameters다. 원문의 축 순서·손잡이성·시간 부호를 SASL 데이터 필드에 이식하지 않는다. SASL의 `NED [North, East, Down]`, PX4/body `FRD [Forward, Right, Down]`, camera optical `RDF [Right, Down, Forward]`, `baseline_center_frd` 및 exposure/stream/host 시간은 서로 별도 계약으로 남긴다. 기준은 [StereoWIRIS 좌표 계약](../../../../apps/StereoWIRIS/docs/COORDINATE_CONTRACT.md)과 [[Reading guide]]다.

## 검토 범위와 한계

저자 공개 PDF에서 abstract, 모델 구성, degenerate-motion 분석, 일부 simulation 및 real-world evaluation 절을 확인했다. 전문 전체를 독립적으로 재현하거나 모든 보조 결과를 검토한 상태는 아니다. novelty 판단 전에는 이 VINS 연구를 SASL의 stereo geometry·RTK 제약·calibration-time truth와 구분해 비교해야 한다.

## 연결

- [[Simulation - Calibration observability]]
- [[Simulation - Calibration and geometry]]
- [[Workstation - Spatiotemporal sensor calibration]]
- [[Simulation - 30 papers|기본 30편 core 목록에는 미포함; focused comparator]]
