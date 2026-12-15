# 여러 Solver 계산·비교·저장

같은 Method의 여러 solver를 한 번에 계산하고, 카메라 pose 후보와 표적 측정 결과를 각각 보관한다. 기존 단일 Method 실행과 후보 Apply/Revert 흐름도 유지한다. 이 문서는 현재 구현의 입력·실행 계약을 설명한다. 실제 카메라·RTK의 정확도, 시간 동기화와 현장 성능을 보증하는 문서는 아니다.

## 화면에서 실행하기

1. 운영 내부 파라미터 `K,D`를 준비하고, 기존 Capture/Import 흐름으로 native 영상과 기준 pose를 고정한다. Mountain/Cloud에는 해당 Capture에 연결된 Yaw90/GNSS 기준이 필요하다.
2. 필요하면 Optical Pose 상단 **입력 JSON 가져오기**로 추가 관측을 읽는다. 파일은 UTF-8 JSON 객체이며 최대 16 MiB다. 지원하는 값만 세션 메모리에 복사하고 파일 경로를 실행 의존성으로 저장하지 않는다.
3. 각 Method 탭에서 solver를 체크한 뒤 기존 **Solve** 버튼을 누른다. **이 Method의 모든 Solver 계산**은 체크 여부와 관계없이 그 Method의 catalog 전체를 대상으로 한다.
4. 상단 **전체 Method · 모든 Solver 계산**은 10개 Method의 catalog를 대상으로 한다. 입력이 없는 항목도 사유가 있는 결과로 남는다. 한 번의 클릭으로 일괄 실행하며 현재 구현은 하나의 background worker에서 순차 계산한다.
5. 상단 실행 표에서 Method·solver·상태·시간·사유를 확인한다. 성공한 결과는 기존 후보 목록에서 검토하고 **Apply**로 적용한다. 행 선택이나 새 계산 완료가 자동 적용을 뜻하지 않는다.
6. Measurement에서 **Representative solver**를 선택한다. **모든 결과로 비교 측정**은 같은 표적 영상 쌍에 준비된 solver 후보들을 평가한다. 기존 측정이 이미 실행 중이면 시작/중지 토글을 다시 보내지 않고 결과 표시를 갱신한다.
7. Solver 계산이 끝난 뒤 기존 측정 패키지 저장·확정 흐름으로 결과와 근거를 저장한다. 화면에서 선택한 한 행만 저장하는 방식이 아니다.

**취소**는 아직 시작하지 않은 solver를 중단 대상으로 표시한다. 이미 실행 중인 OpenCV/SciPy 호출은 반환을 기다리며 완료된 결과는 보존한다. 실행 중 다른 광학 명령·입력 가져오기는 거절하며, 계산 종료 후 다시 요청한다. 계산 종료와 화면의 `SUCCEEDED`는 정확도 검증과 다르다.

Method 탭의 개별 solver 목록은 기존 광학 7개 Method에 배치되어 있다. Checkerboard·센서 window solver는 전역 catalog와 입력 JSON으로 실행한다. 기존 라이브 Pixhawk 측정 방식은 별도로 유지된다.

Alignment에 처음 들어오면 캡처나 계산을 실행하기 전에도 Solver 목록이 표시된다. 초기 목록 조회는 영상 복사 없이 수행하며, 이후 상태 갱신이 선택한 Solver를 초기화하지 않는다.

## 전체 R,t 비교

Alignment 맨 아래의 **R,t · 전체 비교**에서 Method/Solver 설정별 결과를 확인한다.
기본 보기는 상대 Roll/Pitch/Yaw와 t의 Right/Down/Forward 성분이며,
**전체 행렬**을 켜면 3×3 R을 확인한다. **Method** 필터와 **계산값 확보만** 필터를
사용할 수 있다. 행을 고른 뒤 상세를 펼치면 설정 ID·실행 ID·입력 ID·경고와
관측/기준 DOF를 볼 수 있다. 선택은 Apply나 Solver 실행을 발생시키지 않는다.
창 폭이 부족하면 **크게 보기**로 같은 표를 최대화 창에 펼친다. 확대 중에도 갱신되고
원래 조작 화면을 비활성화하지 않는다. **기본 화면으로** 또는 창 닫기로 돌아와도
필터·선택·표 객체는 유지된다. 확대창은 별도의 계산이나 데이터 복제를 만들지 않는다.

