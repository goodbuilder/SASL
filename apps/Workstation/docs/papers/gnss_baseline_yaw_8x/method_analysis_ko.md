# 입력 고정 yaw 진단 프로토콜

## 목적과 방법 이름

`offline_frozen_selected_yaw_geometry_v1`: 기존 선택 yaw를 입력으로 주 방법의 후속 자세·삼각측량 기하를 재현하고, 두 종류의 yaw offset에 대한 출력을 조사한다. 실제 GNSS/Pixhawk 센서 오차나 GT 정확도를 추정하지 않는다. Workstation runtime 코드·설정과 원본 기록은 변경하지 않는다.

## 입력과 좌표 계약

inventory.json에 고정된 8배줌 주 분석 16세션의 방법 평가 로그만 읽는다. 1,381개 주 방법 로그의 픽셀, 내부 파라미터·왜곡, 각 카메라 roll·pitch, 선택 yaw, P1→P2 NED 기준선을 사용한다. 고정 해시와 archive root 경계를 확인한다.

- 위치 차: NED [북, 동, 아래], m.
- 자세: WXYZ 쿼터니언, PX4 body FRD → NED. 북 0°, 시계방향 yaw 양수.
- 픽셀/광선: OpenCV optical RDF [오른쪽, 아래, 전방].
- 이동량: 변경된 왼쪽 자세를 이용해 NED 기준선을 왼쪽 optical RDF로 다시 변환한다.
- 출력: attempt-local baseline_center_frd [전방, 오른쪽, 아래]와 scalar range, gap 단위 m. 원점은 왼쪽 광학 원점과 추정된 오른쪽 원점의 중점이다.

GT는 보정 또는 runtime 입력으로도 사용하지 않았다. 기존 선택 yaw 이후만 재현하며 분기 점수·선택 자체와 비교 방법 전체를 다시 계산하지 않는다.

## 검증과 통과 조건

1. 0° offset에서 기록된 거리·양쪽 깊이·gap과의 절대 차이가 각각 10⁻⁶ m 미만이어야 한다. 실제 최대 차이는 모두 0이었다.
2. 0°에서 공통 offset 모드와 오른쪽만 변경하는 모드의 결과가 같아야 한다.
3. 알려진 좌표 사례에서 yaw 0°의 body 전방은 북쪽, +90°의 전방은 동쪽으로 회전해야 한다.
4. 공통 offset에서 상대 회전 행렬이 유지되고 기준선 길이가 바뀌지 않아야 한다. 오른쪽만 변경할 때 왼쪽 프레임의 기준선 이동량이 유지되어야 한다.
5. 입력 해시가 달라지거나 좌표·단위 필드가 계약과 다르면 중단한다.

위 검사는 현재 코드의 수치·계약 재현 확인이며 현장 정확도 검증이 아니다. 코드·생성기·analysis_results·manifest 해시와 Python/NumPy/OpenCV/matplotlib 버전은 method_figures_provenance.json에 기록한다.

## 사례와 조건

- A11: 9월 10일 A군 세 세션 중 첫 세션. 시도 시계열 105개, 민감도 고정 표본 105개.
- B02: B군에서 기록이 가장 많은 세션. 시도 시계열 66개, 주 방법 0°에서 전방인 민감도 고정 표본 52개. 다른 14개는 원래 실패 분석에 유지한다.

기존 결과의 대비를 설명하기 위한 탐색적 사례이며 무작위·독립 표본 선정이 아니다. 선택 detection 기록에 지속적 표적 track ID가 없으므로 시계열의 거리 점들을 궤적으로 잇지 않는다. 로그 저장 순서와 capture 시각 순서가 달라질 수 있어 호스트 attempt 시각으로 정렬하고 최초 시각을 0으로 맞춘다. 두 방법은 같은 검출쌍의 주 방법 시각에 표시한다.

## perturbation과 평가값

δ=−2°…+2°, 간격 0.05°의 81개 값을 사용한다. 이는 임의의 탐색 범위이며 관측된 센서 불확도가 아니다.

- 공통 모드: 두 카메라의 선택 yaw에 같은 δ를 더한다.
- 오른쪽 모드: 오른쪽 yaw에만 δ를 더한다.

픽셀·내부 파라미터·왜곡·roll·pitch·NED 기준선을 고정한다. 분기를 다시 선택하지 않는다. 두 모드는 서로 다른 입력 perturbation으로, GPS Yaw 90°와 Pixhawk RTK의 실제 정확도 비교를 뜻하지 않는다.

총 25,434회 계산에서 undefined 결과는 0건이었다. offset 이후 음수 깊이가 된 유한 결과도 거리 변화와 gap 분포에 유지하고, 전방 비율은 고정 분모로 별도 보고한다. |Rδ−R0|/R0의 R0는 원래 계산값이며 정답이 아니다. 음영 P10–P90은 표본의 기술적 분포로서 신뢰구간이 아니다.

## 재현 명령

저장소 루트에서 실행한다. 검증 전용은 파생 파일을 쓰지 않는다.

```sh
python3 apps/Workstation/docs/papers/gnss_baseline_yaw_8x/build_method_figures.py --data-root ARCHIVE_ROOT --verify-only
python3 apps/Workstation/docs/papers/gnss_baseline_yaw_8x/build_method_figures.py --data-root ARCHIVE_ROOT
```

의존성: Python 3.10+, NumPy, OpenCV, matplotlib, fontconfig와 Noto CJK 글꼴. 저장소 내부의 Workstation core 및 sasl_common을 사용한다. GUI나 하드웨어를 실행하지 않는다.

출력은 figures/time_series.csv, yaw_sensitivity.csv, yaw_sensitivity_summary.csv, zero_replay_checks.csv, method_figures_provenance.json 및 PNG/PDF/SVG이다. 기존 원본을 재계산해 덮어쓰는 작업이 아니다.

Coordinate contract checked: NED → body FRD → optical RDF → attempt-local baseline_center_frd; 핵심 함수 재사용, 0° 재현 1,381건 및 방향·회전·이동량 불변 조건 검사 통과.
