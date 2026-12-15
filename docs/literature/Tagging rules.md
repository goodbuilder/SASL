---
색상그룹: "읽기안내"
type: literature-guide
track: "Cross-track"
tags:
  - literature-guide
---

# 문헌 저장소 분류 규칙

## 실제 사용 현황

2026-10-28 기준 현재 문헌 폴더에는 30종의 태그가 1,239회 사용된다. 요약이 추가된 참고문헌 노트 90개에서 오래된 citation-only를 제거했다. 대소문자가 섞였던 RTCP 태그를 rtcp로 정리했고, 한 번만 쓰이던 태그 중 일부는 정규 YAML 속성이나 반복 주제 태그로 옮겼다. `graph-overview`는 요약 Graph를 위한 화면 membership으로 추가했다.

태그는 노트 종류, 연구 트랙, 목록 상태, 연구 질문 관련도와 주제를 빠르게 찾는 표식이다. Graph 색상은 한국어 `색상그룹` 속성으로 따로 정한다. 태그만 보고 중요도나 검토 깊이를 추정하지 않는다.

## YAML 속성이 기준값

| 속성 | 기준 역할 | 예 |
|---|---|---|
| type | 노트 종류 | literature-paper-node, literature-theme, literature-comparison |
| track | 주 연구 트랙 | Simulation, Workstation, Cross-track |
| related_tracks | 보조 연구 트랙 | Workstation |
| relevance_by_track | 트랙별 관련도 | Simulation: adjacent, Workstation: direct |
| list_status | 선별·유입 목록 상태 | core-paper, discovery-candidate, reference-backfill, focused-comparator |
| review_status | 실제로 확인한 자료 범위 | abstract checked, selected sections checked, full paper reviewed |
| review_stage | 필터링용 정규 검토 단계 | metadata, abstract, selected_sections, full_text, source_limited, unclassified |
| summary_access_level | 요약 근거의 접근 수준 | publisher abstract, selected sections, indexed excerpt |
| zotero_item_key | 정확히 일치한 Zotero 라이브러리 항목의 로컬 키 | exact DOI/title match일 때만 선택적으로 기록 |
| zotero_match_status | DOI 기준 Zotero 연결 확인 상태 | matched, no_match, ambiguous, no_doi, not_checked |
| candidate_role | 연구 후보의 역할 | primary, alternative |
| comparison_role | 비교 연구에서의 역할 | closest-related-work |

태그는 Obsidian에서 빠르게 찾는 표식이다. 위 속성이 있는 경우 그 속성을 기준값으로 보고, 관련 태그는 속성과 일치시킨다. `색상그룹`은 화면 표시용 분류이며 서지·트랙·검토 상태를 대체하지 않는다. 요약이 있다는 사실만으로 전문을 읽었다고 처리하지 않는다.

`review_status`에는 실제 확인 범위와 접근 한계를 자세히 남기고, `review_stage`는 같은 정보를 필터링하기 위한 정규값으로 쓴다. `zotero_item_key`는 Zotero parent item의 canonical local-library key이며, verified inventory record 또는 DOI 우선·exact-title 후속 대조로 확인한 단일 item에만 추가한다. 일치한 paper node에는 `[Zotero 항목 열기](zotero://select/library/items/<item-key>)` Markdown 링크를 둔다. DOI는 다른 컴퓨터에서도 통하는 portable identity로 보존하고 PDF의 절대경로는 저장하지 않는다. Paper-node crosswalk의 `zotero_match_status`는 `matched`(키 기록), `no_match`(DOI와 exact title 조회 완료, 일치 항목 없음), `ambiguous`(후보의 서지 불일치), `no_doi`(DOI 없음), `not_checked`(접근 불가/조회 미실행)로 해석한다. Zotero에 새 항목을 자동으로 가져오지 않는다.

## 논문 노트에 쓰는 분류 축