- LIVE: 현재 Pixhawk/GNSS에서 계속 갱신하는 두 센서 기준.
- FROZEN: 고정 관측의 원래 후보 pose. 미관측 DOF의 prior 값이 포함될 수 있으며,
  Measurement에서 사용하는 새 센서 보완값을 이 표가 임의로 합치지 않는다.
- PROFILE: 현재 로드된 R,t 프로파일. 수치가 같아도 Solver·K,D 근거가 다르면 별도 행이다.
- NOT_COMPUTED/PENDING/실패·취소: 해당 설정의 상태와 사유를 표시하고 계산값은 비워 둔다.
  새 실행이 대기·실패했을 때 이전 성공값을 새 결과처럼 재사용하지 않는다.

`R`은 **왼쪽 optical RDF → 오른쪽 optical RDF**이고, `t`는 **오른쪽 optical RDF의 m**다.
`X_right = R X_left + t`를 따른다. 상대 R/P/Y는 **왼쪽 virtual FRD를 기준으로 한 오른쪽
virtual FRD 자세**로, 표시된 R을 역방향·기저 변환한 뒤 구한다. 두 절대 Euler 각의
단순 차이가 아니다. 특이점에서 R/P/Y가 비어도 행렬과 t는 확인할 수 있다.
LIVE Age는 가장 오래된 입력의 경과시간, FROZEN Age는 계산 pose 생성 후 경과시간이며 입력 센서의 측정 시각 freshness가 아니다.
현재 K,D 사용이 막혀도 과거 계산값은 BLOCKED 표시와 원래 수치를 함께 보존한다.

## 현재 catalog와 입력 조건

| Method ID | Solver ID | 입력·출력과 주요 조건 |
|---|---|---|
| `horizon_hybrid` | `tls`, `ransac_tls`, `spherical_nls` | frozen native 수평선 annotation → Roll/Pitch. Yaw·중심은 prior 유지. TLS 계열은 평면 수평선, 구면 solver는 별도 높이 필요 |
| `mountain_gnss` | `gnss_robust_lsq`, `mountain_multistart` | 같은 순서의 좌우 산 대응점 최소 4쌍과 Capture의 GNSS 기준선 → 상대 회전. 왼쪽 절대 pose는 anchor |
| `cloud_gnss` | `gnss_robust_lsq`, `wahba_svd`, `wahba_ransac` | 좌우 원거리 대응점 최소 4쌍 → 상대 회전. Wahba 계열은 원거리 시차 무시·동시 촬영·고정된 대응 구조 가정. 이동량을 관측하지 않음 |
| `terrain_pnp` | `ITERATIVE`, `EPNP`, `SQPNP`, `IPPE`, `AP3P`, `P3P`, `ROBUST_LSQ` | 알려진 NED 3D점 ↔ frozen native 픽셀. GeoTIFF의 수직 datum과 일대일 대응 필요 |
| `drone_rtk_multiview` | `RAY_LSQ`, 위 PnP 계열 | 같은 NED 원점의 드론 위치 ↔ 픽셀/광선. 좌우 각각 최소 4개, 위치·회전 추정 |
| `drone_rtk_rotation_hybrid` | `yaw_closed_form`, `rotation_ray_lsq`, `wahba_svd`, `wahba_ransac`, `robust_ray_lsq` | 드론 LOS ↔ optical RDF 광선. yaw는 각 카메라 관측 정확히 1개, 회전 LSQ는 최소 2개, Wahba/Robust 계열은 최소 4개·비평행 관측 필요 |
| `checkerboard_stereo` | `stereo_fixed_intrinsics`, `pnp_iterative`, `pnp_sqpnp`, `pnp_ippe` | 보드 좌표(m)와 좌우 native 코너. `K,D` 고정. Stereo는 최소 3개 view, PnP는 최소 1개 view |
| `pixhawk_rtk_live` | `raw_latest`, `so3_mean`, `robust_so3_mean` | 이미 장착 변환된 카메라 pose window. raw는 마지막 1개 이상, 평균은 정지 선언과 3개 이상 |
| `pixhawk_rp_gps_baseline_yaw` | `raw_latest`, `baseline_vector_mean`, `robust_baseline_vector_mean` | 같은 window와 명시적 optical baseline, ±90° 분기. 평균은 정지 구간 필요 |
| `combined_hybrid` | `explicit_dof_selection`, `so3_equal_weight` | 사용자가 선택한 기존 후보 ID·DOF. 같은 prior/원점과 호환 `K,D` 필요 |

