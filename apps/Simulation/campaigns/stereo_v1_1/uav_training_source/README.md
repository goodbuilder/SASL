# One-class UAV training source preparation

This pipeline prepares auditable `UAV` detection labels and supplies an explicitly gated future YOLOv8n fine-tuning command. No model has been trained and no accuracy or X500 subtype classification is claimed. The existing detector and geometry pipeline are unchanged.

Authoritative source: [Zenodo record 14878618](https://zenodo.org/records/14878618), **YOLOv5 Drone Detection Using Multimodal Data Registered by the Vicon System**; [publisher article](https://doi.org/10.3390/s23146396). The record's own DOI field is the article DOI `10.3390/s23146396`; retain the record URL separately rather than inventing a dataset DOI. The official archive is `YOLOv5_drone_detection.zip`, 1,627,992,700 bytes, MD5 `fec1b71395e45073e580cb9e01124385` (official API checked 2026-11-10).

License: **CC BY-NC 4.0**, attribution and noncommercial restriction apply to dataset reuse. The source requests citation of Lindenheim-Locher et al., *Sensors* 2023, 23(14), 6396, DOI above. The AirSim simulated DJI Mavic 2 Pro asset also has a CC Attribution credit to MattMaksymowicz linked in the official metadata; preserve those credits with downstream artifacts. This preparation code does not relicense the source data.

The official metadata says AirSim 1–10 contain RGB videos and per-drone mask directories, with camera/frame names such as `cam_1_230.jpeg`. HML 1–3 contain videos, C3D motion and XCP calibration; HML1 is DJI Mavic 2, and the publisher reports an X500 V2 among the physical HML models. This training route deliberately uses the labelled AirSim sequences for a generic one-class `UAV` detector; it does not identify airframe subtype. Physical X500 detection is evaluated on disjoint PX4/Gazebo Simulation outputs by the future model-performance gate. HML raw videos are not mixed into the training split because their supplied archive has no ready instance-mask files.

## Contract and acceptance

Method: `instance-mask-to-yolo-v1`. Input is the complete, hash-bound JSON manifest generated from the official archive by `extract_and_manifest.py`, mapping each complete source sequence to train/val/test and each zero-based video frame to **one mask per UAV instance**. Static-image inputs are supported only by the synthetic test fixture. Every camera and adjacent frame belonging to a source sequence must share its split. The code rejects RGB image/video content reused under different sequence IDs. Do not randomly split frames or cameras. `manifest.example.json` explains field structure only and is not a usable production manifest; generate all samples with the extraction helper.

Coordinates are optical **image raster** coordinates: `(u,v)` in pixels, `u` right and `v` down; RGB and masks must have equal width/height. This is not a 3D RDF/FRD/NED pose transform. A mask uses foreground intensity `>127` by default (explicitly recorded); each instance produces one enclosing box, even when disconnected. Pixel support `[u_min,u_max]` becomes edges `[u_min,u_max+1)` and likewise for `v`. YOLO output is `0 center_u/W center_v/H width/W height/H`, dimensionless, class 0=`UAV`. Empty instance masks are counted and skipped; samples with no boxes receive empty labels. JPEG-mask threshold and video/mask index offset must be visually checked on real samples before bulk conversion. No ground truth is used at runtime; masks are offline training labels only.

Preparation passes only with the exact official archive size/MD5, relative source paths, a successful hash-bound complete-grid pairing report, all three nonempty splits, unique sample IDs, readable matching RGB/mask dimensions and bounded normalization. Beside `provenance.json`, each production prepared root retains byte-exact copies of the input `manifest.json` and `pairing_validation.json`; `provenance.json` records both SHA256 values under `source_metadata_artifacts`. It also records `source_preparation.version`, the `source.py` SHA256 captured at module import, Python version, and installed NumPy/Pillow/OpenCV package versions used by the preparation process. Histogram sizes describe native source pixels, not the future 1280-pixel training resize. Passes establish conversion integrity only, not detector quality or adequate X500 domain coverage.

## Reproduce locally

Run from the repository root. Keep `.venv` local and datasets/output under the ignored `apps/Simulation/outputs/` tree. Once the venv exists, invoke scripts, tests, and pip through the package's `.venv/bin/python`. The checked-in requirements pin the packages; they do not pin Python itself. The fine-tuning environment described below uses Python 3.11. The existing workspace `.venv` is Python 3.10.12 and is being used for source-preparation checks only; create/rebuild it with Python 3.11 before setting up or running the fine-tuning environment.

The existing workspace already has the complete verified source root at `apps/Simulation/outputs/uav_dataset_source_full_run002/`: its official archive, all ten extracted AirSim sequences, `manifest.json`, `pairing_validation.json`, and 80 per-camera preview sheets are present. The existing official base weight and its retrieval receipt are at `apps/Simulation/outputs/x500_detector_source/pretrained_weights/yolov8n.pt` and `yolov8n.pt.receipt.json`. These are machine-local generated data, ignored from Git.

```bash
SOURCE=apps/Simulation/campaigns/stereo_v1_1/uav_training_source
PY="$SOURCE/.venv/bin/python"
# One-time bootstrap for a clean workspace; use Python 3.11 for fine-tuning.
python3.11 -m venv "$SOURCE/.venv"
"$PY" -m pip install -r "$SOURCE/requirements-source.txt"
"$PY" "$SOURCE/source.py" --smoke apps/Simulation/outputs/uav_source_smoke
"$PY" "$SOURCE/source.py" --inspect apps/Simulation/outputs/x500_detector_source/zenodo_14878618/HML_2.payload.zip
```

After the optional one-time venv bootstrap, invoke Python only through `$PY`. The smoke generates three tiny synthetic sequences, verifies an exact 4×8-pixel box and normalized label, whole-sequence separation and recorded hashes/histogram. It is explicitly synthetic and is never training evidence. `--inspect` reads only local ZIP metadata and hash, does not extract, and does not mistake a nested partial payload for a verified full archive.

Run the focused source/training-gate checks from the repository root:

```bash
SOURCE=apps/Simulation/campaigns/stereo_v1_1/uav_training_source
PY="$SOURCE/.venv/bin/python"
"$PY" -m unittest discover -s "$SOURCE" -p test_source.py -v
```

They include a complete miniature archive → extraction → complete manifest → prepared dataset path (24 candidate frames/22 accepted frames/three sequences/two cameras, with one zero-byte and one missing instance annotation; official archive identity mocked only in this synthetic test), traversal rejection, whole-camera-frame exclusion for incomplete annotations, current-study member-hash rejection, coordinate geometry, hash receipts, sequential decoder order/seek fallback/error cleanup, independent frame/label decoding comparison, and the prepared-dataset review gate. These tests do not convert the full source root or train a model.

A bounded real AirSim1 check decoded **all 250 frames on each of cameras 1 and 2**, checking 2,000 instance masks for contiguous IDs and matching 1920×1080 dimensions. Frame 0, 1, midpoint 125 and last 249 contact sheets on both cameras were visually reviewed: mask-derived boxes align with UAVs. Reports and preview hashes are in `apps/Simulation/outputs/uav_source_pairing_sample_20261110/partial_pairing_validation.json` and `visual_review.json`. This checks a real 500-frame subset, not all ten sequences or X500 domain coverage. Reproduce this bounded check without a full-archive production claim:

```bash
SOURCE=apps/Simulation/campaigns/stereo_v1_1/uav_training_source
PY="$SOURCE/.venv/bin/python"
"$PY" "$SOURCE/extract_and_manifest.py" \
  --inspect-payload apps/Simulation/outputs/x500_detector_source/zenodo_14878618/AirSim_1.payload.zip \
  --sequence-id 1 --cameras 1 2 --output apps/Simulation/outputs/uav_pairing_check
```

The workspace already has the full verified source root; do not re-fetch or re-extract it before the future training run. The manifest and source root are:

```bash
SOURCE=apps/Simulation/campaigns/stereo_v1_1/uav_training_source
PY="$SOURCE/.venv/bin/python"
RUN_ROOT=apps/Simulation/outputs/reviewer_gate_runs/<RUN_ID>
"$PY" "$SOURCE/source.py" \
  --prepare apps/Simulation/outputs/uav_dataset_source_full_run002/manifest.json \
  --source-root apps/Simulation/outputs/uav_dataset_source_full_run002 \
  --output "$RUN_ROOT/detector/source_dataset"
```

`--prepare` requires a new output directory; it refuses to overwrite any existing directory. In a future reviewer run, this output path places the dataset, staged `manifest.json` and `pairing_validation.json`, and `provenance.json` under the same evidence root. Interrupted/partial output roots are not resumable or trainable. The 10-Nov source-package work did not finish a full pixel/label materialization: `uav_dataset_prepared_run004_partial_session_interrupt_not_for_training/` contains 8,288 images and 8,287 labels; `uav_dataset_prepared_run005_partial_not_for_training/` contains 1,038 images and 1,037 labels. Both lack complete provenance and must not be used for training. The full source archive, 33,998-sample pairing manifest and pairing report are verified; a clean full preparation is required before the separate human review receipt and training command below.

For a genuinely clean fetch and extraction on another machine, use two separate output roots. `source.py --fetch` downloads and verifies the outer archive only; it does not extract the nested sequence payloads. It reuses an already-present exact archive at the chosen fetch path and rejects a mismatched one, so choose a fresh fetch root for a clean retrieval. `extract_and_manifest.py` verifies and extracts the allowed AirSim sequence members into a separate source root, retaining an archive hardlink when possible or a full copy otherwise; this extraction root must not already exist.

```bash
SOURCE=apps/Simulation/campaigns/stereo_v1_1/uav_training_source
PY="$SOURCE/.venv/bin/python"
# Optional clean full-archive fetch; creates the archive, official metadata, and identity receipt.
"$PY" "$SOURCE/source.py" --fetch apps/Simulation/outputs/uav_dataset_download_clean
# Extract AirSim 1–10 and build the complete hash-bound pairing report, previews and manifest.
"$PY" "$SOURCE/extract_and_manifest.py" \
  --archive apps/Simulation/outputs/uav_dataset_download_clean/YOLOv5_drone_detection.zip \
  --output apps/Simulation/outputs/uav_dataset_source_clean \
  --sequences 1 2 3 4 5 6 7 8 9 10
# Optional later preparation; choose a new ignored output root.
"$PY" "$SOURCE/source.py" \
  --prepare apps/Simulation/outputs/uav_dataset_source_clean/manifest.json \
  --source-root apps/Simulation/outputs/uav_dataset_source_clean \
  --output apps/Simulation/outputs/uav_dataset_prepared_clean
```

Method `sequence-camera-frame-grid-v1` enforces the archive's actual naming grammar `camNi_s.avi` and `maskK/camNb_s_FRAME.jpeg`, zero-based frame IDs and explicitly recorded incomplete-annotation exclusions, identical camera/instance sets, equal video frame counts across cameras, all-frame video decode, every accepted RGB/mask dimension match and mask foreground ≤50% of the raster. It also records pixel-size counts and frame 0/1/midpoint/last checks and contact sheets on **every** camera (at least two). A source with unexpected names, out-of-range mask indexes, video frame-count mismatch, dimension mismatch or apparent reversed mask polarity fails before writing a complete manifest. A missing or zero-byte instance mask instead excludes the **entire camera-frame**: none of its other instance masks are used, and neither an image nor an empty/partial background label is prepared. Exact invalid member paths, reasons and sample counts are stored in both `manifest.json` and the hash-bound `pairing_validation.json`, then carried into prepared provenance. A zero-byte mask accidentally left in an included sample is rejected again by preparation. Numeric checks establish file/index/dimension integrity; semantic alignment should also be assessed in the saved previews. The real two-camera subset above provides that additional visual check for AirSim1 only.

The full official archive audit identified two zero-byte annotation members: `AirSim 2/mask3/cam3b_s_229.jpeg` and `AirSim 3/mask10/cam8b_s_9.jpeg`. Neighboring masks have foreground, so these are incomplete annotations, **not confirmed negative examples**. The generic exclusion policy removes the entire corresponding AirSim2/camera3/frame229 and AirSim3/camera8/frame9 samples and records the reasons; it does not interpolate masks or retain the other objects at those frames. Missing members receive the same whole-sample exclusion policy. Valid, readable masks with genuinely zero foreground remain distinguishable and may yield a true empty label only when every required instance mask for that frame is present and readable.

The deterministic split is **AirSim1–6 train, AirSim7 validation, AirSim8–10 test**, preserving all cameras and adjacent frames in their source sequence. It remains a **provisional scientific split**: numeric pairing and object-size checks must pass during extraction, then review the resulting distributions and intended-domain coverage before training/tuning. `--sequences` can select a subset only if it still contains at least one training sequence, sequence7 for validation and one test sequence8–10. No frame or camera randomization occurs. Excluded annotation samples remain excluded regardless of the sequence split. The source root retains the exact archive by hardlink when possible, or a copy otherwise, so production preparation can independently verify every video/mask SHA256 against its official nested member.

Preparation keeps one video decoder open while consuming a camera's ordered manifest rows. Adjacent requested frame IDs use sequential reads; gaps from excluded annotations or reordered rows use an explicit seek, with decoder position checked before and after decoding. Changing videos releases the old decoder, and the context-managed reader releases it on every preparation error, including errors while converting masks. `provenance.json` records decoder opens, seeks and decoded frames. The miniature complete-path test uses six decoder opens for 22 accepted frames, with two required seeks for excluded-frame gaps, and confirms that PNG SHA256, labels and input hashes match independent per-frame random-access decoding. No full-dataset runtime speedup has been measured.

Every extraction/preparation output root must be new. A failed extraction/preparation may leave a partial directory without complete provenance; never resume or train from it. The helper's pairing report is SHA256-bound to the full archive and exact sample grid. Production preparation rejects a missing/mismatched report; no manual frame enumeration is required. Full ten-sequence archive validation passed on 2026-11-10: 33,998 accepted camera-frame samples and two whole-frame exclusions for zero-byte masks, with the exclusion paths recorded in the pairing receipt. Earlier partial roots also include `uav_dataset_prepared_run003_partial_not_for_training/` (2,766 images/2,765 labels) and `uav_dataset_prepared_run002_partial_interrupt/`. Each output root must contain complete provenance and exact staged metadata before training.

The repository-wide portability CLI and `git status` were attempted but failed because this checkout's existing `.git` refers to missing worktree metadata. Explicit scanning of these new source files passed; the full git-backed gate remains unverified.

## Future YOLOv8n fine-tuning; unexecuted

This matches the existing detector family: **Ultralytics YOLOv8n 8.3.78 with PyTorch 2.5.1 / torchvision 0.20.1**, Python 3.11, one fine-tuned `UAV` class. Dependencies are pinned in `requirements-train.txt`; lock the transitive environment/GPU drivers for an actual experiment. `imgsz=1280` is an initial small-object coverage budget, not validated accuracy. `batch=2`, `device=0` are adjustable starting budgets for the local 6GB GPU; reduce batch or select CPU explicitly if memory is insufficient. No memory-fit or speed claim has been validated.

Use official pretrained `yolov8n.pt`, source [Ultralytics assets v8.3.0](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt), asset ID 195719301, 6,549,796 bytes. The [8.3.78 download implementation](https://github.com/ultralytics/ultralytics/blob/v8.3.78/ultralytics/utils/downloads.py) identifies the official assets repository. The upstream GitHub asset metadata did not publish a digest; the existing workspace copy at `apps/Simulation/outputs/x500_detector_source/pretrained_weights/yolov8n.pt` has the adjacent receipt `yolov8n.pt.receipt.json`, whose local SHA256 is `f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36` (6,549,796 bytes). This is a retrieval receipt, not an independently published upstream checksum. Preserve the receipt with experiment evidence; weights stay outside commits. `train_future.py` checks that receipt against the actual local bytes before loading any model, verifies exact package versions, verifies every prepared image/label hash and rejects added files. Before accepting a prepared root, it also checks that the staged source manifest and pairing report match both `--source-root` and provenance hashes, and that provenance records the preparation script/runtime versions. It never downloads a missing model. Before either preflight or training, it requires a human-accepted prepared-dataset review receipt bound to the exact `provenance.json` SHA256 and sequence-split SHA256. It verifies that the receipt lists and hashes every per-camera contact sheet from the same pairing report and requires completed distribution, semantic mask/alignment, and intended target-domain coverage reviews. There is no accepted review receipt in this workspace; training remains blocked until a reviewer creates one after those reviews.

The review receipt is a human-authored `prepared_dataset_review.json` stored inside the ignored prepared-data root. Required fields are:

- Top level: `schema`=`uav-prepared-dataset-review-v1`, `decision`=`accepted`, non-empty `reviewer`, UTC `reviewed_at_utc`, `prepared_provenance_sha256`, and `sequence_split_sha256`.
- `distribution_review`: `reviewed: true`, `reviewed_splits` containing `train`, `val`, and `test`, and a non-empty summary of per-split counts and the native-pixel object-size distribution.
- `contact_sheet_semantic_mask_review`: `reviewed: true`, a non-empty summary, and `contact_sheets` containing the exact sorted list of `{path, sha256}` entries for every current per-camera sheet under the source root's `pairing_previews/` directory. Review the red box overlays, masks, frame checkpoints, and excluded incomplete annotations.
- `intended_target_domain_coverage`: `reviewed: true`, `source_domain`=`AirSim simulated UAV sequences`, `target_domain`=`PX4/Gazebo X500`, non-empty `assessment` and `known_gaps`, and `accepted_for_experiment: true`.

The domain acceptance records that the reviewer has considered the known source/target gap for the planned held-out transfer experiment. It does not claim that AirSim adequately represents X500 flight or that a model performs well. Editing provenance, split membership, source pairing, or any preview invalidates the receipt. A receipt with `decision` other than `accepted`, missing review fields, stale hashes, or incomplete contact-sheet coverage fails closed. This change does not create an accepted receipt.

After training, `train_future.py` writes `model_identity_manifest.json` beside `training_run_manifest.json` in the Ultralytics run directory and binds its SHA256 from the run receipt. It records the official software citation from the pinned [Ultralytics v8.3.78 CITATION.cff](https://github.com/ultralytics/ultralytics/blob/v8.3.78/CITATION.cff), the actual installed package version, the v8.3.0 base-weight asset/retrieval receipt, and best/last checkpoint hashes. The upstream citation is a software identity (`Ultralytics YOLO`, citation metadata version 8.0.0); it is distinct from the package version used for training (8.3.78), the asset release version (v8.3.0), and the exact checkpoint bytes. The inference package/checkpoint identity remains in the separate replay freeze. The [official YOLOv8 citation page](https://docs.ultralytics.com/models/yolov8) states there is no formal YOLOv8 research paper and provides the software citation.

```bash
SOURCE=apps/Simulation/campaigns/stereo_v1_1/uav_training_source
PY="$SOURCE/.venv/bin/python"
RUN_ROOT=apps/Simulation/outputs/reviewer_gate_runs/<RUN_ID>
# Future setup only: install the pinned training packages into this same .venv.
"$PY" -m pip install -r "$SOURCE/requirements-train.txt"
# Optional clean weight fetch if the existing verified workspace receipt is unavailable.
"$PY" "$SOURCE/weights.py" --fetch "$RUN_ROOT/detector/weights"
# Future opt-in only: --run starts fine-tuning; omit it for validation/plan only.
"$PY" "$SOURCE/train_future.py" \
  --data "$RUN_ROOT/detector/source_dataset/dataset.yaml" \
  --source-root apps/Simulation/outputs/uav_dataset_source_full_run002 \
  --review "$RUN_ROOT/detector/source_dataset/prepared_dataset_review.json" \
  --weights "$RUN_ROOT/detector/weights/yolov8n.pt" \
  --receipt "$RUN_ROOT/detector/weights/yolov8n.pt.receipt.json" \
  --project "$RUN_ROOT/detector/training" --batch 2 --device 0 --run
```

Production preparation accepts **only external AirSim 1–10** sequences, preserving official relative member names such as `AirSim 1/cam1i_s.avi` and `AirSim 1/mask1/cam1b_s_0.jpeg`. It verifies every source video/mask SHA256 against the matching nested ZIP member in the exact official archive, one sequence payload at a time. HML data and current-study PX4/Gazebo images cannot enter this production source path. Require `current_study_excluded: true` in the reviewed manifest; populate `forbidden_training_image_sha256` with held-out/current-study PNG hashes when available as an additional exact-image check. Archive membership is the primary provenance check; hash exclusions alone cannot detect re-encoded or near-duplicate images. Freeze the reviewed complete sequence-disjoint split, and keep **all current-study images outside training, validation and tuning**.

The future detector gate runs only after the checkpoint and confidence/NMS settings are frozen, using held-out PX4/Gazebo X500 frames and the declared 400–600 m validation segment. Report detector counts/recall and bbox-center errors by native target-box short-side bins `<4`, `4–7`, `8–15`, `16–31`, `32–63`, `64–127`, `>=128`; these are descriptive diagnostics, not extra acceptance thresholds. The scientific pass criterion is the reviewer-linked downstream one: numerical convergence, reconstruction validity at least 99%, and finite segment 3-D RMSE no greater than 2 m for the stated claim population, with all planned cases retained in denominators. A failure keeps the gate open and calls for a new frozen training/configuration run before analysis, not a post-hoc threshold change. The target class remains generic `UAV`; no subtype classification is claimed.

This is generic UAV detection, not airframe-subtype classification. The full external source archive, official base-weight receipt, and all-sequence frame/mask manifest are present locally. No fine-tuning or held-out detector evaluation has been run. A fresh PX4/Gazebo X500 evaluation, separated from training inputs, is required before any accuracy result is used in the manuscript.
