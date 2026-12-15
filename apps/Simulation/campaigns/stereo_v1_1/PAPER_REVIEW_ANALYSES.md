# Paper-review offline sensitivity analyses

These campaign-local runners are the canonical source for offline follow-up to
the reviewer diagnostics. Existing result folders are preserved; every new run
requires a fresh run ID and writes beneath `apps/Simulation/outputs/`.

## Fresh reviewer-gate run

Run these stages only after choosing a new `RUN_ID`. From the repository root,
the persistent evidence root is `apps/Simulation/outputs/reviewer_gate_runs/$RUN_ID`;
the root is Git-ignored. Do not reuse the partial prepared-dataset folders named
in `uav_training_source/README.md`.

```bash
SASL_ROOT="$(pwd)"
RUN_ID="reviewer_20261110_001"
RUN_ROOT="apps/Simulation/outputs/reviewer_gate_runs/$RUN_ID"
SOURCE="apps/Simulation/campaigns/stereo_v1_1/uav_training_source"
PY="$SOURCE/.venv/bin/python"
RAW_ROOT="apps/Simulation/outputs/uav_dataset_source_full_run002"
```

1. **Prepare the complete training dataset.** The new output root must not exist.
   The converter stages exact source manifest and pairing-report copies next to
   image/label files and provenance:

   ```bash
   "$PY" "$SOURCE/source.py" \
     --prepare "$RAW_ROOT/manifest.json" --source-root "$RAW_ROOT" \
     --output "$RUN_ROOT/detector/source_dataset"
   ```

   Review the prepared split counts, native-size histogram, and every per-camera
   contact sheet. Write the provenance/split-bound
   `prepared_dataset_review.json` as documented in the training-source README.

2. **Train the generic `UAV` detector.** Install `requirements-train.txt`, fetch
   the official base weight into the run root, then use `train_future.py` with
   `--run`. Its receipt includes separate software/model identity and checkpoint
   hashes:

   ```bash
   "$PY" -m pip install -r "$SOURCE/requirements-train.txt"
   "$PY" "$SOURCE/weights.py" --fetch "$RUN_ROOT/detector/weights"
   "$PY" "$SOURCE/train_future.py" \
     --data "$RUN_ROOT/detector/source_dataset/dataset.yaml" \
     --source-root "$RAW_ROOT" \
     --review "$RUN_ROOT/detector/source_dataset/prepared_dataset_review.json" \
     --weights "$RUN_ROOT/detector/weights/yolov8n.pt" \
     --receipt "$RUN_ROOT/detector/weights/yolov8n.pt.receipt.json" \
     --project "$RUN_ROOT/detector/training" --batch 2 --device 0 --run
   ```

   The training receipt is nested under
   `detector/training/yolov8n_uav_seed20261110/`.

3. **Replay the replacement checkpoint on all 39 attempts.** Follow the freeze,
   replay and `admit_new_detector_raw39.py` procedure in
   [NEW_DETECTOR_REPLAY.md](NEW_DETECTOR_REPLAY.md), setting
   `NEW_ANALYSIS="$RUN_ROOT/analysis"`. Do not fill missing detections from old
   cached files. The adapter must finish with exactly 31 calibration and 8 V0
   attempt admissions before raw39 fitting.

4. **Freeze and run the primary analysis.** Use `analyze_raw39_primary.py`
   stages `freeze`, `calibrate`, `evaluate`, and `report` as shown in
   `NEW_DETECTOR_REPLAY.md`. Freeze must bind the current method specification,
   replay input freeze, sensor/interpolation evidence and GT-authority views;
   calibration results freeze before any V0 error evaluation.