PnP catalog는 기본 알고리즘마다 `NONE / LM / VVS` 보정을 별도 설정으로 제공한다. `ROBUST_LSQ`는 `NONE`만 제공하며 SQPNP 초기값 후 Huber 재투영 최적화를 수행한다. Drone `robust_ray_lsq`는 Wahba RANSAC consensus를 Huber unit-ray chord 손실로 보정하고, 제외된 관측도 전체 품질 지표에 남긴다.

`gnss_robust_lsq`는 GNSS 기준선 방향을 고정하고 soft-L1 초기 적합 → Sampson inlier 판정 → LM 재적합을 수행하는 기존 Mountain/Cloud 계산이다. Cloud에서도 이 항목은 GNSS 방향 제약을 사용하며, Wahba 항목과 입력 가정이 다르다.

`yaw_closed_form`은 각 카메라의 관측 1개로 prior Roll/Pitch·중심을 유지하고 yaw만 구한다. `rotation_ray_lsq`는 최소 2개의 비평행 관측으로 중심을 고정한 전체 회전 least-squares를 수행한다. 이름이 지정된 두 계산은 관측 수에 따라 서로 자동 대체되지 않는다.

`legacy`는 이전 함수 호출과 저장 자료의 호환 이름으로만 허용한다. 새 Solver 목록에는 노출하지 않는다. 과거 Drone 호출의 관측 수별 선택 동작은 유지하지만, 새 계산은 위의 명시적 Solver ID로 저장한다. 기존 기록의 ID·해시는 소급해서 바꾸지 않는다.

### 설정과 알고리즘 이름의 의미

- Method의 **Solver 설정…**은 현재 PnP의 RANSAC 사용 여부와 seed를 편집한다. 다른 solver 설정은 읽기 전용이다. seed는 비음수 signed 32-bit 정수다.
- 설정이 바뀌면 `solver_config_id`도 바뀐다. 보정 방식은 체크 목록의 별도 항목이다.
- IPPE는 평면 3D점에서만 사용한다. Direct AP3P/P3P는 정확히 4점을 요구한다. 더 큰 점 집합에서는 RANSAC을 사용한다. 점이 4개라는 공통 최소 조건만으로 모든 알고리즘이 실행 가능한 것은 아니다. 예를 들어 ITERATIVE의 비평면 초기 적합은 6개 이상이 필요할 수 있다.
- **AP3P/P3P RANSAC의 이름은 최소 가설 생성 방식이다.** OpenCV는 4개보다 많은 입력에서 최종 inlier pose를 EPNP로 다시 적합한다. 이후 LM/VVS는 별도 보정이다. 후보 warning에 `hypothesis`, `consensus_refit`, `refinement`, `residual_unit`을 저장한다.
- Direct AP3P/P3P의 다중 해는 보존하고 깊이·재투영 품질로 검토한다. 명시적 Terrain/Drone 변형은 양의 optical depth와 full-rank 조건을 적용한다.
- Cloud의 각도(rad), Mountain의 정규화 Sampson 잔차, PnP의 픽셀/정규화 재투영 잔차는 서로 같은 지표가 아니다. 숫자 크기만으로 Method 간 정확도를 순위화하지 않는다.

## 공통 입력 JSON

가져오기 허용 필드는 아래 7개다. 다른 최상위 키로 controller 설정이나 실행 명령을 주입하지 않는다.

| 키 | 내용 |
|---|---|
| `correspondences` | Terrain 좌우 `object_points_ned_m` |
| `drone_yaw` | Drone Rotation 좌우 관측 |
| `drone_rtk_multiview` | Drone Multi-view 관측과 원점/초기 중심 |
| `checkerboard_observations` | view별 보드점·좌우 native 픽셀 |
| `sensor_pose_windows` | 센서 Method별 mounted camera-pose window |
| `horizon_model` | `flat_local` 또는 `spherical_geometric` |
| `camera_height_above_reference_surface_m` | 구면 수평선의 명시적 기준면 위 높이(m) |

