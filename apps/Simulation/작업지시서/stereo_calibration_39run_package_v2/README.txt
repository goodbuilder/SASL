작업지시서 v2  교정·검증 전체39회 신규 수행

사용자 확정: 전체39개 새 Gazebo 비행. 이동속도5m/s와20°경로 유지. 하강 상한2.0m/s를 정식 실행에서도 요청·독립 확인. 새 영상의 새MC100 교정 결과 작성, 기존MC100은 비교 기준으로 보존.
이 패키지 작성 세션에서는 SITL/preflight/비행/새교정을 실행하지 않았다.

읽는 순서
01_작업지시서_v2.pdf 또는 같은 내용의txt
02_Codex_시작프롬프트.txt
03_experiment_spec_v2.json / 04_run_manifest.json
05_execution_readiness.json / 06_source_manifest.json
08_명령_참고.txt

중요: 문서가 준비된 것과 실제 프로그램이 v2를 실행할 준비가 된 것은 다르다. 현재정식2.0전달경로와전용18600분석범위는구현이필요하다. 문서버전2.0을runtimeprotocol인자로자동전달하지않는다.

문서만 검사: Python으로07_validate_package.py 실행. --check-live-sources를추가하면작성당시소스hash와현재파일도대조한다. 이검사기는시뮬레이터를실행하지않는다.
SHA256SUMS는패키지무결성기준이다. 실행근거는새세션의별도검증원장에남기고이패키지의과거상태를성공으로덮어쓰지않는다.