5. **Run the gate-linked sensitivity analyses using the fresh replay.** First
   build `analysis/detector_source_manifest.json`, then run the full paired loss
   matrix. The smoke form is one group and does not satisfy the loss gates:

   ```bash
   "$PY" apps/Simulation/campaigns/stereo_v1_1/run_image_loss_sensitivity.py \
     --raw39-run-root "$RUN_ROOT" --build-detector-source-manifest
   "$PY" apps/Simulation/campaigns/stereo_v1_1/run_image_loss_sensitivity.py \
     --raw39-run-root "$RUN_ROOT" \
     --detector-source-manifest "$RUN_ROOT/analysis/detector_source_manifest.json" \
     --output-root "$RUN_ROOT/supplemental/loss_sensitivity" \
     --run-full-mc20 --workers 4
   ```

   Run the fresh-detector 2,000-case initial-yaw grid:

   ```bash
   "$PY" apps/Simulation/campaigns/stereo_v1_1/run_initial_yaw_sensitivity.py \
     --output-root "$RUN_ROOT" \
     --detector-observations-root "$RUN_ROOT/analysis/preprocessing/observations" \
     --detector-source-manifest "$RUN_ROOT/analysis/detector_source_manifest.json"
   ```

   For the registered residual-permutation diagnostic, set its
   `--detector-observations-root` to the same fresh replay directory and use the
   explicitly frozen MC000 selection/sensor input root and solver archive named
   in its registered design. The frozen analysis contributes selection and
   sensor/config inputs only; residual pixels come only from the new replay
manifest. Set these two read-only historical inputs to the paths already
captured in the frozen permutation design; `CAMPAIGN_ROOT` is the raw source
root for the new 39-attempt run:

```bash
PERMUTATION="apps/Simulation/campaigns/stereo_v1_1/run_paper_review_permutation_analysis.py"
PERM_ANALYSIS_ROOT="<frozen MC000 selection/sensor analysis root>"
PERM_SOLVER_ARCHIVE="<verified solver-source archive>"
PERM_PROTOCOL="<frozen v1.2 protocol JSON>"
"$PY" "$PERMUTATION" \
  --campaign-root "$RAW_ROOT" \
  --detector-observations-root "$RUN_ROOT/analysis/preprocessing/observations" \
  --analysis-root "$PERM_ANALYSIS_ROOT" \
  --solver-archive "$PERM_SOLVER_ARCHIVE" --protocol-path "$PERM_PROTOCOL" \
  --output-root "$RUN_ROOT/supplemental/permutation" --run-id "$RUN_ID" prepare
"$PY" "$PERMUTATION" \
  --campaign-root "$RAW_ROOT" \
  --detector-observations-root "$RUN_ROOT/analysis/preprocessing/observations" \
  --analysis-root "$PERM_ANALYSIS_ROOT" \
  --solver-archive "$PERM_SOLVER_ARCHIVE" --protocol-path "$PERM_PROTOCOL" \
  --output-root "$RUN_ROOT/supplemental/permutation" --run-id "$RUN_ID" run
```

The preparation receipt freezes the seed, full permutation census, four-vector
order, source/residual hashes and solver/protocol identities. `prepare` and
`run` must use the same inputs and output root. Missing selected detector pairs
fail closed; no old cached detection coordinates are used as fallback.

6. **Freeze code and evidence, then review the gates.** Write the source hash
   manifest to the run root. After every matrix-listed artifact (including final
   document QA for the coordinate-label gates) exists, prepare the SHA inventory:

   ```bash
   "$PY" apps/Simulation/campaigns/stereo_v1_1/build_review_gate_code_manifest.py \
     --output "$RUN_ROOT/analysis/code_manifest.json"
   python3 apps/Simulation/campaigns/stereo_v1_1/prepare_review_gate_receipt.py \
     --matrix "$MDPI_PROJECT/revision_20261110_reviewer_resolution/review_gate_matrix.csv" \
     --evidence-root "$RUN_ROOT"
   ```

   Review each numbered criterion against the actual output values and
   populations. Only then mark both that matrix row and the matching receipt
   entry `PASS`, and run
   [REVIEW_GATE_ACCEPTANCE.md](REVIEW_GATE_ACCEPTANCE.md). The script will reject
   a matrix-only PASS or a `NOT_REVIEWED` receipt.