아래 수치는 **구조 설명용 합성 예시**다. 현장 입력으로 사용하려면 실제 관측·원점·영상 크기·보정값으로 교체한다. `K,D`, frozen frame identity와 annotation은 기존 UI가 제공한다. JSON을 읽었다고 이 선행 조건이 충족되는 것은 아니다.

### Terrain

```json
{
  "correspondences": {
    "left": {"object_points_ned_m": [[21,-1,2],[25,5,4],[31,4,0],[19,0,5]]},
    "right": {"object_points_ned_m": [[21,-1,2],[25,5,4],[31,4,0],[19,0,5]]}
  }
}
```

각 배열은 해당 카메라의 현재 frozen `ridge_polyline` 클릭 순서와 일대일 대응한다. 픽셀을 이 JSON의 별도 배열에서 임의로 대체하지 않는다. NED의 Down·GeoTIFF 수직 datum·로컬 원점 관계를 생산자가 명시해야 한다.

### Drone Multi-view

```json
{
  "drone_rtk_multiview": {
    "camera_centers_ned_m": {"left": [1,2,3], "right": [1,4,3]},
    "observations": {
      "left": [
        {"observation_id":"l1","target_point_ned_m":[21,-1,2],"observed_ray_camera_rdf":[-3,-1,20],"timestamp_alignment_verified":true},
        {"observation_id":"l2","target_point_ned_m":[25,5,4],"observed_ray_camera_rdf":[3,1,24],"timestamp_alignment_verified":true},
        {"observation_id":"l3","target_point_ned_m":[31,4,0],"observed_ray_camera_rdf":[2,-3,30],"timestamp_alignment_verified":true},
        {"observation_id":"l4","target_point_ned_m":[19,0,5],"observed_ray_camera_rdf":[-2,2,18],"timestamp_alignment_verified":true}
      ],
      "right": [
        {"observation_id":"r1","target_point_ned_m":[21,-1,2],"observed_ray_camera_rdf":[-5,-1,20],"timestamp_alignment_verified":true},
        {"observation_id":"r2","target_point_ned_m":[25,5,4],"observed_ray_camera_rdf":[1,1,24],"timestamp_alignment_verified":true},
        {"observation_id":"r3","target_point_ned_m":[31,4,0],"observed_ray_camera_rdf":[0,-3,30],"timestamp_alignment_verified":true},
        {"observation_id":"r4","target_point_ned_m":[19,0,5],"observed_ray_camera_rdf":[-4,2,18],"timestamp_alignment_verified":true}
      ]
    }
  }
}
```

광선 대신 native `pixel_uv: [u,v]`를 사용할 수 있다. 픽셀은 정확한 `K,D`로 한 번만 undistort한다. 광선의 축은 `[Right, Down, Forward]`이고 PnP에는 Forward가 양수여야 한다. `target_point_ned_m` 대신 `drone_gps`와 root의 `origin_gps`를 사용할 수 있다. GPS 객체는 기존 RTK 입력 스키마를 따른다. 배치는 가져온/누적 관측 원점을 새 live GNSS 원점으로 바꾸지 않는다.

`timestamp_alignment_verified: true`는 실제 생산자가 검증한 경우에만 기록한다. 드론 RTK 안테나와 영상에서 클릭한 지점의 lever arm, 카메라 중심과 GNSS 안테나 차이는 solver 개수로 해결되지 않는다.

### Drone Rotation

```json
{
  "drone_yaw": {
    "left": [
      {"observed_ray_camera_rdf":[-3,-1,20],"target_point_ned_m":[21,-1,2],"timestamp_alignment_verified":true},
      {"observed_ray_camera_rdf":[3,1,24],"target_point_ned_m":[25,5,4],"timestamp_alignment_verified":true},
      {"observed_ray_camera_rdf":[2,-3,30],"target_point_ned_m":[31,4,0],"timestamp_alignment_verified":true},
      {"observed_ray_camera_rdf":[-2,2,18],"target_point_ned_m":[19,0,5],"timestamp_alignment_verified":true}
    ]
  }
}
```

