# 39회 sweep 그림 수업 — 재현 근거

분석 ID: `analysis_9cfd7c6cd10b`. 그림은 `figures/01`부터 `06`까지 순서대로 읽습니다.
원본 캠페인과 분석 산출물은 읽기 전용으로 사용했습니다.

## 예제 입력·단위

- 세계 위치 ENU `[east,north,up]`, m. 카메라 광학 좌표 RDF `[right,down,forward]`, m.
- 카메라 L=[-12.5, 0.0, 0.1], R=[12.5, 0.0, 0.1], baseline=25.0 m.
- f=8241.646774127139 px, c=(640,360) px. 광축은 북쪽에서 상향 20°.
- 손계산용 P=[0.0, 400.0, 145.68809370648094] m. 원래 경로의 `up=N*tan(20°)`보다 0.1 m 높은 광축 중심 예제입니다.
- 정확한 투영 픽셀을 생성했으며 검출/센서 오차는 0인 이상적 예제입니다.

## 손계산과 동결 코드 비교

1. Z=N/cos(20°)=425.671108990365 m, optical right=±12.5 m, down=0.
2. uL=640+f*12.5/Z=882.019208024102 px.
3. uR=640-f*12.5/Z=397.980791975898 px, vL=vR=360 px.
4. d=uL-uR=484.038416048204 px.
5. Z=f*25/d=425.671108990365 m.
6. N=Z*cos(20°)=400 m, U=0.1+Z*sin(20°)=145.688093706481 m, E=0.
7. `triangulate_stereo_pixels` 출력=[-1.4666751243177403e-15, 400.00000000000006, 145.68809370648097] m, 최대 절대 오차=5.68e-14 m.

평행한 동일 자세 카메라에서만 위 시차 축약식이 적용됩니다. 실제 G1이나 서로 다른 자세는 회전 행렬과 두 영상 광선을 사용하는 원래 코드로 계산합니다.

24개 합성 점으로 실행한 동결 A/YAW_ONLY 교정: 시작 yaw L=+0.3°, R=-0.25° → {'left': 0.0, 'right': 0.0}, 상태 CONVERGED.
정답은 양쪽 0°입니다. 이는 이상적 예제 검증이며 실제 캠페인의 C 결과나 실장비 성능을 검증하지 않습니다.
원래 A optimizer의 `max_nfev=500`을 그대로 사용했습니다.

## 개수 검산

G0=25×7×100×2=35000, G1=6×100×2=1200, GPS=31×100×2=6200.
합계 42400. 교정 결과 42400×9=381600. OFAT=25×10×100×2=50000.
실제 비행은 유효 39개, 전체 attempt 54개(기술 실패 15개 보존).

## 실행

프로젝트 환경에서 `MPLCONFIGDIR=/tmp/sweep-teach-mpl python3 docs/learning/sweep-39-mc100/build_lesson.py`.
HTML/JS는 `index.html`, `lesson.js`. 함수 실행·입출력·소스 SHA-256은 `example-evidence.json`.
PNG/SVG는 같은 계산값으로 생성했으며 figure 1은 보관된 기준 경로 JSON을 사용합니다.

Coordinate contract checked: world ENU positions, optical RDF pixels/rays, R_WC; frozen solver projection/triangulation and 24-point A/YAW_ONLY fixture.