No step above has been run end to end: the current package has source-level and
synthetic contract tests only. Full dataset preparation, training, replay,
raw39 fitting, sensitivity batches, final-document QA and all 25 decisions
remain future outputs.

## Environment

Use the repository Python 3.10 environment with NumPy 1.24.4, SciPy 1.8.0 and
XlsxWriter 3.2.9. The baseline dependency entry point is
`requirements/runtime.txt`; `.venv` is machine-local and should be regenerated
on another checkout. Both runners consume saved inputs and perform no new
Gazebo/PX4 flights.

## Residual permutation sensitivity and registered inputs

The source is `run_paper_review_permutation_analysis.py`. The archived analysis
supplies the registered MC000 pair-ID mask and sensor/config inputs; the fresh
reviewer-gate route supplies residual pixels only from the replacement detector
replay. The legacy run reads original G0 P2/P4 observations and V0 held-out
data from `paper1_v1_2_001`. The frozen solver SHA is
`b672063887927d780242e4c9855cce542a6dc9b1a53f9b60718d5d2f0c350d0b`; its
archive identity is checked against the frozen analysis manifest. The input
routes and detector annotation provenance are documented in the successful
output's `RUN_GUIDE.md` under the historical review-resolution output folder.

Run preparation first, inspect its registered design, then execute using the
same output root and run ID:

```bash
SASL_ROOT="$(git rev-parse --show-toplevel)"
PYTHON="$SASL_ROOT/.venv/bin/python"
SCRIPT="$SASL_ROOT/apps/Simulation/campaigns/stereo_v1_1/run_paper_review_permutation_analysis.py"
OUTPUT_ROOT="apps/Simulation/outputs/paper_review_resolution"
RUN_ID="residual_permutation_001"
"$PYTHON" "$SCRIPT" --output-root "$OUTPUT_ROOT" --run-id "$RUN_ID" prepare
"$PYTHON" "$SCRIPT" --output-root "$OUTPUT_ROOT" --run-id "$RUN_ID" run
```

The registered design fixes the original ten source runs, exact archived
matched-200 pair IDs, method C/RPY_IMU, MC000, 100 PCG64 permutations with seed
20261110, and the five paired P4−P2 V0 contrasts. Its residual vector is the
left/right optical `(u,v)` reprojection residual against the time-aligned
simulated `vehicle_reference_link`; it includes bbox/reference-point and
projection effects, so it is not pure detector localization error. It is a new
diagnostic and does not recover the historic permutation provenance. The
existing verified results remain at
`apps/Simulation/outputs/paper_review_resolution_20261110/permutation/frozen_analysis_run_002/`.

To analyze a replacement detector replay, point all three input roots at the
same raw source set, new replay annotations, and the frozen MC000 case archive.
The replay root must be the validated `preprocessing/observations` directory
whose `replay_input_freeze.json` binds the annotation to the campaign root.
Each selected original pair ID must be detected by the replacement model; if
one is absent, preparation stops without filling it from cached coordinates.
The frozen calibration file contributes only the pair-ID mask and the saved
sensor/config inputs in this mode. Residual pixels come only from the new
annotation manifest.

