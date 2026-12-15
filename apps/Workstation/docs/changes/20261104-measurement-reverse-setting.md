# Measurement Reverse setting — 2026-11-04

## Contract and correction

The Baseline Yaw90 UI setting is captured in new-measurement metadata. An active
measurement must use that frozen boolean for its baseline-yaw branch; later global
defaults do not change an admitted measurement. The existing UI editing guard stays
in place. Historical recordings are unchanged.

`MethodSelectionService._measurement_baseline_yaw_reverse` previously converted an
optional callback object to bool during a measurement. Production composition always
provided a function, so even a frozen `False` became `True`. Read the service-owned
frozen boolean directly and remove the unused callback port and composition binding.
No schema, coordinate contract, or resource ownership changes are needed.

## Verification

- Before the fix: the new production-composition regression failed both Reverse-off
  cases (run metadata and package snapshot); both Reverse-on cases passed.
- After the fix: UI controller apply → new measurement metadata → active measurement
  → geometry branch checks pass for both values and both metadata sources. An eastward
  baseline with north-facing yaw references selects 0° with Reverse off and 180° with
  Reverse on. Global changes after admission leave the run unchanged; idle reads use
  the newly selected global value.
- All commands below used `tools/run_isolated_tests.sh`, the repository venv, offscreen
  Qt and loopback-only networking. **145 passed**, no failures or skips:

```sh
tools/run_isolated_tests.sh -q apps/Workstation/tests/test_measurement_baseline_wiring.py apps/Workstation/tests/test_baseline_yaw90_workspace.py apps/Workstation/tests/test_measurement_methods.py --tb=short
# 97 passed
tools/run_isolated_tests.sh -q apps/Workstation/tests/test_baseline_yaw.py apps/Workstation/tests/test_baseline_yaw_alignment.py apps/Workstation/tests/test_baseline_yaw_alignment_ui.py apps/Workstation/tests/test_measurement_geometry_policy.py --tb=short
# 38 passed
tools/run_isolated_tests.sh -q apps/Workstation/tests/test_measurement_service_boundaries.py --tb=short
# 10 passed
```

Source SHA-256 after verification:

- `measurement/methods.py`: `f8cd7e93f44ea9c87b0cf0c615f4ddc1f2565c95d0590527120bf4bb17f8776e`
- `measurement/composition.py`: `591c2cb92bdc50dc5572c9ff4bdcc206909990e416ce2bc20abf1c81222f9136`
- `tests/test_measurement_baseline_wiring.py`: `ce9ad04c4758faac1f46a2a168eb224789aa33663527af6e1c9f2ea83b3de46d`

Hardware acquisition and a new field recording were not run. Restart Workstation
before the next measurement to load the corrected code. Git identity was unavailable
because the checkout's `.git` worktree target is missing; file hashes identify this check.