이 예시는 prior의 왼쪽 중심이 `[1,2,3]`인 경우다. 실제 target은 **고정 prior 중심과 같은 NED 원점**이어야 한다. 오른쪽도 같은 구조로 제공한다. `expected_los_ned` 방향을 직접 제공할 수도 있다. `yaw_closed_form`에서 target 위치를 쓰면 `camera_center_ned_m`도 필요하다. explicit 변형에서 해당 필드를 제공하면 고정 prior 중심과 일치해야 한다.

### Horizon

```json
{
  "horizon_model": "spherical_geometric",
  "camera_height_above_reference_surface_m": 50.0
}
```

구면 높이는 기준면 위 높이다. GNSS 타원체고를 자동 대입하지 않는다. 평면 TLS 계열의 catalog 설정은 `flat_local`, 구면 solver는 `spherical_geometric`을 사용한다. 영상 수평선 클릭점은 기존 annotation UI에서 제공한다. 두 endpoint를 보간해 만든 표본은 독립 관측이 아니므로, RANSAC이나 낮은 적합 잔차가 새로운 수평선 근거를 만들어 주지는 않는다.

### Checkerboard

```json
{
  "checkerboard_observations": {
    "object_frame": "board",
    "object_points_board_m": [
      [[0,0,0],[0.1,0,0],[0.1,0.1,0],[0,0.1,0]]
    ],
    "image_points_left_px": [
      [[300,220],[320,220],[320,240],[300,240]]
    ],
    "image_points_right_px": [
      [[280,220],[300,220],[300,240],[280,240]]
    ]
  }
}
```

최외곽 배열 한 항목이 한 촬영 view다. 보드·왼쪽·오른쪽 배열의 view 수와 코너 수·순서가 같아야 한다. Stereo 변형은 실제 서로 다른 보드 자세로 촬영한 view를 최소 3개 제공한다. 동일한 view를 복제해 조건을 채우지 않는다.

보드 좌표는 NED가 아니다. 축은 `[x_board, y_board, z_board]` m이며 기존 grid 생산자는 코너 열 증가를 x, 행 증가를 y, 보드면을 z=0으로 둔다. 첫 코너가 원점이고 오른손 보드 법선이 +z다. OpenCV 보드 pose는 board→optical RDF다. 상대 결과는 `X_right_RDF = R_right_from_left X_left_RDF + t_right_from_left_m`; 이를 왼쪽 NED anchor로 변환한다. 왼쪽 절대 pose를 보드로 다시 관측했다고 표시하지 않는다.

### 이미 장착 변환된 센서 window

```json
{
  "sensor_pose_windows": {
    "pixhawk_rtk_live": {
      "schema": "workstation-camera-pose-window-v1",
      "position_frame": "local_ned",
      "position_unit": "m",
      "position_axis_order": ["north","east","down"],
      "orientation_frame": "ned_from_camera_optical_rdf",
      "camera_axis_order": ["right","down","forward"],
      "origin_id": "capture-origin",
      "prior_pose_sha256": "COPY_64_HEX_FROM_ADMITTED_OBSERVATION_EVIDENCE",
      "timestamp_basis": "host_monotonic_ns",
      "stationary": true,
      "samples": [
        {
          "sample_id": "sample-1",
          "timestamp_ns": 1000000000,
          "left": {"rotation_ned_from_camera_rdf":[[0,0,1],[1,0,0],[0,1,0]],"center_ned_m":[0,0,0]},
          "right": {"rotation_ned_from_camera_rdf":[[0,0,1],[1,0,0],[0,1,0]],"center_ned_m":[0,2,0]}
        }
      ]
    }
  }
}
```

`prior_pose_sha256`의 설명 문자열은 실제 64자리 소문자 hex로 교체해야 한다. `data/context/observation_sets.jsonl`의 해당 고정 기준 `inputs.prior_pose_sha256`를 사용한다. frozen profile/prior가 준비된 상태에서 입력 부족으로 끝난 실행도 이 기준 정보를 기록한다. 기준이 바뀌면 hash를 다시 확인한다. 개발자는 `{left: _pose_mapping(priors[0]), right: _pose_mapping(priors[1])}`의 canonical SHA-256과 동일한지 확인할 수 있다. origin 이름만 바꾸거나 숫자를 재표기해서 다른 원점의 자료를 연결하면 안 된다.