```bash
SASL_ROOT="$(git rev-parse --show-toplevel)"
PYTHON="$SASL_ROOT/.venv/bin/python"
SCRIPT="$SASL_ROOT/apps/Simulation/campaigns/stereo_v1_1/run_paper_review_permutation_analysis.py"
CAMPAIGN_ROOT="apps/Simulation/recordings/stereo_v1_1/paper1_v1_2_001"
ANALYSIS_ROOT="apps/Simulation/recordings/stereo_v1_1/paper1_v1_2_001/analysis_versions/analysis_9cfd7c6cd10b"
SOLVER_ARCHIVE="apps/Simulation/recordings/stereo_v1_1/paper1_v1_2_001/source_evidence/frozen_analysis_source_snapshot_001/analysis_sources.zip"
PROTOCOL="apps/Simulation/recordings/stereo_v1_1/paper1_v1_2_001/frozen_protocol/v1_2_specification.json"
OBSERVATIONS_ROOT="apps/Simulation/outputs/<new_detector_replay>/preprocessing/observations"
OUTPUT_ROOT="apps/Simulation/outputs/paper_review_resolution"
RUN_ID="residual_permutation_detector_001"
"$PYTHON" "$SCRIPT" --campaign-root "$CAMPAIGN_ROOT" --detector-observations-root "$OBSERVATIONS_ROOT" \
  --analysis-root "$ANALYSIS_ROOT" --solver-archive "$SOLVER_ARCHIVE" --protocol-path "$PROTOCOL" \
  --output-root "$OUTPUT_ROOT" --run-id "$RUN_ID" prepare
"$PYTHON" "$SCRIPT" --campaign-root "$CAMPAIGN_ROOT" --detector-observations-root "$OBSERVATIONS_ROOT" \
  --analysis-root "$ANALYSIS_ROOT" --solver-archive "$SOLVER_ARCHIVE" --protocol-path "$PROTOCOL" \
  --output-root "$OUTPUT_ROOT" --run-id "$RUN_ID" run
```

## Initial-yaw sensitivity: historical and fresh routes

The historical output below uses `run_initial_yaw_sensitivity.py` with the
archived fixed-detection MC100 fits. The fresh reviewer-gate route at the top of
this file instead refits all 2,000 grid cells from the replacement detector and
does not reuse archived zero-offset fits. For the historical run, the source
reuses the preparation plan,
archived MC100 fits and frozen solver identified in its manifest. It retains
the original experiment matrix: G0 P0/P2, repetitions R01–R05, MC IDs 0–95 in
steps of five, methods A/B, RPY_IMU, and common initial optical-heading offsets
0°, ±1°, ±3°. The zero-offset fit is reused; 1,600 nonzero-offset fits are
recomputed, with V0 GT used only after reconstruction.

The immutable preparation plan is
`apps/Simulation/outputs/paper_reanalysis_preparation_20261106_001/plan.json`;
the baseline fit/result index is
`apps/Simulation/outputs/paper_reanalysis_20261106_002/mc100_reuse/`; and the
solver archive is
`apps/Simulation/recordings/stereo_v1_1/paper1_v1_2_001/source_evidence/sensitivity_matched200_revision_001/full_regression/sources.zip`.
The runner verifies the archived solver member SHA before loading it.

```bash
SASL_ROOT="$(git rev-parse --show-toplevel)"
PYTHON="$SASL_ROOT/.venv/bin/python"
SCRIPT="$SASL_ROOT/apps/Simulation/campaigns/stereo_v1_1/run_initial_yaw_sensitivity.py"
OUTPUT_ROOT="apps/Simulation/outputs/paper_review_resolution"
RUN_ID="initial_yaw_001"
"$PYTHON" "$SCRIPT" --output-root "$OUTPUT_ROOT" --run-id "$RUN_ID"
```

The completed historical result remains under the dated review-resolution
output folder. The canonical runner stores new `manifest.json`, partial and
final case records, summaries, frozen solver snapshot and `completion.json`
directly beneath the new run-ID directory.

## Coordinate contracts

The permutation analysis uses world ENU `[east,north,up]` positions in metres,
camera-link FLU XYZW poses converted explicitly to optical RDF
`[right,down,forward]`, and image `(u,v)` pixels. The yaw runner changes only
the initial camera optical heading correction `psi` in degrees at the CLI grid,
converts it to radians before the frozen solver, and reports angular errors in
degrees. PX4/NED/FRD fields are not used as camera attitude aliases.
