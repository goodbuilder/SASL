---
색상그룹: "워크스테이션"
paper_id: "WS-087"
type: literature-paper-node
track: "Workstation"
list_status: "discovery-candidate"
review_status: "abstract and accessible method/evaluation content checked; full text not comprehensively reviewed"
review_stage: selected_sections
zotero_match_status: no_match
year: 2022
venue_year: "Remote Sensing, 2022"
title: "SST Anywhere—A Portable Solution for Wide Field Low Earth Orbit Surveillance"
doi: "10.3390/rs14081905"
source_url: "https://doi.org/10.3390/rs14081905"
summary_access_level: "selected full text"
summary_source_url: "https://users.utcluj.ro/~mmp/papers/sst.pdf"
summary_source_locator: "Author/institutional PDF abstract, hardware and synchronization sections, and discussion/results."
summary_coordinate_frames: "영상 픽셀 궤적을 적경(RA)·적위(DEC) 각좌표로 변환한다고 명시한다."
tags:
  - literature-paper
  - workstation
  - discovery-candidate
  - adjacent
---
# SST Anywhere—A Portable Solution for Wide Field Low Earth Orbit Surveillance

**출판처·연도:** Remote Sensing, 2022
**공식 출처:** [https://doi.org/10.3390/rs14081905](https://doi.org/10.3390/rs14081905)

## 논문 내용 요약

**연구 질문:** 저비용의 이동식 광시야 광학 시스템으로 저궤도 위성과 우주잔해를 현장에서 촬영하고 궤적을 산출할 수 있는가?

**방법과 평가:** DSLR·광각 렌즈, Arduino 기반 GPS 1PPS 카메라 트리거, 영상 차분으로 위성 궤적 조각을 찾고 연결하는 처리, Astrometry.net 천문 보정으로 각좌표를 계산하는 시스템을 구성했다. 검출을 TLE 예측과 비교하고 시간 동기화된 망원경 자료로 처리 성능을 점검했다.

**확인된 결과:** 실제 현장 시험에서 궤적 위치 오차는 진행·횡방향 모두 수 픽셀 수준이고 횡방향 중앙값은 약 1픽셀로 보고됐다. GPS 신호 손실에 따른 동기화 오차가 진행방향 오차를 키웠으며, 전형적인 1.5시간 관측의 처리는 약 40분이었다.

**SASL과의 관계:** GPS PPS로 카메라 노출을 맞추고 타임스탬프가 측정 오차에 미치는 영향을 평가한 사례로 참고 가능하다. 천문 추적의 각좌표 정밀도는 SASL의 UAV·지상표적 측정 성능을 입증하지 않는다.

**검토 근거:** 공식 출판사·학회 또는 저자 공개본에서 초록과 관련 방법·평가 내용을 확인했다. 전문 전체를 체계적으로 심사했다는 뜻은 아니다. [출처](https://users.utcluj.ro/~mmp/papers/sst.pdf) — Author/institutional PDF abstract, hardware and synchronization sections, and discussion/results.

## 탐색 연결

GNSS PPS 기반 camera trigger timing — 인접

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
- [[Workstation - Spatiotemporal sensor calibration|Workstation — Spatiotemporal sensor calibration]]