| 분류 축 | 태그 어휘 | 의미와 사용 조건 |
|---|---|---|
| 노트 종류 | literature-paper, literature-theme | 노트 탐색용 표식. type이 기준값이며 comparison note는 별도 태그 없이 type으로 구분한다. |
| 연구 트랙 | simulation, workstation, cross-track | 트랙별 검색 표식이다. Graph 색상은 `색상그룹` 속성으로 정한다. `track`은 주 트랙, `related_tracks`는 보조 트랙의 기준값이다. |
| 주제 노트 종류 | simulation-theme, workstation-theme, cross-track-theme | 주제 노트를 구분하는 표식이다. 노트 type과 track을 대체하지 않는다. |
| 목록 상태 | core-paper, discovery-candidate, reference-backfill, focused-comparator | 해당 paper list에서만 붙이며 list_status와 맞춘다. citation-only는 더 이상 사용하지 않는다. |
| 질문 관련도 | direct, adjacent, baseline | 발견 목록 표에서 해당 논문에 관련도 판정을 붙였을 때만 사용한다. reference-backfill 같은 참고문헌 유입 상태에는 붙이지 않는다. 표에 판정 이유를 남긴다. |
| 주제 | gps-baseline-yaw, camera-synchronization, stereo-metrology 등 | 여러 노트를 같은 질문으로 찾을 때 붙인다. 논문 간 관계와 결론은 wiki-link와 주제 노트에 쓴다. |
| Graph overview 포함 | graph-overview | 한눈에 보는 요약 Graph에 보일 map/theme/candidate/대표 논문 노드를 선택한다. paper quality나 review depth를 뜻하지 않는다. |

기본 논문 노트는 노트 종류와 주 연구 트랙을 표시한다. 핵심·발견·참고문헌 목록 상태가 있으면 list_status를 기록하고 같은 이름의 필터 태그를 동기화한다. direct/adjacent/baseline은 발견 목록에서 관련도를 판단한 경우에만 붙인다. 두 트랙에 걸친 노트는 track에 주 트랙, related_tracks에 보조 트랙을 쓰고, 서로 다른 관련도는 relevance_by_track에 보존한다. 보조 트랙이 있는 노트에는 두 track 태그와 cross-track 의미 태그를 둔다. 공유 논문은 복합 direct-workstation/adjacent-simulation 태그 대신 relevance_by_track 값을 기준으로 삼는다.

## 허브와 그래프 색상

- paper-candidate는 아직 연구 후보인 허브 노트를 표시한다.
- 연구 후보 허브는 type: research-candidate와 주 track을 기록한다. candidate_role은 primary 또는 alternative이며, 문헌 목록 상태인 list_status는 부여하지 않는다.
- literature-map은 관계 지도와 참고문헌 네트워크 허브를 표시한다.
- reference-backfill은 직접 인용망에서 들어온 논문 노드를 분류한다. 이 그룹은 `색상그룹: 참고문헌 보강`으로 분홍색을 얻는다. `list_status`가 유입 상태의 기준값이다.
- literature-list와 literature-discovery는 30편 목록·70편 발견 목록 허브에 쓴다.
- graph-overview는 요약 Graph에 보일 index/map, theme, 선택 candidate, 대표 논문에 붙인다. 이 표식은 시각화 membership뿐이며 `list_status`, `review_status`, 논문 품질 판정을 대체하지 않는다. 전체 paper pool은 theme note와 Local Graph에서 탐색한다.
- literature-guide, existing-library, zotero, literature-provenance, technical-reference는 안내·기존 서지·출처·기술 자료 허브에만 쓴다.
- 비교 역할은 closest-related-work 같은 태그 대신 comparison_role에 기록한다. 문헌 비교 노트는 type으로 구분한다.
- 각 그래프 표시 노트에는 한국어 `색상그룹` 속성 하나를 지정한다. 값은 `시뮬레이션`, `워크스테이션`, `교차트랙`, `연구후보`, `문헌지도`, `위성항법기준선비교`, `참고문헌보강`, `서지자료`, `읽기안내`, `기술참고자료`다. 두 Vault의 그래프 설정은 `[색상그룹:값]` 검색으로 색을 지정한다.
- 기존 영어 태그는 검색, 출처, 목록 상태의 기준으로 유지한다. 기본 그래프는 목록 허브와 태그 노드를 숨기므로 선별 단계가 색 그룹을 나누지 않는다.

