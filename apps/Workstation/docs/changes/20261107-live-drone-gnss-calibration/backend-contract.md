# 계약

실시간 입력: 선택된 비행 Drone Pixhawk/Telemetry GPS1; 확인된 MAVLink 기체/컴포넌트/endpoint/connection generation. 위치 WGS84 lat/lon+MSL와 local NED [North,East,Down] m, 카메라 optical RDF [Right,Down,Forward] m, native pixel[u,v]px. 공통 host-monotonic RECEIVE 시각을 쓰고 지연을 세션 추정한다. GPS UTC/노출 시각 검증으로 승격하지 않는다. NED 수평은 WGS84 곡률, Down은 MSL 차이이며 MSL을 타원체고로 대입하지 않는다.

카메라 위치는 시작 P1/P2 GNSS로 고정한다. 좌우 회전3+초점배율1+지연1을 같은 순수 joint solver에서 추정. 앞60% 훈련/뒤40% 평가와, 이전에 완료된 모델로 이후 새 관측을 평가하는 reference를 구분. 참조에는 정확한 pair/frame/model/time/age를 담는다.

자원 예산: 기존 검출/카메라를 공유하고 추가 GPU worker 없음. CPU fit 하나, 최대 요청 하나를 최신 상태로 합침.2초 간격/관측4개 증가 후 fit;20쌍(훈련12/검증8), 관측 중 기체변위1m는 진입 예산이며 정확도 통과 기준이 아니다. 관측512, GNSS16384, pending128, preroll/후행지지1.5초, GNSS age2초/보간공백1초 예산. 취소는 반복/샘플 경계에서 협력적으로 처리한다.

소스/카메라 generation·식별/줌/해상도 변경은 과거 입력과 섞지 않는다. 지연/검출누락은 표시하고 영상을 막지 않는다. trial 모델은 측정에 조용히 적용하지 않으며 파일의 명시적 사용으로만 새 Method에 연결한다. Runtime은 대상 GNSS가 필요하지 않다. 보정 파일 자체 K,D/R,t와 ID/hash를 동결해 사용하며 기존 Method의 global K는 변경하지 않는다.
