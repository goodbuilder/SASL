---
색상그룹: "문헌지도"
tags:
  - literature-map
  - sasl
  - graph-overview
aliases:
  - Literature home
  - Literature vault
  - 문헌 홈
  - 문헌 저장소
---

# 문헌 저장소 — 시작점

이 페이지는 문헌 저장소의 홈이다. **고유 논문 하나는 노트 하나, 그래프 노드 하나**로 표현한다. 같은 논문이 여러 연구 그룹에 연결되면 노트를 복제하지 않고 각 그룹에 함께 연결한다.

> [!important] Vault 위치
> **권장:** SASL 저장소 루트를 Vault로 연다. 문헌 내부 노트 링크는 제목 기반으로 정규화되어 별도 문헌 Vault의 그래프에서도 연결된다. 캔버스 파일 카드와 프로젝트 외부 문서까지 함께 열려면 저장소 루트 Vault를 사용한다.

## 구조

논문 노트는 기본적으로 주 트랙별 `papers/simulation/` 또는 `papers/workstation/`에 둔다. 여러 트랙에 걸치는 논문은 노트를 복제하지 않고 `related_tracks`와 주제 노트의 링크로 연결한다. 목록·주제 허브는 이 폴더 밖에 둔다.

| 그룹 | 범위 | 진입점 |
|---|---|---|
| 시뮬레이션 | 스테레오 기하, 보정, 시차, 측정 불확실도 | [[Research relationship map#Simulation 주제 노드|주제 지도]] · [[Simulation - Multi-burst stereo|다중 관측 융합 후보]] |
| 워크스테이션 | 카메라 시각, 동기화, 시공간 보정, 현장 검증 | [[Research relationship map#Workstation 주제 노드|주제 지도]] · [[Workstation - GPS baseline yaw 90 comparison|위성항법 기준선 비교]] |
| 교차 트랙 | 두 연구 그룹을 잇는 논문과 오차 경로 | [[Cross-track - Candidate error pathways|후보 오차 경로]] · [[Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling|공유 논문 노드]] |

## 주제 지도

### 시뮬레이션

- [[Simulation - Calibration and geometry|보정과 기하]]
- [[Simulation - Matching and disparity uncertainty|매칭과 시차 불확실도]]
- [[Simulation - Long-range and UAV stereo|장거리·UAV 스테레오]]
- [[Simulation - Measurement uncertainty and validation|측정 불확실도와 검증]]
- [[Simulation - Error correction and observation fusion|오차 보정과 관측 융합]]
- 후보 연구: [[Simulation - Calibration observability|보정 관측성]], [[Simulation - Multi-burst stereo|다중 관측 융합]]

### 워크스테이션

- [[Workstation - Camera clock and stream timing|카메라 시계와 스트림 시각]]
- [[Workstation - Exposure and frame timestamps|노출 시각과 프레임 시각]]
- [[Workstation - Content-based video synchronization|영상 내용 기반 동기화]]
- [[Workstation - Network clocks and acquisition|네트워크 시계와 데이터 수집]]
- [[Workstation - Spatiotemporal sensor calibration|시공간 센서 보정]]
- [[Workstation - Field timing validation|현장 시간 검증]]
- 집중 묶음: [[Workstation - GPS baseline yaw 90 comparison|위성항법 기준선 비교]], [[Workstation - Wang and Souza reference network|참고문헌 네트워크]]

### 교차 트랙

- [[Cross-track - Candidate error pathways|후보 오차 경로]] — 가능한 오차 경로를 우선순위 없이 비교한다.
- [[Development and Evaluation of a UAV-Photogrammetry System for Precise 3D Environmental Modeling|공유 논문]] — 두 트랙이 함께 연결하는 단일 논문 노드.

## 논문 노드와 색상

2026-10-28 추가: GPS baseline yaw90 집중 비교군을 12편으로 확장하고 Happ 2024 (WS-200), Bottalico 2025 (WS-201)를 연결했다. 두 새 노트의 Zotero 상태는 `not_checked`이며 기존 crosswalk 집계에 포함하지 않는다.

- 현재 저장소에는 **303개의 고유 논문 노드**가 있다. 기본 두 트랙 목록은 200행이지만 UAV 사진측량 논문 한 편을 공유하므로 고유 노트는 199개다. GPS 기준선 비교 묶음은 새 노트 11개를, Wang–Souza 참고문헌 묶음은 새 노트 90개를, Camera–IMU 관측성 focused comparator는 새 노트 3개를 더한다.
- 2026-10-28 검토 단계 집계: `abstract` 150, `selected_sections` 146, `full_text` 2, `source_limited` 4, `unclassified` 1. 이 상태는 `review_stage`에 정규화하고, 확인한 절·접근 한계는 `review_status`에 유지한다.
- 기존 301개 노트에 대한 같은 날 Zotero crosswalk는 `matched` 61, `no_match` 192, `no_doi` 48, `ambiguous` 0이다. 정확한 local item key 61개에는 paper note에서 Zotero를 여는 링크가 있다. DOI와 title이 충돌했던 후보는 공식 제목을 대조해 정리했다. Zotero 항목 자체는 수정하지 않았다.
- 각 논문 노트에는 서지·출처·관계와 확인 가능한 초록 또는 방법·평가 발췌의 간결한 요약을 둔다. `검토상태(review_status)`는 실제 확인 범위를 표시하며, 초록 요약을 전문 검토로 보지 않는다. 그래프 색상은 선별 단계가 아니라 연구 그룹을 따른다.
- 색상: 시뮬레이션 파랑 `#3B82F6`, 워크스테이션 주황 `#F97316`, 교차 트랙 회갈색 `#A67F7A`, 연구 후보 금색 `#FCB324`, 문헌 지도 보라 `#8B5CF6`, 위성항법 기준선 비교 연녹색 `#A6B981`, 참고문헌 보강 분홍 `#EC4899`, 서지 자료 회색 `#64748B`, 읽기 안내 청록 `#14B8A6`, 기술 참고자료 하늘색 `#0EA5E9`.
- 각 노트에는 한국어 `색상그룹` 속성 하나를 둬 서로 겹치지 않게 분류한다. 기존 영어 태그와 트랙 메타데이터는 검색·호환성을 위해 보존한다.
- Overview Graph는 `graph-overview` 표식이 있는 33개 map/theme/candidate/대표 논문 노드만 표시한다. 이 표식은 시각화 membership이며 논문 평가·선별 등급이 아니다. 전체 문헌은 각 주제 노트와 Local Graph에서 이어서 탐색한다.

## 시각화와 읽기

- [[Research relationship map|문헌 관계도]] — 주제 관계를 한눈에 보는 지도. Graph 뷰도 이와 같은 33개 개요 노드로 시작한다.
- [[Literature relationship board.canvas|문헌 관계 캔버스]] — 세 그룹으로 정리한 선택 주제·후보 지도.
- [[Reading guide|읽기 안내]] — 논문 검토 상태, 읽기 기준, 좌표·시간 계약 안내.
- [[Tagging rules|분류와 색상 규칙]] — YAML 속성, 탐색 태그, 한국어 그래프 그룹의 사용법.
- [[apps/StereoWIRIS/docs/COORDINATE_CONTRACT|측정 좌표 계약]] — 프레임, 축 순서, 공개 데이터 계약.
- [[Zotero collection status|Zotero 서지 상태]], [[Existing Zotero stereo references|기존 Zotero 문헌]], [[Technical references|기술 참고자료]].
- 프로젝트 홈: [[docs/PROJECT_INDEX|SASL 프로젝트 홈]].
