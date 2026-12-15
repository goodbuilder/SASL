# New one-class UAV detector replay

This package prepares a new detector comparison without changing the historical
`model_manifest.json`, weights alias, raw bags, cached detections or numerical
solver. A trained replacement model is **not supplied or claimed validated**.
The intended external training source is Zenodo record 14878618
(`https://doi.org/10.5281/zenodo.14878618`); its identity is provenance, not evidence
that a supplied weight was actually trained from those data. Dataset download,
label conversion, split verification and training remain separate work.

## Method and coordinate contract

Method: explicit-weight, frozen-input offline replay using the existing
`postprocess_detections.process` producer. Purpose: generate independent detector
observations for a later reanalysis. Assumptions: trained Ultralytics-compatible
weights expose exactly `{0: "UAV"}`, immutable original `rgb8` ROS2 SQLite bags,
matching `image_index.jsonl` and `pair_index.jsonl`, and an explicitly pinned
runtime. Confidence, NMS IoU, input size, inference rate and device are required;
there is no inherited historical-model default. The existing producer uses
`max_det=1` and class 0, retaining the highest-confidence post-NMS detection.

Input optical images have horizontal `u` increasing right and vertical `v`
increasing down, in original image pixels. Explicit RGB-to-BGR square letterbox
preprocessing precedes inference. Its inverse restores `bbox_xyxy_px` and
`bbox_center_uv_px: [u,v]` to original image pixels. Each row remains bound to
its own left or right camera, source timestamp, frame and pair identity. The
adapter performs no metric 3D conversion: NED, ENU, body FRD, stereo-center,
world and GPS/RTK positions and orientations never enter inference.

The output observation schema is unchanged:
`observations_left.jsonl`, `observations_right.jsonl`,
`paired_observations.jsonl`, `observation_summary.json`. Every source frame has a
status (`DETECTED`, `NOT_DETECTED`, `SKIPPED_RATE_LIMIT`, `INFERENCE_ERROR`);
missing/failed detections keep null boxes, centers and confidence. Existing
producer errors reject admission. Pairing uses frozen identities, never GT.

Runtime inference reads only bag pixels and image/pair identity indices. It does
not open calibration truth, RTK, GT position, training masks/labels, old detector
points, calibration fits or V0 error outputs. No fallback may insert projected
GT or old cached detections. Training data splits and model/threshold selection
must be frozen without consulting the held-out 39-run position-error results.
The supplied training provenance is archived as a declaration; the adapter does
not audit that declaration or certify absence of train/evaluation image overlap.

Pass criteria for a future replay: exact weight/source/code/runtime hashes match;
exactly one UAV class; all source frames represented; no `INFERENCE_ERROR`; all
four producer files hash-bound in the receipt; independent downstream admission
checks pass. No minimum detection rate or position accuracy is established here.
GPU deterministic operations may fail rather than silently relax determinism.
Exact versions and deterministic flags do not promise identical results across
GPU hardware; preserve the requested device, CUDA build and original receipts.
ROS distribution is recorded; source the compatible ROS message environment.

## Portable commands

Run from the repository root. Choose a neutral package layout containing
`raw/`, `assets/` and `new_replay/`; preserve this relative layout when moving the
package. Large model/bag artifacts remain explicitly supplied, hash-checked
assets, not committed binaries. Keep their source/download and hash receipts
with the package. No checkout-absolute dependency is saved by the adapter.

```bash
ADAPTER=apps/Simulation/campaigns/stereo_v1_1/new_detector_replay.py
python3 "$ADAPTER" runtime-lock --output runtime.json
python3 "$ADAPTER" freeze \
  --attempt raw/recording/run/attempt \
  --weights assets/new_uav.pt --weights-sha256 "$NEW_WEIGHTS_SHA256" \
  --runtime-lock runtime.json --training-provenance training_receipt.json \
  --manifest new_replay/attempt_manifest.json \
  --confidence 0.10 --nms-iou 0.70 --imgsz 736 --target-hz 20 --device cpu
python3 "$ADAPTER" verify --manifest new_replay/attempt_manifest.json
```

The numeric settings above are illustrative comparison settings, not tuned or
validated replacement-model settings. `runtime-lock` reads exact installed
Python and inference-package versions; it does not install packages. Review and
recreate that environment before freezing a production comparison. The lock
pins Ultralytics, Torch, Torchvision, NumPy, OpenCV, zstandard and PyYAML, including
CUDA wheel suffixes. Source the ROS environment before the future replay:

```bash
python3 "$ADAPTER" replay --manifest new_replay/attempt_manifest.json \
  --output new_replay/attempt_execution
```

