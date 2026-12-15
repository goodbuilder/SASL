# UI

기존 Qt Designer와 CameraPreviewPair를 재사용하며 카메라/YOLO worker를 복제하지 않는다. 영상은 선택된 과거 Measurement pair 표시와 무관하게 live signal을 구독한다. 수치 오차는 표시된 동일 pair/model/time의 값이며 현재 영상 픽셀에 무조건 대응한다고 말하지 않는다. source/계수/상태는 고정 높이·줄임표·툴팁,250ms 표시 합치기로 preview/focus/스크롤을 보존한다. 훈련잔차와 새관측 오차는 별도. 주요 Start/Stop/Save와 live preview/오차는 작은 실제 창에서 확인하며 상세 근거는 접는다.