이 window는 **raw Pixhawk body FRD quaternion 입력이 아니다.** 생산자가 장착 변환, optical center 보정, GPS→local NED 변환과 시간 연결을 완료한 카메라 pose다. 배치가 live telemetry를 읽어 자동 생성하지 않는다. `timestamp_basis`는 `host_monotonic_ns` 또는 `unix_utc_ns`; timestamp는 비음수 정수로 엄격하게 증가하고 sample ID는 고유해야 한다. 평균은 실제 정지 구간의 최소 3개 paired sample이 필요하다.

Baseline-yaw Method는 window를 `sensor_pose_windows.pixhawk_rp_gps_baseline_yaw` 아래에 두고 root에 다음을 추가한다.

```json
{
  "yaw90_contract": "virtual_camera_forward_yaw=atan2(east,north)+yaw90_offset_deg",
  "yaw90_offset_deg": -90
}
```

각 sample에는 `baseline_ned_m: [0,2,0]`처럼 **right optical center − left optical center**를 추가한다. sample 중심 차이와 일치해야 한다. 분기는 정확히 −90 또는 +90이며 생산자/운영자가 결정한다. baseline의 수평 성분이 0이면 yaw를 계산하지 않는다. robust window의 기본 gate는 회전 5°, 기준선 0.5 m, 왼쪽 중심 0.5 m이며 최소 3개이자 과반수의 공동 inlier가 필요하다. root의 `rotation_outlier_threshold_deg`, `baseline_outlier_threshold_m`, `center_outlier_threshold_m`로 양수 threshold를 명시할 수 있다. 배치는 실제 threshold를 solver 설정 기록에 반영한다.

### Combined

가져오기 JSON의 allowlist에는 임의의 `candidate_ids`가 없다. 기존 후보 검토 영역에서 최소 두 후보와 DOF를 선택한다. 개발자 backend payload는 다음 구조다.

```json
{
  "candidate_ids": ["existing-candidate-a","existing-candidate-b"],
  "candidate_dofs": {
    "existing-candidate-a": ["roll_deg","pitch_deg","yaw_deg"],
    "existing-candidate-b": ["north_m","east_m","down_m"]
  }
}
```

후보는 같은 명시적 prior/원점과 호환 내부 파라미터를 가져야 하며 선택 DOF는 양쪽 카메라에서 관측 가능해야 한다. `explicit_dof_selection`은 겹치는 DOF를 거절한다. `so3_equal_weight`는 전체 회전만 SO(3)에서 융합하고, 선택한 NED 중심 성분을 산술 평균한다. 부분 Euler 회전을 평균하지 않으며 공분산·정보 독립성을 주장하지 않는다.

일괄 실행은 사용자가 이미 선택한 후보를 admission 시 고정한다. 같은 배치에서 앞으로 생길 후보를 자동 선택하거나 임의 조합하지 않는다. 새 결과를 조합하려면 계산 완료 후 후보를 선택하고 Combined를 실행한다.

## 저장 계약과 식별자

| 식별자 | 구분 |
|---|---|
| `observation_set_id` | pose 배치에서는 고정한 보정 관측 묶음. 측정 평가에서는 해당 영상 쌍 snapshot hash |
| `solver_config_id` | Method·solver·실행 설정의 canonical hash |
| `batch_id` | 한 번 제출한 pose 계산 묶음 |
| pose 단계 `solver_run_id` | 특정 보정 관측으로 카메라 pose를 계산한 실행 |
| `pose_solution_id` | 성공한 카메라 pose 후보 ID |
| 측정 단계 `solver_run_id` | `evaluation:` 접두사의 영상 쌍별 평가 ID. pose 계산 실행 ID와 다름 |
| 기존 `measurement_id`, `pair_id` | 측정 패키지와 해당 표적 영상 쌍 |

같은 pose를 여러 pair에 재사용하면 `pose_solution_id`는 같고 측정 평가 ID는 달라진다. 동일 Method의 여러 설정·실행 결과를 Method ID 하나로 축약하지 않는다.

JSONL은 원본이고 Parquet·XLSX는 파생 결과다. solver 근거를 전달하는 저장은 `workstation-measurement-storage-v5`를 사용하며 다음 파일을 추가한다.