`replay` runs an entire attempt and is intentionally explicit; **it has not been
run as part of package preparation**. It refuses an existing output directory.
The execution directory contains `detector_asset.json`, `observations/` with the
four existing producer files, and `replay_receipt.json`. Failed partial outputs
remain for inspection and cannot receive a successful receipt. The adapter
temporarily redirects `postprocess_detections.MODEL_MANIFEST` only inside its own
CLI process and restores it afterward; it never rewrites the historical file.
Do not call replay concurrently in threads within the same Python process.

`training_receipt.json` should record the exact source record/files/checksums,
label converter and parameters, class mapping, split manifest hashes, train
configuration, seed, training runtime/source revision, final weight hash and
explicit held-out/evaluation exclusion policy. AirSim masks belong to training
label creation; they are not inference inputs. Physical model identity in the
training source does not itself establish accuracy on Simulation images.

## Replacing cached points in the 39-run analysis

`replay_raw39.py` hard-codes the historical weight hash and cannot run this model
unchanged. Do not change its global `CONFIG` or historical replay tree. The
existing consumer `analysis_inputs.observation_directory` accepts a separate
observations owner through `analyze_raw39_primary.py --observations-root`.
A complete new comparison needs the following explicit integration step:

1. Make a **new** analysis root. Freeze the same 39 selected raw runs, original
   run/attempt IDs, recording paths, protocol, raw source anchor hashes and
   `run_status.json` identity. Store a new `replay_input_freeze.json` there with
   the new detector configuration and weight hash, relative
   `raw_root_from_analysis_root`, `purpose: supplemental_validation_only` and
   `replace_paper_primary_results: false`. Preserve the original freeze as
   historical provenance; do not reuse its detector claim for new outputs.
2. Freeze and replay each attempt with this adapter. Verify all 39 receipts,
   frame coverage, status counts, pixel/box bounds and source anchors. Stage
   only the four new producer files under the new root at
   `preprocessing/observations/<run_id>/<attempt_id>/`. Never copy old points
   to fill missing detections. Each attempt needs a new `replay_admission.json`
   containing `status: REPLAY_COMPLETE_NO_INFERENCE_ERRORS`, run/attempt IDs,
   `input_freeze_sha256` of the **new** root freeze, the exact selected run's
   `source_sha256`, and `output_sha256` for all four files. Preserve the adapter
   manifest/receipt hashes and detector configuration as additional provenance.
3. Run the existing `observation_directory` admission check on all 39 slots;
   then make a new analysis contract using that observations root. Recompute
   detected-pair admission and matched-200 calibration selections for the new
   detections. Keep existing science-window/pairing rules and the calibration
   freeze-before-V0-evaluation boundary. Refit all methods/Monte Carlo cases;
   do not reuse old fitted corrections or old result workbooks as new results.

The separate `admit_new_detector_raw39.py` converter now implements steps 1–2
and exercises the unchanged `observation_directory` consumer for every slot. It
requires all 39 verified attempts and copies bytes into a new root; it performs
no inference, optimization or position evaluation. The converter source and
synthetic 39-slot test are implemented; a real campaign admission and the full
replay/reanalysis remain NOT_RUN. No producer/core interface was changed.

## Verification ledger

- PASS: twelve contract tests use tiny synthetic source files;
  deterministic manifests, relative paths, no GT file dependency, immutable
  write semantics, input/weight mutation rejection, bag segment inventory,
  explicit hash, exact-version lock, source/output separation and the mocked producer
  bridge with asset-manifest restoration are checked. The cross-package
  synthetic source smoke verifies dataset YAML/provenance class 0=`UAV` matches
  the adapter exactly; it creates no trained model.
- PASS: the existing producer tests check a fake model's single-frame box
  `[100,150,200,250]` and original optical center `[150,200]`, null no-detection
  rows, and fixed-phase simulation-time rate limiting. This is a contract smoke,
  not evidence of real replacement-model accuracy.
- NOT_RUN: model load/inference, GPU execution, full bag replay, 39-run campaign
  admission, fitting and position evaluation. Replacement weights/training
  receipt and a validated runtime are not yet supplied.
- Architecture reader: NOT_REQUESTED; affected boundary is the offline replay
  asset/source manifest, with the existing producer remaining its schema owner.
- Git portability status inspection could not run because this checkout's Git
  worktree pointer refers to an unavailable Git directory. No Git metadata was
  changed. The required `tools/check_portable_paths.py` check also stops at its
  Git file inventory for the same reason; repository-wide portability remains
  unverified. Preserve the new source/doc/contract-smoke files when restoring the checkout.

