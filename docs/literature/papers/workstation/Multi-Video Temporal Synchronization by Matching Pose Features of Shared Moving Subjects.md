---
색상그룹: "워크스테이션"
paper_id: "WS-036"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "publisher or official-index abstract checked; full text not reviewed"
review_stage: abstract
zotero_match_status: no_doi
year: 2019
venue_year: "ICCV Workshops, 2019"
title: "Multi-Video Temporal Synchronization by Matching Pose Features of Shared Moving Subjects"
source_url: "https://openaccess.thecvf.com/content_ICCVW_2019/papers/MCMV/Wu_Multi-Video_Temporal_Synchronization_by_Matching_Pose_Features_of_Shared_Moving_ICCVW_2019_paper.pdf"
summary_access_level: "publisher abstract"
summary_source_url: "https://openaccess.thecvf.com/content_ICCVW_2019/papers/MCMV/Wu_Multi-Video_Temporal_Synchronization_by_Matching_Pose_Features_of_Shared_Moving_ICCVW_2019_paper.pdf"
summary_source_locator: "https://openaccess.thecvf.com/content_ICCVW_2019/html/MCMV/Wu_Multi-Video_Temporal_Synchronization_by_Matching_Pose_Features_of_Shared_Moving_ICCVW_2019_paper.html"
summary_coordinate_frames: "not checked"
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - direct
---
# Multi-Video Temporal Synchronization by Matching Pose Features of Shared Moving Subjects

**출판처·연도:** ICCV Workshops, 2019
**공식 출처:** [https://openaccess.thecvf.com/content_ICCVW_2019/papers/MCMV/Wu_Multi-Video_Temporal_Synchronization_by_Matching_Pose_Features_of_Shared_Moving_ICCVW_2019_paper.pdf](https://openaccess.thecvf.com/content_ICCVW_2019/papers/MCMV/Wu_Multi-Video_Temporal_Synchronization_by_Matching_Pose_Features_of_Shared_Moving_ICCVW_2019_paper.pdf)

## 논문 내용 요약

**연구 질문:** 질문: 움직이는 카메라 여러 대가 공유 촬영한 사람의 자세 정보로 시간 오프셋을 찾을 수 있는가?

**방법과 평가:** 시점 변화에 강한 2D 인간 포즈 특징으로 동기화 네트워크 SynNet을 구성하고 SYN·SPVideo·MPVideo 데이터셋에서 실험했다.

**확인된 결과:** CVF 초록은 실제 모션 카메라 영상에서 정확한 동기화를 보고한다.

**SASL과의 관계:** 사람 자세를 이용한 영상 정렬은 SASL의 표적 영상 정합과 개념상 인접하나 카메라 시계의 물리적 동기나 성능은 검증되지 않았다.

**검토 근거:** 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다. [출처](https://openaccess.thecvf.com/content_ICCVW_2019/papers/MCMV/Wu_Multi-Video_Temporal_Synchronization_by_Matching_Pose_Features_of_Shared_Moving_ICCVW_2019_paper.pdf) — https://openaccess.thecvf.com/content_ICCVW_2019/html/MCMV/Wu_Multi-Video_Temporal_Synchronization_by_Matching_Pose_Features_of_Shared_Moving_ICCVW_2019_paper.html

## 탐색 연결

서로 다른 시야의 사람 pose로 영상 sync — 직접

## 검토 상태

- 출판사 초록을 확인했으며 논문 전문은 검토하지 않았다.
- 요약은 확인 가능한 초록·방법·평가 발췌에 한정한다. 좌표축 비교는 원문 계약이 명시된 범위까지만 기록했다.

## 시간축 비교 시 확인

원문에서 camera exposure, frame timestamp, local sensor clock, network receipt time을 구분한다. SASL의 RTCP/NTP·RTP clock-rate 관측은 host monotonic receipt time을 기준으로 하며 exposure time을 직접 측정하지 않는다.

## 연결 목록

- [[Workstation - discovery 70|문헌 목록]]




## 주제 관계

- [[Workstation - Exposure and frame timestamps|Workstation — Exposure and frame timestamps]]
- [[Workstation - Content-based video synchronization|Workstation — Content-based video synchronization]]
