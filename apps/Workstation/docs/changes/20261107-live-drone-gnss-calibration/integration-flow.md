# 요청 경로

사용자 Start→source/카메라 기준 검사→기존 detector 소비자 acquire→GPS/pair read-only events→bounded immutable capture set→1개 CPU fit→model version→이후 새 관측 reference→Stop/drain→Save→명시적 Use→method-specific frozen K,D/R,t→일반 삼각측량/기록. 소스 epoch 변경/중복/오래된 입력/공백/늦은 결과를 시험한다. 새 수집/fit 실패는 기존 active 파일을 지우지 않는다.
