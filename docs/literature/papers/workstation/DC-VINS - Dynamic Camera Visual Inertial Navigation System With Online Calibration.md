---
색상그룹: "워크스테이션"
paper_id: "WS-077"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_doi
year: 2021
venue_year: "ICCV Workshops, 2021"
title: "DC-VINS: Dynamic Camera Visual Inertial Navigation System With Online Calibration"
source_url: "https://openaccess.thecvf.com/content/ICCV2021W/TradiCV/html/Rebello_DC-VINS_Dynamic_Camera_Visual_Inertial_Navigation_System_With_Online_Calibration_ICCVW_2021_paper.html"
summary_access_level: "official proceedings abstract and full text"
summary_source_url: "https://openaccess.thecvf.com/content/ICCV2021W/TradiCV/html/Rebello_DC-VINS_Dynamic_Camera_Visual_Inertial_Navigation_System_With_Online_Calibration_ICCVW_2021_paper.html"
summary_source_locator: "https://openaccess.thecvf.com/content/ICCV2021W/TradiCV/html/Rebello_DC-VINS_Dynamic_Camera_Visual_Inertial_Navigation_System_With_Online_Calibration_ICCVW_2021_paper.html"
summary_coordinate_frames: "The source distinguishes the camera on an actuated mechanism from the body-mounted IMU; detailed axis conventions are not stated in the abstract."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# DC-VINS: Dynamic Camera Visual Inertial Navigation System With Online Calibration

**출판처·연도:** ICCV Workshops, 2021
**공식 출처:** [https://openaccess.thecvf.com/content/ICCV2021W/TradiCV/html/Rebello_DC-VINS_Dynamic_Camera_Visual_Inertial_Navigation_System_With_Online_Calibration_ICCVW_2021_paper.html](https://openaccess.thecvf.com/content/ICCV2021W/TradiCV/html/Rebello_DC-VINS_Dynamic_Camera_Visual_Inertial_Navigation_System_With_Online_Calibration_ICCVW_2021_paper.html)

## 논문 내용 요약

**연구 질문:** Can a gimbal-mounted dynamic camera and body-mounted IMU be tightly fused by estimating their time-varying extrinsic calibration online?

**방법과 평가:** Adds online dynamic-camera/IMU extrinsic calibration to VINS-Fusion, analyzes calibration degeneracies, and parameterizes the actuated mechanism to support viewpoint changes toward feature-rich areas.

**확인된 결과:** The ICCV workshop paper reports 0.26 m average RMSE over an average 340 m trajectory, 31.45% lower error than a static-camera visual-inertial pipeline.

**SASL과의 관계:** The gimballed-camera/IMU calibration problem is directly relevant to SASL if its camera can move relative to the body, but this paper does not validate the SASL gimbal or frame conventions.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://openaccess.thecvf.com/content/ICCV2021W/TradiCV/html/Rebello_DC-VINS_Dynamic_Camera_Visual_Inertial_Navigation_System_With_Online_Calibration_ICCVW_2021_paper.html)

## 탐색 연결

gimbal camera와 IMU의 changing extrinsic을 online 추정 — 인접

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
