# MATLAB 결과 패키지

MATLAB에서 이 폴더를 Current Folder로 선택하고 `run_all`을 실행합니다.
`figures/`에 기준 경로, A/B/C 비교, 경로별 비교, RPY/YAW 짝 비교,
민감도 그래프를 PNG·PDF·FIG로 저장합니다. 모든 방법과 실패 행을 원본 데이터에 보존합니다.

```matlab
run_all
T = load_sweep_data('evaluation_metrics');
S = load_sweep_data('main_summary');
F = load_sweep_data('sensitivity_evaluation_metrics');
```

Python에서 파일을 만드는 명령(저장소의 Simulation 폴더 기준):

```bash
../../.venv/bin/python scripts/export_sweep_matlab.py
```

`data/`가 옆에 있는 내보낸 패키지에서 실행해야 합니다. 소스 `scripts/matlab/`
폴더 자체에는 결과 데이터가 없습니다. MATLAB R2019b 이상을 대상으로 작성했으며
추가 Statistics Toolbox는 사용하지 않습니다. 이 환경에 MATLAB/Octave가 없어
MATLAB 실행·렌더링 검증은 수행하지 못했습니다.

MATLAB에서는 `load`로 MAT 파일을 읽고 `table`로 열을 조립합니다.
텍스트 열은 파일 크기를 줄이기 위해 1부터 시작하는 정수 코드와 dictionary로
저장했고 `load_sweep_data`가 string 열로 복원합니다.
참조: [load](https://www.mathworks.com/help/matlab/ref/load.html),
[table](https://www.mathworks.com/help/matlab/ref/table.html),
[print](https://www.mathworks.com/help/matlab/ref/print.html).

검증은 MAT 재로딩 후 전체 숫자/코드/사전/행 수 대조, 두 yaw 계열과 두 표본 범위의
24개 주 비교 집계 대조, 기준 경로 ENU 좌표 대조입니다.
`export_verification.json`에 결과와 원본 SHA-256을 남깁니다.

- 분석 버전: analysis_9cfd7c6cd10b, 원본 유효 비행 39회, 오프라인 MC 100회.
- world ENU 축 순서: `[east,north,up]`, 위치·오차 단위 m. optical RDF나 NED로 변환하지 않습니다.
- `reference_paths.mat`은 계획 기준 경로이며 실제 비행 추적과 구분합니다.
- 기존 yaw/GPS yaw90, all_data/matched_200을 분리합니다.
- 누락 숫자는 NaN, 실제 0은 0입니다. 실패 이유·상태·비교 불가 행을 그대로 보존합니다.
- 그래프 평균은 유한한 case별 RMSE의 평균입니다. 전체 프레임을 합친 RMSE와 다릅니다.
- 그래프에서 제외된 비유한/비교 불가 case는 분모와 함께 집계 CSV에 기록합니다.
- MC 반복을 독립적인 실제 비행 반복으로 해석하지 않습니다.
- RTK/IMU는 합성 관측이며 수치형 합격 기준은 없습니다.

Coordinate contract checked: world ENU fields/reference paths preserved; no coordinate transform; MAT roundtrip and saved-summary reconciliation.