```bash
python3 -m unittest discover -s apps/Simulation/campaigns/stereo_v1_1 \
  -p test_new_detector_replay.py -v
python3 -m pytest -q apps/Simulation/tests/test_stereo_v1_1_postprocess_detections.py
python3 tools/check_portable_paths.py
```

## Campaign converter and next execution boundary

Create `attempts.json` with 39 entries. Paths resolve relative to this inventory;
all hashes are explicit lowercase SHA-256. `manifest` points at this adapter's
frozen attempt manifest, `execution` at its completed replay directory:

```json
{"attempts":[{"run_id":"G0-P0-R01","attempt_id":"a03",
  "manifest":"replays/G0-P0-R01/attempt_manifest.json",
  "manifest_sha256":"<64 hex characters>",
  "execution":"replays/G0-P0-R01/execution",
  "receipt_sha256":"<replay_receipt.json SHA-256>"}]}
```

The run census must be exactly G0/P0–P4/V0 × repetitions 1–5 plus
G1/P0/P4/V0 × repetitions 1–3: **31 calibration + 8 V0 = 39**. Use the original
immutable campaign replay freeze as source selection authority, with its
independently recorded SHA-256. The converter verifies all selected source
anchors, flight manifests, bag/index/model/code hashes, exact inference
configuration/runtime/provenance agreement across runs, per-frame optical
coordinates/status/identity, pair and summary consistency, and all output
receipts before creating the new analysis root. It copies no fitted results.

```bash
CAMPAIGN=apps/Simulation/campaigns/stereo_v1_1
python3 "$CAMPAIGN/admit_new_detector_raw39.py" \
  --source-freeze "$ORIGINAL_ANALYSIS/replay_input_freeze.json" \
  --source-freeze-sha256 "$ORIGINAL_FREEZE_SHA256" \
  --attempts-manifest "$PACKAGE/attempts.json" \
  --protocol-path "$ORIGINAL_PROTOCOL" --output-root "$NEW_ANALYSIS"
```

`NEW_ANALYSIS` must not exist and must be separate from the raw capture tree.
The converter emits `replay_input_freeze.json`, the exact layout
`preprocessing/observations/<run>/<attempt>/replay_admission.json`, frozen parent
protocol/selection/inventory provenance, and
`new_detector_campaign_admission.json`. The unchanged analyzer's actual
observation admission function is called for all 39 staged attempts. Historical
manifest copies are labelled `.historical.json`; their old relative references
are provenance only and must not be used to reopen assets from their new location.

After real admission, put the separately audited method specification and GT
authority supplement inside `NEW_ANALYSIS/frozen_inputs/`. Then the exact next
full numerical commands are:

```bash
ANALYZER="$CAMPAIGN/analyze_raw39_primary.py"
python3 "$ANALYZER" --stage freeze --input-root "$RAW_ROOT" \
  --output-root "$NEW_ANALYSIS" \
  --observations-root "$NEW_ANALYSIS/preprocessing/observations" \
  --analysis-contract-json "$NEW_ANALYSIS/analysis_contract.json" \
  --protocol-path "$NEW_ANALYSIS/frozen_inputs/parent_spec_v1_2.json" \
  --method-spec-json "$NEW_ANALYSIS/frozen_inputs/methods.json" \
  --gt-authority-spec-json "$NEW_ANALYSIS/frozen_inputs/gt_authority.json"
python3 "$ANALYZER" --stage calibrate --input-root "$RAW_ROOT" \
  --output-root "$NEW_ANALYSIS" \
  --observations-root "$NEW_ANALYSIS/preprocessing/observations" \
  --analysis-contract-json "$NEW_ANALYSIS/analysis_contract.json" --workers 4
python3 "$ANALYZER" --stage evaluate --input-root "$RAW_ROOT" \
  --output-root "$NEW_ANALYSIS" \
  --observations-root "$NEW_ANALYSIS/preprocessing/observations" \
  --analysis-contract-json "$NEW_ANALYSIS/analysis_contract.json" --workers 4
```

These commands are documented, **not executed**. Analyzer `freeze` first runs
fresh raw QC and its protocol/workbook/method/GT-authority checks; the converter
does not replace those scientific checks. `calibrate` recomputes selected
detected-pair fits and produces the existing immutable calibration freeze. Only
after it passes may `evaluate` open V0 metrics. The converter's admission is an
input-readiness result, not a detection-accuracy or reviewer-gate pass.

Verification addition: `python3 -m unittest discover -s "$CAMPAIGN"
-p test_admit_new_detector_raw39.py -v` passes four synthetic 39-slot checks:
39 actual consumer admissions with raw bytes unchanged; missing V0 rejection;
tampered observation rejection; and hash-consistent wrong optical-center
rejection before output creation. No synthetic receipt
is represented as a real inference artifact.