## 새 태그를 추가하는 기준

1. 먼저 기존 태그와 YAML 속성으로 같은 의미를 표현할 수 있는지 확인한다.
2. 구조 상태는 type, track, list_status, review_status 같은 YAML 속성에 기록하고, 기존 태그 어휘는 빠른 검색에 사용한다. 그래프 색상은 `색상그룹`으로 관리한다.
3. track에는 주 트랙만 기록하고, 관련 보조 트랙은 related_tracks에 둔다. 보조 트랙이 있으면 두 track 태그와 cross-track 의미 태그를 붙인다.
4. 관련도 태그는 발견 목록에서 해당 논문을 직접·인접·비교 기준선으로 분류한 근거가 있을 때만 붙인다. 참고문헌 유입 상태에는 관련도 태그를 요구하지 않는다.
5. 주제 태그는 반복해서 찾을 개념이거나 저장된 그래프 검색에 필요할 때 만든다. 한 번의 관찰이나 저자 주장만으로 새 태그를 만들지 않는다. `graph-overview`는 요약 화면 membership으로만 사용하고 우선순위나 review depth와 분리한다.
6. 이름은 소문자 kebab-case로 쓴다. 대소문자 변형과 동의어 태그를 만들지 않는다.
7. 새 태그를 추가하면 이 문서의 분류와 사용 예를 갱신한다. 색상 분류를 바꾸면 해당 노트의 `색상그룹`과 두 Graph 설정을 함께 갱신한다.

현재 단일 사용 태그는 허브·프로토콜·주제 Graph 표식으로만 유지한다: existing-library는 기존 Zotero 자료 허브, rtcp는 RFC 3550 프로토콜 노트, literature-provenance와 technical-reference는 각각 출처 및 표준 자료 허브, cross-track-theme은 교차 주제 Graph 표식이다. `graph-overview`는 개요에 선택된 노드에 반복 사용한다. cross-track은 보조 연구 트랙을 가진 논문을 표시한다. 그 밖의 새 단일 주제 태그는 만들지 않는다.

## 감사 시점의 상위 태그

| 태그 | 사용 수 | 해석 |
|---|---:|---|
| literature-paper | 301 | 논문 노트 |
| workstation | 213 | Workstation 트랙 |
| discovery-candidate | 139 | 70편 발견 후보 및 목록 상태 |
| adjacent | 120 | 인접 관련도 |
| simulation | 107 | Simulation 트랙 |
| reference-backfill | 96 | 참고문헌 유입 상태 |
| direct | 52 | 직접 관련도 |
| core-paper | 60 | 핵심 목록 상태 |
| graph-overview | 33 | 요약 Graph에 표시하는 노드 membership |
| baseline | 25 | 비교 기준선 |
| literature-theme | 13 | 주제 노트 |
| gps-baseline-yaw | 12 | GPS baseline yaw 집중 묶음 |
| focused-comparator | 12 | 기본 track core 목록과 분리된 focused 비교군 |
| cross-track | 8 | 둘 이상의 연구 트랙에 걸친 노드 |
| camera-synchronization | 5 | 카메라 시간 동기화 주제 |

나머지 소수 주제 태그는 기존 논문·허브의 탐색 표식이다. 의미가 모호한 legacy 태그를 새 노트에 복사하지 않는다. 필요하면 이 규칙과 실제 사용처를 함께 검토해 정규 어휘로 옮긴다.
