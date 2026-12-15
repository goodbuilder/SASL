# 특징점 없는 녹화 재생·YOLO 입력 크기 비교

이 도구는 기존 Measurement 원본을 읽어 재현용 인덱스를 만들고, 같은 로컬
YOLO 가중치로 입력 크기별 검출 결과를 비교한다. GUI·카메라·GNSS 연결을
시작하거나 앱 설정을 바꾸지 않는다. 특징점·VLM 점 지정·새 학습은 사용하지 않는다.

## 입력과 출력

- 기본 원본: `SASL_ROOT/.local/workstation_data/recordings` 바로 아래의 canonical
  Measurement 폴더. 복사본·수정본·보정 사진을 새 독립 관측으로 세지 않는다.
- 저장 pair 이미지는 과거 검출·좌우 pair 선택을 통과한 영상이다. 원래 미검출·
  불일치로 저장되지 않은 전체 스트림 프레임을 포함하지 않으므로, 여기의 비율을
  일반 운용의 검출률·가용률이나 특정 해상도의 보편적 우위로 일반화하지 않는다.
- `--variant-root`: 선택적인 **Reverse=false 수정본**. 각 `repair_manifest.json`의
  원본 연결과 원래 픽셀/K,D가 같아야 한다. 원본과 수정본의 상대 배치를 유지한다.
- 출력은 모든 원본/수정본 입력 트리와 분리된 디렉터리를 명시한다. 기존 파일이
  있으면 조용히 덮어쓰지 않는다. 재생/검출 결과는 원본에 되써 넣지 않는다.
- 모델은 실제 존재하는 로컬 `.pt`만 사용한다. 자동 다운로드·설치는 비활성화한다.
- Python은 저장소의 `.venv/bin/python -s -B`를 사용한다. `-s`는 사용자 설치 패키지가
  정식 환경을 섞어 완성하지 않도록 하고 `-B`는 외부 소스의 bytecode 쓰기를 막는다.

아래 명령은 `apps/Workstation`에서 실행한다. `<run>`과 `<local-weight.pt>`는
해당 실행의 출력명과 실제 보유 가중치 경로로 바꾼다. 입력의 과거 절대 경로는
파일을 다시 여는 데 사용하지 않으며 repo/data-root 상대 경로를 따른다.

```bash
../../.venv/bin/python -s -B tools/feature_free_replay.py index \
  --data-root ../../.local/workstation_data/recordings \
  --variant-root '../../.local/workstation_data/recordings/김천 실험 데이터 Revers 수정' \
  --output outputs/<run>/index

../../.venv/bin/python -s -B tools/feature_free_replay.py replay \
  --index outputs/<run>/index/index.json \
  --output outputs/<run>/replay

../../.venv/bin/python -s -B tools/feature_free_replay.py benchmark \
  --index outputs/<run>/index/index.json \
  --data-root ../../.local/workstation_data/recordings \
  --variant-root '../../.local/workstation_data/recordings/김천 실험 데이터 Revers 수정' \
  --weights <local-weight.pt> --device 0 --sizes 416 640 960 1280 \
  --confidence 0.01 --iou 0.45 --warmup 3 \
  --output outputs/<run>/full
```

수정본을 사용하지 않을 때는 `index`와 `benchmark`에서 `--variant-root`를 모두
생략한다. 기본 경로 밖의 원본을 사용할 때는 각 명령에 명시적으로 `--data-root`를
전달한다. `replay`의 입력 보호 경계도 해당 root로 설정해야 한다.

## 표본 실행과 재개

`--pairs-per-session 4`는 세션마다 표적 박스 크기에 따라 균등 순위로4쌍을
선택하는 pilot이다. 기본값0은 전체 pair다. 샘플의 성능을 보고 표본을 바꾸지 않는다.
표본과 전체 실험은 서로 다른 출력 디렉터리를 사용한다.

중단된 benchmark는 같은 명령에 `--resume`을 추가한다. 모델/인덱스/코드/설치 버전/
입력 크기/임계값/표본/장치 조건이 같아야 한다. CUDA index가 같아도 GPU UUID·driver·
런타임이 바뀌면 남은 추론을 이어서 한 지연 분포에 섞지 않는다. CPU를 원하면
`--device cpu`로 새 실험을 명시한다. GPU가 막혀도 CPU로 조용히 전환하지 않는다.

원시 prediction JSONL의 마지막 쓰기가 끊긴 경우 tail을 별도 보존하고 복구한다.
완전한 마지막 JSON에 줄바꿈만 빠진 경우 구분자를 복구한다. 중간 손상, 다른 설정의
캐시, 설정 파일 없는 고아 캐시는 거절한다. 실행 환경은 atomic JSON snapshot으로
보존한다. 파생 비교표는 원시 prediction에서 다시 만들 수 있다.

출력 child symlink와 여러 hardlink를 가진 append 파일은 수정하지 않는다. 이 도구가
생성한 파일이라도 예기치 않은 중간 손상은 숨기지 않는다. 실패 후 실제 오류와 보존된
tail을 확인하고 원본 데이터와 섞지 않는다.

## 결과 파일의 의미

