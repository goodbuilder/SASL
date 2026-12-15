# 실시간 Drone GNSS 보정

확정한 사용자 결과: 좌우 라이브 화면/객체인식을 보면서 실제 드론을 여러 위치로 움직인다. Drone Pixhawk/Telemetry의 비행 드론 GNSS와 동일 검출 프레임·시각의 픽셀을 실시간 누적하고, 보정 모델과 이후 새 관측의 GNSS 기준 위치/거리 오차를 표시한다. 종료 후 한 파일로 저장해 새 Drone GNSS Calibrated Method에서 사용한다. 사용자는 실시간 흐름을 확인했고 GNSS 입력은 Drone Pixhawk/Telemetry로 명시했다. 기존 진행 승인은 이 수정된 흐름에 적용한다. 오프라인 Measurement 폴더/BIN 가져오기 화면은 거절되어 롤백됐으며 다시 도입하지 않는다.

Calibration의 새 실시간 탭: Start/Stop/Save 상단, 지속적 좌우 live preview, GNSS 출처/fix/age/FROZEN·수집수·새관측오차 표시. 시작은 기존 카메라 소유자의 검출 소비자를 빌리며 일반 Measurement나 기록을 숨은 선행조건으로 만들지 않는다. 이미 안정된 Measurement가 검출 중이면 수동소비하며 종료도 그 작업을 멈추지 않는다. 종료 시 본인이 획득한 모드만 복원하고 이후 사용자 변경은 존중한다.
