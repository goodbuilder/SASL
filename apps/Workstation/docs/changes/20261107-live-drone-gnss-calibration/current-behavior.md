# 기준

앞선 잘못된 오프라인 구현은 원본22파일 해시 일치 복원·신규12파일 제거 및166개 회귀로 롤백 확인됐다. 이번 기준은 그 원본이다. 기존 Workstation의 Git pointer는 사라진 worktree를 가리켜 status 조회가 불가하다. 원본/해시를 이번 implementation/live-drone-gnss/backups에 보존한다.

카메라 검출은 _update_detection→공유 coordinator→_poll_detection_pairs로 흐른다. 별도 coordinator poll은 하지 않는다. Drone Telemetry GPS는 sensor_presentation_controller._update_gps에서 latest_gps['drone']에 들어오며 host-monotonic 수신 시각과 source/generation 근거를 보존한다. 기존 start_yolo는 Measurement/기록 시작과 결합돼 있어 보정용 소비자 경로를 분리한다.