| 파일 | 의미 |
| --- | --- |
| `index/index.json` | 원본/수정본 source·PNG 해시, pair/방법 분모, source 계약 |
| `index/pairs.jsonl` | 정확한 frozen box/시각·원본 frame ID·canonical 기하와 명시적 누락 |
| `replay/replay.jsonl` | 방법별 저장값과 재생값, bit equality/허용차, signed depth |
| `replay/replay_summary.json` | 원본과 수정본을 구분한 재현·전방 깊이 수 |
| `full/benchmark_config.json` | 모델/자료/코드 hash, 입력/추론 조건, 재개 계약 |
| `full/execution_environment.json` | 실제 장치·정밀도·GPU/driver·설치 버전·실행 이력 |
| `full/predictions.jsonl` | 원본 픽셀 단위의 전체 검출 box·class·confidence와 추론 시간 |
| `full/pair_comparison.jsonl` | 좌우 검출/클래스/기존 box 연관·동일 기하의 출력 변화 |
| `full/comparison_summary.json` | 누락을 포함한 분모, 지연 분포, 조건부 좌표/출력 변화 |

같은 PNG 픽셀이 여러 기록에서 재사용되면 SHA로 원시 추론을 재사용한다. 원래 pair와
frame/관측 분모는 유지하고, 고유 이미지 추론 수는 별도로 공개한다.

primary 검출은 앱의 **가장 높은 confidence** 선택이다(이 실험의 class gate는 꺼짐).
원래 class나 GT 위치를 이용해 유리한 후보를 선택하지 않는다. 원래 box와의 IoU가0.1
이상인지는 사후 연관 진단이며 정답 판정이 아니다. 과거 class와 현재 class가 같은지,
좌우 class가 같은지, 같은 class 후보가 여러 개인지 따로 기록한다. 클래스가 다른
pair도 기하 진단은 남기되 correspondence 적합 결과로 승격하지 않는다.

`predict_wall_ms`는 각 이미지의 `model.predict` 앞뒤에 CUDA synchronize를 수행한
벽시계 시간이다. 파일 읽기·SHA·PNG decode는 별도다. 크기마다 warmup은 통계에서
제외하며 크기 실행 순서를 이미지마다 정방향/역방향으로 바꾼다. 이 값은 두 카메라의
네트워크·decode·queue·GUI를 포함한 운용 지연이나 실시간 FPS가 아니다.

## 좌표·정확도 경계

- box는 원본 해상도의 `(u,v)` px, 원점 좌상단·u 오른쪽·v 아래다.
- 저장 R,T는 optical RDF의 `X_right=R X_left+T`다. 오른쪽 카메라 원점은
  `C_right_in_left=-R.T@T`이며 T와 같지 않다.
- 재생 결과는 각 attempt/Method의 baseline-center FRD `[Forward,Right,Down]` m다.
  source left-camera RDF, NED, local-level 좌표와 섞어 빼지 않는다.
- 같은 frozen 기하에서 box만 바꾼 결과의 차이는 **출력 변화**다. 독립 GT 오차가
  아니며 픽셀·출력 변화가 작다는 사실만으로 정확도 향상을 주장하지 않는다.
- 원본의 역사적 Reverse 오류가 반영된 Yaw90와 검증된 수정본은 구분한다.
  뒤쪽 깊이/큰 gap/유한 결과를 보존한다. 전방 깊이 비율도 정확도 정답이 아니다.
- 현재 GT는 연결되지 않았다. 2 km·3D30 m 달성 검증, 재보정·실제 노출 동기화,
  시간축 filter와 새로운 비행시험은 이 도구의 현재 검증 결과에 포함되지 않는다.

## 소프트웨어 검증과 현재 실험

```bash
tools/run_isolated_tests.sh -q apps/Workstation/tests/test_feature_free_replay.py --tb=short
```

공식 runner의 loopback-only 네트워크 격리를 유지한다. 실제 모델 benchmark는 기존
로컬 모델과 PNG를 사용하는 별도 실행이며 카메라/기체에 접속하지 않는다.
실제 명령·결과·미검증 범위는 [변경 검증 원장](changes/20261107-feature-free-replay/verification.md),
목표와 후속 계획은 [RIS 현재 맥락](../research/CONTEXT.md)을 따른다.

## 수식 비교표를 다시 만들 때

`tools/feature_free_replay_workbook.mjs`는 완료된 `index/replay/full` 산출물에서
독립적인 XLSX 보고서를 만든다. 기존 모델이나 광선 kernel을 Excel에서 재실행하지
않으며, 검출 집계·비율·시간 통계만 live 수식으로 계산한다. FormulaMap에 원시 파일
해시·코드 위치·정확한 수식과 고정 코드 결과의 예외를 보존한다.

이 선택적 보고서 생성에만 제공된 artifact-tool Node 런타임이 필요하다. Python
재생/benchmark나 완성 XLSX 열기에는 추가 Node 패키지가 필요하지 않다. 제공된
`@oai/artifact-tool`이 있는 node_modules를 작업 위치에 임시 연결하여 실행한다.
기존 node_modules를 교체하거나 외부에서 새 패키지를 설치하지 않는다.

```bash
# FF_ARTIFACT_NODE_BIN / FF_ARTIFACT_NODE_MODULES는 제공된 런타임의 경로다.
ln -s "$FF_ARTIFACT_NODE_MODULES" tools/node_modules
"$FF_ARTIFACT_NODE_BIN" tools/feature_free_replay_workbook.mjs outputs/<run>
```

XLSX의 임시 입력 변경·복원, 원시 코드 통계와의 일치, 수식 오류와 시각 검사를
수행한다. 사용자 파일은 native Calc 검사에 직접 다시 저장하지 않고 임시 복사본을
사용한다. 새 입력 자료로 보고서를 만들 때는 모든 sheet를 다시 검사한다.
