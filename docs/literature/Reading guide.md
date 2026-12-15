---
색상그룹: "읽기안내"
tags:
  - literature-guide
  - sasl
---

# 문헌 해석 사전 읽기 안내

이 노트는 후보 논문과 저장소 결과를 함께 읽기 위한 안내다. 개별 paper node에는 서지·출처·주제 관계와 접근 가능한 초록 또는 방법·평가 발췌의 간결한 요약이 있다. 요약의 접근 범위와 Full-text 검토 여부는 각 노트의 review_status와 summary_access_level을 확인한다.

목록 집계에는 정규화된 `review_stage`를 사용하고, 실제로 어디까지 읽었는지는 자유 설명형 `review_status`와 `summary_source_locator`에서 확인한다.

| review_stage | 사용 조건 |
|---|---|
| `metadata` | 서지 정보만 확인 |
| `abstract` | 초록을 확인했고, 관련 방법·결과 절은 확인하지 않음 |
| `selected_sections` | 방법·결과·한계 등 지정 절이나 발췌를 확인; 전문 전체 검토를 뜻하지 않음 |
| `full_text` | 전문의 주장·방법·실험·한계를 검토 |
| `source_limited` | 출판사 접근 실패, 미러/색인 발췌 등 원문 범위가 제한됨 |
| `unclassified` | 기존 노트에 확인 범위가 구조화되어 있지 않거나 분류 근거가 불명확함 |

Zotero 교차 연결은 DOI로 먼저 확인하고, exact title 검색을 보조로 쓸 때는 제목·저자·연도와 Zotero record DOI를 대조한다. 정확히 일치한 항목에만 `zotero_item_key`를 기록하고, `zotero_match_status`에는 실제 lookup 결과를 둔다. Obsidian에는 Zotero 첨부파일의 기기별 절대경로를 저장하지 않는다.

Vault 분류 표식은 [[Tagging rules]]에 정리했다. 논문 종류, 연구 트랙, 목록 상태, 실제 검토 범위는 YAML 속성을 기준으로 읽고, 태그만으로 논문 중요도나 검토 깊이를 판단하지 않는다.

## 먼저 구분할 검토 상태

- **Metadata verified:** 제목·저자·연도·venue·DOI를 publisher/공식 proceedings에서 확인.
- **Abstract checked:** 초록 수준에서 목적과 주장을 확인. 방법·실험의 세부 판단에는 부족하다.
- **Sections checked:** 방법, 결과, 한계 등 관련 절을 읽고 절/표/그림 위치를 기록.
- **Full paper reviewed:** 전문을 검토하고 주장·방법·실험·한계와 우리 후보와의 관계를 평가.

초록만 읽은 문헌은 “전문 리뷰 완료”로 쓰지 않는다. 저자가 주장한 novelty와 우리 비교 결과도 별도 항목으로 남긴다.

목록의 `core`와 `discovery`는 선별 tier이고, `Metadata verified`/`Abstract checked`/`Sections checked`/`Full paper reviewed`는 읽기 상태다. `core`에 있다는 이유만으로 전문 검토를 가정하지 않는다.

세 분류 축은 서로 독립이다: `core/discovery`는 선별 tier, 발견 목록의 `직접/인접/기준선`은 연구 질문과의 관련도, 개별 노트의 metadata/abstract/sections/full-paper 상태는 읽기 깊이다. Core 표의 `SASL과의 연결` 문장은 선별 이유를 간단히 적은 것이며, discovery 표의 직접/인접 태그와 동일한 정규 분류는 아니다.

저널·출판사 이름 하나로 논문을 일괄 승격하거나 제외하지 않는다. 논문별로 연구 질문과의 직접성, 방법과 데이터, 독립 기준값·검증, 재현 가능성, 실제 확인한 원문 범위를 기록한다. 출판사 정보는 서지 메타데이터이며 `core-paper`의 자동 기준이 아니다. 관련성은 높지만 검토가 얕거나 근거가 제한된 논문은 후보·비교군에 두고 review 상태를 분리한다.

## 발견 후보 풀을 다루는 순서

분야별 100편은 핵심 30편과 추가 발견 후보 70편의 합이다. 먼저 [[Simulation - discovery 70]] 또는 [[Workstation - discovery 70]]에서 직접 관련 후보와 인접 후보를 나누고, 논문 질문에 맞는 subset을 고른다. 후보 페이지는 서지·초록 확인용이며 전문을 읽은 논문 수로 계산하지 않는다. 전문 검토가 진행되면 각 논문 노트의 상태를 `Sections checked` 또는 `Full paper reviewed`로 갱신한다.

## Simulation 논문을 읽을 때

### 기하와 좌표

Rectified parallel stereo에서 left-u minus right-u를 양수 disparity로 정의하면 기본 관계는 `z = f_px B / d_px`다. `z`는 OpenCV optical RDF의 양의 Forward 방향 깊이(m), `B`는 baseline(m), `f_px`는 pixel 단위 초점거리, `d_px`는 pixel 단위 disparity다. 작은 disparity 오차의 깊이 영향은 `δz ≈ -(z²/(f_px B))δd`이므로 먼 거리에서 subpixel disparity error가 더 큰 거리 오차를 만든다. 이 관계는 이상화된 기본식이며, 렌즈 왜곡·축 정렬·카메라 자세 오차까지 설명하지는 않는다.

