---
schema: modify-gui-change-state-v1
change_id: 20261107-live-drone-gnss-calibration
status: completed
mode: backend-coupled
updated: 2026-11-07
baseline_ref: null
last_completed: "Corrected live software workflow implemented;547 regressions and live-window replay passed; field limits recorded"
next_question: null
read_next:
  - docs/changes/20261107-live-drone-gnss-calibration/implementation-plan.md
  - docs/changes/20261107-live-drone-gnss-calibration/verification.md
affected_product_docs:
  - docs/ui/01_USER_WORKFLOW.md
  - docs/MEASUREMENT_RUNTIME_CONTRACT.md
blocking_questions: 0
source_changed: true
implementation_allowed: true
approval:
  state: approved
  scope: "Corrected live workflow, operator-selected Drone Pixhawk/Telemetry, save and runtime reuse"
  conditions: ["No offline primary input", "No hidden Measurement start", "No global K overwrite"]
  recorded_at: 2026-11-07
---