| 경로 | 내용 |
|---|---|
| `data/context/observation_sets.jsonl` | 실제 입력·좌표 계약·prior hash·원본 참조 |
| `data/context/solver_configs.jsonl` | 설정, OpenCV/SciPy 버전, 구현 source hash |
| `data/context/solver_batches.jsonl` | 요청한 실행 ID와 완료 집계 |
| `data/raw/solver_runs.jsonl` | 성공·실패·입력 부족·취소·시작/commit 실패와 시간 |
| `data/raw/pose_solutions.jsonl` | pose·관측 DOF·품질·warning·입력 참조 |
| `data/solver_results.parquet` | solver 실행의 분석용 표 |

`data/raw/method_results/{method_id}.jsonl`과 `method_evaluation_bundles.jsonl`에는 영상 쌍별 solver 평가가 저장된다. solver-aware 요청·결과·묶음은 v2 계약을 사용한다. `measurement.json`은 파일별 hash·행 수와 완전성을 기록한다. 기존 카메라·Pixhawk·GNSS JSONL과 다섯 Parquet 자료도 유지한다. `review.xlsx`는 solver 근거가 있으면 `SolverRuns`, `SolverConfigs`, `SolverSummary` 시트를 포함한다.

기존 v4 저장·v1 평가의 canonical bytes와 hash는 유지하며 reader는 두 버전을 처리한다. 확인할 수 없는 이전 solver는 `legacy_unspecified`로 표시하고 추측해 보충하지 않는다. 기존 기록을 일괄 덮어쓰지 않는다.

실행하지 않은 항목의 native 시작 시각과 계산 시간은 비어 있다. `WAITING`은 화면의 대기 상태다. `INPUT_MISSING`, `CONDITION_MISMATCH`, `DEGENERATE`, `FAILED`, `CANCELLED`, `START_FAILED`, `COMMIT_FAILED`, `ABORTED`, `STALE` 등 terminal 상태의 사유를 함께 확인한다. pose 계산 성공과 최종 삼각측량 성공은 별도다.

측정 평가의 `observation_set_id`는 해당 영상 쌍의 frozen snapshot SHA-256이며, 실제 입력은 `method_evaluation_bundles.jsonl`의 `snapshot_payload`로 연결한다. Pose 계산의 같은 이름 필드는 `context/observation_sets.jsonl`의 보정 관측을 가리킨다. 측정에서 사용한 보정 관측은 `pose_solution_id → pose_solutions → solver_run_id → observation_set_id`로 추적한다. 기존 라이브 방식의 `legacy_unspecified` 설정은 확인할 수 없는 알고리즘을 복원한 값이 아니다.

## 개발·검증 경계

- UI는 command를 전송하고 backend가 admission·설정 검증을 수행한다. `batch_admission.py`는 live 읽기를 끝낸 후 실제 계산 인자를 동결한다.
- `solver_batch.py`는 각 native 호출에 새 값 트리를 제공하고 실패를 분리한다. `solver_runtime.py`는 QThread와 취소·종료를 소유한다. 후보 등록과 ledger commit은 GUI owner thread에서 수행한다.
- 위치는 NED `[North, East, Down]` m, 회전은 `R_NED_from_camera_optical_RDF`, 광선은 RDF `[Right, Down, Forward]`다. 측정 F/R/D는 별도의 baseline-center 원점을 유지한다. 다른 원점의 좌표를 직접 빼서 위치 오차로 표시하지 않는다.
- 정확도 평가는 별도의 검증점·독립 기준값으로 수행한다. runtime solver에 검증용 ground truth를 주입하지 않는다. 센서 평균·외란점 보정이 모든 조건에서 개선된다고 가정하지 않는다.
- 관련 소프트웨어 시험은 `tests/test_optical_solver_batch.py`, `test_pnp_minimal_solvers.py`, `test_pnp_method_variants.py`, `test_drone_rotation_variants.py`, 센서/보드/Combined 및 저장·UI 회귀에 있다. 프로젝트 실행기는 `tools/run_isolated_tests.sh`이며 loopback 네트워크 격리를 유지한다. 최신 시험 결과는 해당 변경의 공유 verification ledger를 따른다.
- 실제 장비의 timestamp 정합, 장착/lever-arm 보정, 동적 구름, 장시간 계산 부하와 운영 해상도별 화면 검증은 각각 별도 근거가 필요하다. 문서에 catalog가 있다는 사실만으로 현장 검증 완료를 뜻하지 않는다.