Simulation 후보의 correction output은 stereo-center OpenCV optical RDF `[right, down, forward]` metres다. Public StereoDistance topic은 별도 `FRD+range` `[forward, right, down, range]` contract다. 논문에서 이 이름과 순서를 서로 바꾸어 쓰지 말고 producer의 명시적 변환을 따른다.

### 방법과 평가 지표

- `7×3`은 7 bursts 각각에서 3개 image observations를 모아 총 21개 관측을 쓴다는 뜻이다.
- `trimmed mean`은 평균 전에 양쪽 꼬리의 일정 비율을 잘라 outlier 영향에 덜 민감하게 하는 요약값이다.
- Calibration-time train truth로 disparity residual을 적합하고, runtime에는 fused measured disparity와 corrected RDF point만 넣는다. Train/evaluation truth와 runtime observable 입력을 분리해서 읽는다.
- Range RMSE는 거리 오차를 크게 벌점 주는 평균 지표다. Position RMSE는 3D 위치 벡터 오차다. `target-window max abs error`는 지정한 목표 거리 구간의 최악 편차다.
- `STRICT_PASS`는 해당 실험이 사전에 정의한 gate를 통과했다는 뜻이다. 실제 카메라 정확도나 다른 연구의 검증 기준 통과를 뜻하지 않는다.

### 권장 읽기 순서

1. [[Existing Zotero stereo references]]의 Hartley–Sturm triangulation을 통해 두 ray와 픽셀 잡음의 관계를 확인.
2. [[A data-fusion approach to motion-stereo]]으로 시간 관측 융합의 기존 접근을 확인.
3. [[Learning the Distribution of Errors in Stereo Matching for Joint Disparity and Uncertainty Estimation]]에서 disparity uncertainty를 평가하는 방법 확인.
4. 가장 가까운 비교 대상으로 [[Revisiting Stereo Triangulation in UAV Distance Estimation]]을 읽고 데이터, correction 위치, label/ground-truth, held-out 조건을 비교.
5. [[VDI - VDE 2634-1 Performance Evaluation Tests and Systematic Errors in Passive Stereo Vision Systems]]와 [[Estimation of measurement uncertainty in stereo vision system]]를 통해 systematic calibration error 검출과 실제 측정 uncertainty 검증 절차를 비교.
6. [[Simulation - Multi-burst stereo]]의 결과표와 novelty 가설을 원 실험 보고서에 대조.

## Workstation 시간 동기화 논문을 읽을 때

### 시간 기준

- **RTCP/NTP:** Sender Report에 기록된 wall-clock 계열 시각.
- **RTP media clock:** 영상 stream tick과 rate.
- **Host monotonic:** 수신 시각을 재는 단조 증가 host clock.
- **Exposure time:** 센서가 실제 빛을 모은 시각. RTCP Sender Report의 NTP timestamp를 exposure timestamp라고 가정하지 않는다.

RFC 3550은 RTCP Sender Report에서 NTP와 RTP timestamp를 같은 report time에 대응시키는 방식을 설명한다. 저장소의 30분 probe는 NTP→host monotonic, unwrapped RTP ticks→host monotonic을 따로 회귀한 다음 Right−Left rate 차이를 비교한다.

`ppm`은 상대 rate의 parts per million이다. `δt_ms ≈ Δrate_ppm × duration_s / 1000`으로 drift 규모를 가늠할 수 있다. 예를 들어 16.6 ppm이 1,800초 유지되면 약 29.9 ms다. 이 계산은 대략적인 일관성 확인이며, report에 기록된 실제 offset 변화와 두 방법의 회귀 추정치를 동일한 통계량으로 취급하지 않는다.

**Offset과 drift는 다르다:** 시작 시의 약 3초 상대 phase offset과 관측 중 약 31 ms 변한 relative drift는 별개다. Clock-rate 일치만으로 image exposure 동기화나 3D triangulation accuracy를 증명할 수 없다.

### 권장 읽기 순서

1. [[RFC 3550 - RTP and RTCP]] §6.4.1에서 Sender Report의 NTP/RTP 대응 의미를 확인.
2. [[GNSS-based Time synchronisation of Stereo Images]]에서 GNSS trigger·LED·exposure latency 측정과 drift 문제를 확인.
3. [[A Stereo Synchronization Method for Consumer-Grade Video Cameras to Measure Multi-Target 3D Displacement Using Image Processing in Shake Table Experiments]]에서 image/reprojection 기반 sub-frame correction을 확인.
4. [[Subframe-Level Synchronization in Multi-Camera System Using Time-Calibrated Video]]와 [[Sub-frame timestamping of a camera network using a coded light signal]]을 비교해 video-content 기반 time mapping과 coded-light timestamp reconstruction을 구분.
5. [[RocSync - Millisecond-Accurate Temporal Synchronization for Heterogeneous Camera Systems]]에서 exposure-window reading, affine offset/drift, hardware reference 검증을 확인.
6. [[Workstation - Camera clock drift]]의 단일 30분 결과와 재현성 한계를 읽고, actual exposure/triangulation 측정을 추가해야 하는 이유를 점검.

## 각 paper note에 남길 리뷰 근거

전문 리뷰라고 기록하려면 다음을 논문에서 직접 확인해 남긴다.

- 연구 질문과 저자의 핵심 주장.
- 데이터, 장비, 조건, 비교군, train/validation split.
- 주장에 연결되는 결과 수치와 page/section/table/figure locator.
- 실패 사례, 데이터 누락, 평가 범위와 재현 한계.
- 가까운 선행 연구와 겹치는 부분, 실제로 다른 부분.
- 어떤 결과가 우리 가설을 지지하거나 약화하는지.

