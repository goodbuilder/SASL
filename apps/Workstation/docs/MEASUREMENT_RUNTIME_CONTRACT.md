# Current Measurement runtime contract

This is the current contract for Run ownership, method execution and explicit recovery.
Historical Change Log entries describe earlier behavior. The recording schema owns field-level
coordinates. Existing geometry, units and timestamp meanings remain unchanged; optional solver-aware schemas are described below.

## Run ownership

`workstation_core/measurement_run.py` is the Qt-free owner of state, generation, frozen metadata,
source membership and last-run identity. The UI adapter publishes compatibility projections;
modifying those projections cannot change lifecycle decisions. Camera owners publish source facts.

Start reserves `STARTING` before optional recording callbacks, rejects duplicate/reentrant Start,
and moves to `RUNNING`. Stop releases admission to `IDLE` before optional persistence and teardown.
Old-generation completion cannot retire a new Run. Storage failure, missing telemetry or unverified
MAG selection do not gate observation. MAG state is recorded as advisory evidence.

## Frozen evidence

Pair/request/outcome/bundle nested mappings and arrays have immutable ownership. Public exports
return detached JSON objects/arrays. External aliases cannot change source evidence or hashes.
Canonical v1 JSON bytes and hashes remain compatible. Solver-aware v2 request/outcome/bundle records add explicit Method/config/run/input/pose identity and permit multiple variants under one Method. Replay uses the recorded inputs, not newer settings or sensors.

## Method execution

The registry contains ten method IDs: `pixhawk_rtk_live`, `pixhawk_rp_gps_baseline_yaw`,
`checkerboard_stereo`, `horizon_hybrid`, `mountain_gnss`, `drone_rtk_rotation_hybrid`,
`drone_rtk_multiview`, `terrain_pnp`, `combined_hybrid`, `cloud_gnss`.

Legacy pairs submit ready methods and record unready reasons. Solver-aware pairs retain every planned variant, including explicit BLOCKED outcomes for missing or invalid frozen inputs. The frozen snapshot is shared; evaluation run IDs are distinct from the pose-computation run and link to its pose solution.
Workers belong to the application lifetime. The primary worker starts first; a terminal primary
outcome releases comparison startup. Each Method has a 20-evaluation pending limit (solver variants consume separate slots) and child library
thread limits remain one. A missing start acknowledgement has a 30-second guard. A started
calculation has **no automatic compute deadline**; legacy TIMEOUT records remain readable.
Normal Measurement Stop and subsequent Start do not cancel earlier calculations.

## Explicit recovery

Data > Status > `Method 계산 상태` shows selected-method state, elapsed time and pending work.
Elapsed time does not prove the worker is dead. Run/Pair identity is available in the tooltip.
`선택 계산 중단·재시작` sends the displayed Method, worker generation, pair and request generation, plus the solver run ID for v2 requests.
The actor checks that identity again, preserves a result already received, confirms termination
before replacing the worker, and records an interrupted calculation as FAILED/operator_restart.
Queued work and other workers remain active. Unconfirmed termination never starts a duplicate
worker. Replacement launch failure is method-local and supports explicit retry.

Acceptance means queued intent. RESTARTED requires a replacement process to have started; it does
not imply that the next calculation has succeeded. REJECTED/FAILED remain visible. Recovery events
and terminal outcomes keep the original Run identity even if a newer Run is active. Recording is
best effort under the existing storage policy; enqueue rejection remains visible in diagnostics.

## Developer verification

From the repository root in the supported environment:

```bash
python3 tools/check_portable_paths.py
python3 -m pytest apps/StereoWIRIS/tests/test_coordinate_contract.py apps/StereoWIRIS/tests/test_stereo_geometry_common.py apps/StereoWIRIS/tests/test_triangulation.py apps/Workstation/tests
```

CI uses this full Workstation directory. Historical path exemptions added for the RCA are bound
to seven exact content hashes; editing those files or adding an adjacent file cannot inherit an
exemption. No historical evidence is rewritten. The correction plan and fresh verification are in
[the RCA packet](changes/20261009-rca-reliability-remediation/verification.md).


## Optical solver batches and saved evidence

The optical controller admits detached inputs on the owner thread. One background batch worker
executes pure computations sequentially; queued results register candidates on the GUI thread.
Cancellation skips unstarted calls and drains the running native call. Completed results survive
cancel, partial failure and worker startup failure. Batch identity includes the Alignment epoch
and session context; reset is rejected while a batch is running and changed-context results cannot
apply poses. All-solver calculation does not automatically Apply a candidate.

Method/config variants survive readiness, frozen planning, worker queues, result records, journal
replay, comparison UI and both workbook paths. Representative selection is explicit. Legacy flat
Method fields remain representative-only; ambiguous variants are retained in the full row streams.

Optional solver evidence saves as storage v5: observation_sets, solver_configs, solver_batches,
solver_runs and pose_solutions are canonical JSONL. Method result JSONL remains authoritative for
per-target evaluations; solver_results.parquet includes pose_solver_run and target_measurement
kinds as derived analysis. A RUNNING batch blocks initial save admission. Retries retain their
admitted evidence rather than reading newer inputs. Empty solver ledgers keep legacy storage v4.

See [the multi-solver operator guide](MULTI_SOLVER_WORKFLOW.md) for controls, exact input schemas,
algorithm conditions, artifact paths and field-verification limits.


## Live calibration and profile-backed method

Live Drone GNSS calibration observes selected Drone Telemetry GPS and admitted shared detector pairs without consuming a second coordinator result. One background joint-fit model is evaluated on later new pairs and saved explicitly. Detector demand is leased from the existing camera owner without hidden Measurement/recording start.

The eleventh Measurement ID drone_gnss_calibrated uses a frozen, self-contained own-K,D/R,t profile, independent of global K or target GNSS. Optical Solve All retains its explicit10-method catalog. Estimated time offsets remain calibration evidence and do not rewrite live pair timestamps. Negative optical depth blocks this new Method while preserving raw geometry; other Method signed-depth diagnostics stay unchanged. [Live contract](LIVE_DRONE_GNSS_CALIBRATION.md).
