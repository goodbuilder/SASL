"""Offline YOLO input-size comparison; no point features or GT-driven selection.

The model emits native image box coordinates. The primary selection matches the
app's highest-confidence policy (class gate disabled for this experiment).
Overlap with the historical box is a diagnostic association, never pixel truth.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import time
import uuid

from Workstation.tools.feature_free_replay_data import (
    atomic_json, canonical_hash, file_hash, finite_sequence, json_lines, load_index,
    owned_open, owned_output_path, protect_output, quantile, safe_child, write_json_new,
)
from Workstation.tools.feature_free_replay_geometry import geometry_change


def select_pairs(pairs: list[dict], per_session: int) -> list[dict]:
    """Deterministic size coverage, not performance-driven sample selection."""
    if per_session <= 0:
        return list(pairs)
    sessions = defaultdict(list)
    for pair in pairs:
        sessions[pair["session"]].append(pair)
    selected = []
    for session in sorted(sessions):
        pool = sessions[session]
        def width(pair):
            values = [(side["bbox"][2] - side["bbox"][0])
                      for side in pair["images"].values() if side.get("bbox")]
            return min(values) if values else math.inf
        ordered = sorted(pool, key=lambda pair: (width(pair), pair["pair_sequence"]))
        if len(ordered) <= per_session:
            selected.extend(ordered)
        elif per_session == 1:
            selected.append(ordered[len(ordered) // 2])
        else:
            selected.extend(ordered[round((len(ordered) - 1) * i / (per_session - 1))]
                            for i in range(per_session))
    return sorted(selected, key=lambda pair: (pair["session"], pair["pair_sequence"]))


def box_iou(a, b) -> float:
    if not a or not b:
        return 0.0
    intersection = max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    union = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1]) + max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1]) - intersection
    return intersection / union if union > 0 else 0.0


def center(box: dict) -> list[float]:
    return [(box["bbox"][0] + box["bbox"][2]) / 2,
            (box["bbox"][1] + box["bbox"][3]) / 2]


def top_detection(prediction: dict | None) -> dict | None:
    boxes = [] if prediction is None else prediction.get("boxes", [])
    return max(boxes, key=lambda box: box["confidence"]) if boxes else None


def source_roots(data_root: Path, variant_root: Path | None) -> dict[str, Path]:
    result = {"original": data_root.resolve(strict=True)}
    if variant_root is not None:
        result["reverse_false_repair"] = variant_root.resolve(strict=True)
    return result


def verify_sources(manifest: dict, roots: dict[str, Path], *, images=True) -> int:
    checked = 0
    for source in manifest["sources"]:
        if not images and source["path"].lower().endswith(".png"):
            continue
        if source["root"] not in roots:
            raise ValueError("explicit --variant-root is required for this index")
        path = safe_child(roots[source["root"]], source["path"])
        if path.stat().st_size != source["size_bytes"] or file_hash(path) != source["sha256"]:
            raise ValueError(f"protected source hash mismatch: {source['path']}")
        checked += 1
    return checked


def validate_prediction(row: dict, config_sha256: str) -> tuple[str, int]:
    if (not isinstance(row, dict) or row.get("schema") != "workstation-feature-free-prediction-v1"
            or row.get("config_sha256") != config_sha256
            or not isinstance(row.get("image_sha256"), str) or len(row["image_sha256"]) != 64
            or type(row.get("imgsz")) is not int or row["imgsz"] < 32 or row["imgsz"] % 32
            or not isinstance(row.get("environment_sha256"), str) or len(row["environment_sha256"]) != 64):
        raise ValueError("prediction cache schema/configuration identity mismatch")
    width, height = row.get("width"), row.get("height")
    if type(width) is not int or type(height) is not int or min(width, height) <= 0:
        raise ValueError("prediction cache raster missing")
    if not isinstance(row.get("boxes"), list):
        raise ValueError("prediction cache boxes missing")
    for box in row["boxes"]:
        if (not isinstance(box, dict) or not finite_sequence(box.get("bbox"), 4)
                or type(box.get("class_id")) is not int or box["class_id"] < 0
                or not isinstance(box.get("confidence"), (int, float))
                or not math.isfinite(box["confidence"]) or not 0 <= box["confidence"] <= 1):
            raise ValueError("prediction cache detector values invalid")
        x1, y1, x2, y2 = box["bbox"]
        if not (-1e-5 <= x1 <= x2 <= width + 1e-5 and -1e-5 <= y1 <= y2 <= height + 1e-5):
            raise ValueError("prediction cache coordinates are not native raster pixels")
    if row.get("error") is None:
        for key in ("predict_wall_ms", "read_hash_decode_ms"):
            value = row.get(key)
            if not isinstance(value, (float, int)) or isinstance(value, bool) or not math.isfinite(value) or value < 0:
                raise ValueError("prediction cache timing missing/nonfinite")
    elif not isinstance(row["error"], str) or not row["error"] or row["boxes"]:
        raise ValueError("prediction cache error state invalid")
    return row["image_sha256"], row["imgsz"]


def read_prediction_cache(path: Path, *, config_sha256: str) -> dict[tuple[str, int], dict]:
    cache = {}
    path = owned_output_path(path.parent, path.name)
    if not path.exists():
        return cache
    # A torn final append is recoverable in our own output, with the exact tail preserved.
    with owned_open(path, "r+b") as stream:
        good_end = 0
        missing_delimiter = False
        while True:
            line = stream.readline()
            if not line:
                break
            try:
                row = json.loads(line)
            except (json.JSONDecodeError, UnicodeDecodeError):
                rest = stream.read()
                if rest.strip():
                    raise ValueError("nonterminal prediction cache corruption; original output retained")
                tail = line + rest
                backup = path.with_name(path.name + ".torn-" + hashlib.sha256(tail).hexdigest()[:12])
                if not backup.exists():
                    with owned_open(backup, "xb") as writer:
                        writer.write(tail)
                stream.truncate(good_end)
                break
            key = validate_prediction(row, config_sha256)
            if key in cache:
                raise ValueError("duplicate prediction cache identity")
            cache[key] = row
            good_end = stream.tell()
            missing_delimiter = not line.endswith(b"\n")
        if missing_delimiter:
            stream.seek(0, 2)
            stream.write(b"\n")
    return cache


def validate_cache_environment(predictions: dict, history: list[dict], current: str | None = None) -> None:
    registered = {row.get("environment_sha256") for row in history}
    observed = {row.get("environment_sha256") for row in predictions.values()}
    if observed and (not registered or not observed <= registered):
        raise ValueError("prediction cache lacks matching execution environment provenance")
    if len(observed) > 1 or len(registered) > 1:
        raise ValueError("mixed runtime/GPU timing distributions cannot be pooled")
    if current is not None and registered and registered != {current}:
        raise ValueError("resume runtime/GPU changed; timing distributions must not be pooled")


def environment_history(output: Path, config_sha256: str) -> list[dict]:
    path = owned_output_path(output, "execution_environment.json")
    if not path.exists():
        return []
    value = json.loads(path.read_text(encoding="utf-8"))
    if (value.get("schema") != "workstation-feature-free-environment-v1"
            or value.get("config_sha256") != config_sha256 or not isinstance(value.get("executions"), list)):
        raise ValueError("execution environment schema/configuration mismatch")
    return value["executions"]


def compare_predictions(pairs: list[dict], predictions: dict, sizes: list[int], output: Path,
                        *, association_iou=0.1) -> dict:
    """Compare same attempts with frozen geometry; do not claim independent accuracy."""
    groups = defaultdict(Counter)
    pixel_changes = defaultdict(list)
    position_changes = defaultdict(list)
    comparison_path = owned_output_path(output, "pair_comparison.jsonl")
    summary_path = owned_output_path(output, "comparison_summary.json")
    temporary = owned_output_path(output, ".pair_comparison.jsonl.part")
    if temporary.exists():
        with owned_open(temporary, "r+b"):
            pass
        temporary.rename(owned_output_path(output, ".pair_comparison." + uuid.uuid4().hex + ".preserved"))
    with owned_open(temporary, "x") as stream:
        for pair in pairs:
            for size in sizes:
                group = groups[str(size)]
                group["pairs"] += 1
                top, associated, side_info = {}, {}, {}
                for side, image in pair["images"].items():
                    prediction = predictions.get((image.get("sha256"), size)) if image.get("verified") else None
                    chosen = top_detection(prediction)
                    top[side] = chosen
                    overlap = box_iou(None if chosen is None else chosen["bbox"], image.get("bbox"))
                    associated[side] = chosen is not None and overlap >= association_iou
                    info = dict(detected=chosen is not None, overlap_with_recorded_box=overlap,
                                historical_box_associated=associated[side],
                                prediction_error=None if prediction is None else prediction.get("error"))
                    if chosen:
                        uv = center(chosen)
                        change = [a - b for a, b in zip(uv, image["center"])]
                        info.update(chosen=chosen, center_px=uv, center_change_px=change,
                                    historical_class_equal=chosen["class_id"] == image["class_id"],
                                    historical_same_class_candidates=sum(box["class_id"] == image["class_id"] for box in prediction["boxes"]))
                        group["detected_images"] += 1
                        group["historical_class_equal_images"] += info["historical_class_equal"]
                        if associated[side]:
                            pixel_changes[str(size) + "/abs_du_px"].append(abs(change[0]))
                            pixel_changes[str(size) + "/abs_dv_px"].append(abs(change[1]))
                    group["historical_box_associated_images"] += associated[side]
                    side_info[side] = info
                both = all(top.get(side) is not None for side in ("left", "right"))
                same_class = both and top["left"]["class_id"] == top["right"]["class_id"]
                both_associated = all(associated.get(side) for side in ("left", "right"))
                group["both_detected_pairs"] += both
                group["same_class_pairs"] += same_class
                group["both_historical_box_associated_pairs"] += both_associated
                methods = []
                for method in pair["methods"]:
                    result = (geometry_change(method, center(top["left"]), center(top["right"])) if both
                              else dict(computed=False, reason="missing_detection"))
                    key = f"{size}/{method['variant']}/{method['method_id']}"
                    groups[key]["pairs"] += 1
                    groups[key]["computed"] += result["computed"]
                    groups[key]["both_forward"] += bool(result.get("both_forward"))
                    groups[key]["same_class_and_associated"] += same_class and both_associated
                    if same_class and both_associated and result.get("output_position_change_m") is not None:
                        position_changes[key].append(result["output_position_change_m"])
                    methods.append(dict(variant=method["variant"], method_id=method["method_id"],
                                        correspondence_eligible=bool(same_class), **result))
                row = dict(pair_id=pair["pair_id"], session=pair["session"], pair_sequence=pair["pair_sequence"],
                           imgsz=size, sides=side_info, both_detected=both,
                           same_class=same_class, historical_box_associated=both_associated, methods=methods)
                stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
    def stats(values):
        return dict(n=len(values), median=quantile(values, .5), p95=quantile(values, .95), maximum=max(values) if values else None)
    timings = {}
    for size in sizes:
        values = [row["predict_wall_ms"] for (sha, number), row in predictions.items()
                  if number == size and row.get("predict_wall_ms") is not None]
        timings[str(size)] = stats(values)
    summary = dict(schema="workstation-feature-free-benchmark-summary-v1", pairs=len(pairs), sizes=sizes,
                   groups={key: dict(value) for key, value in sorted(groups.items())},
                   associated_center_changes={key: stats(value) for key, value in sorted(pixel_changes.items())},
                   associated_same_class_output_changes_m={key: stats(value) for key, value in sorted(position_changes.items())},
                   predict_wall_ms=timings, association_iou=association_iou, gt_state="not_connected",
                   interpretation="overlap uses recorded predictions, not ground truth; output/center changes are not accuracy improvement; finite signed geometry is retained even for class-mismatched diagnostic rows")
    # Re-generated summaries are disposable views over immutable config/raw prediction rows.
    os.replace(temporary, comparison_path)
    atomic_json(summary_path, summary)
    return summary


def benchmark(index_path: Path, data_root: Path, output: Path, *, weights: Path,
              variant_root: Path | None = None, sizes=(416, 640, 960, 1280), device="0",
              confidence=.01, iou=.45, warmup=3, per_session=0, resume=False) -> dict:
    manifest, all_pairs = load_index(index_path)
    roots = source_roots(data_root, variant_root)
    destination = protect_output(output, roots.values())
    weights = weights.expanduser().resolve(strict=True)
    if not weights.is_file() or weights.suffix.lower() != ".pt":
        raise ValueError("an existing local .pt weight file is required; never download weights")
    if weights.is_relative_to(destination):
        raise ValueError("model weights may not be inside benchmark output")
    if not sizes or len(set(sizes)) != len(sizes) or any(type(n) is not int or n < 32 or n % 32 for n in sizes):
        raise ValueError("unique positive multiple-of-32 input sizes required")
    if not (0 < confidence <= 1 and 0 < iou <= 1) or warmup < 1 or per_session < 0:
        raise ValueError("invalid benchmark thresholds or sample size")
    pairs = select_pairs(all_pairs, per_session)
    images = {}
    for pair in pairs:
        for image in pair["images"].values():
            if image.get("verified"):
                images.setdefault(image["sha256"], image)
    config = dict(schema="workstation-feature-free-benchmark-v1", index_sha256=file_hash(index_path),
                  pairs_sha256=manifest["pairs_sha256"], selected_pair_ids_sha256=canonical_hash([p["pair_id"] for p in pairs]),
                  weights_sha256=file_hash(weights), weights_name=weights.name, sizes=list(sizes), device=str(device),
                  confidence=confidence, iou=iou, warmup=warmup, per_session=per_session,
                  fp16=False, batch=1, rect=True, class_gate=False, torch_cpu_threads=2,
                  selected_pairs=len(pairs), unique_images=len(images),
                  timing="CUDA-synchronized prediction wall time; image read/hash/decode excluded and separately recorded",
                  source_policy="explicit local weights; YOLO_OFFLINE=true; YOLO_AUTOINSTALL=false",
                  selection="app highest confidence, no historical class or GT used to select the primary detection")
    from importlib.metadata import version
    config["library_versions"] = {name: version(name) for name in ("torch", "ultralytics", "opencv-python", "numpy")}
    config["implementation_sha256"] = {name: file_hash(Path(__file__).with_name(name)) for name in
                                      ("feature_free_replay.py", "feature_free_replay_data.py",
                                       "feature_free_replay_geometry.py", "feature_free_replay_benchmark.py")}
    config_sha256 = canonical_hash(config)
    destination.mkdir(parents=True, exist_ok=True)
    for name in ("benchmark_config.json", "predictions.jsonl", "execution_environment.json",
                 "pair_comparison.jsonl", "comparison_summary.json", "runtime"):
        owned_output_path(destination, name)
    config_path = owned_output_path(destination, "benchmark_config.json")
    if config_path.exists():
        if not resume:
            raise FileExistsError("benchmark output exists; explicitly use --resume or a new directory")
        if json.loads(config_path.read_text()) != config:
            raise ValueError("resume rejected: model, dataset, sample, thresholds or device changed")
    else:
        if resume:
            raise ValueError("resume requires an existing owned benchmark config")
        if any((destination / name).exists() and (destination / name).stat().st_size
               for name in ("predictions.jsonl", "execution_environment.json")):
            raise ValueError("orphan benchmark cache cannot be adopted by a fresh configuration")
        write_json_new(config_path, config)
    verified_metadata = verify_sources(manifest, roots, images=False)
    predictions = read_prediction_cache(destination / "predictions.jsonl", config_sha256=config_sha256)
    reused_count = len(predictions)
    history = environment_history(destination, config_sha256)
    validate_cache_environment(predictions, history)
    expected = {(sha, size) for sha in images for size in sizes}
    if set(predictions) - expected:
        raise ValueError("unexpected cache identities")
    pending = expected - set(predictions)
    if pending:
        runtime = owned_output_path(destination, "runtime")
        runtime.mkdir(exist_ok=True)
        os.environ.update(YOLO_CONFIG_DIR=str(runtime), MPLCONFIGDIR=str(runtime / "mpl"),
                          TORCH_HOME=str(runtime / "torch"), YOLO_AUTOINSTALL="false", YOLO_OFFLINE="true")
        import cv2
        import torch
        from ultralytics import YOLO
        from ultralytics.cfg import DEFAULT_CFG_DICT
        from Workstation.workstation_core.media_stream.detections import detections_from_ultralytics_result
        if str(device) != "cpu" and not torch.cuda.is_available():
            raise RuntimeError("CUDA is unavailable; CPU fallback is intentionally disabled")
        torch.set_num_threads(2)
        model = YOLO(str(weights))
        precision = {"quantize": 32} if "quantize" in DEFAULT_CFG_DICT else {"half": False}
        gpu = str(device) != "cpu"
        properties = torch.cuda.get_device_properties(int(device)) if gpu else None
        driver = None
        if gpu:
            try:
                driver = subprocess.run(["nvidia-smi", "--query-gpu=uuid,driver_version", "--format=csv,noheader"],
                                        check=True, capture_output=True, text=True, timeout=5).stdout.strip().splitlines()[int(device)]
            except (OSError, subprocess.SubprocessError, IndexError):
                driver = "unavailable"
        fingerprint = dict(library_versions=config["library_versions"], cuda_version=torch.version.cuda,
                           gpu_name=None if properties is None else properties.name,
                           gpu_uuid=None if properties is None else str(getattr(properties, "uuid", "unavailable")),
                           gpu_memory_bytes=None if properties is None else properties.total_memory,
                           driver_identity=driver, device=str(device))
        environment_sha256 = canonical_hash(fingerprint)
        validate_cache_environment(predictions, history, environment_sha256)
        def synchronize():
            if gpu:
                torch.cuda.synchronize(int(device))
        def predict(frame, size):
            synchronize()
            started = time.perf_counter()
            result = model.predict(frame, imgsz=size, conf=confidence, iou=iou, device=device,
                                   verbose=False, save=False, rect=True, batch=1, **precision)[0]
            synchronize()
            elapsed = (time.perf_counter() - started) * 1000
            if tuple(result.orig_shape) != tuple(frame.shape[:2]):
                raise ValueError("model result lost the native image raster contract")
            boxes = [dict(bbox=[box.x1, box.y1, box.x2, box.y2], confidence=box.confidence,
                          class_id=box.class_id, class_name=box.class_name)
                     for box in detections_from_ultralytics_result(result, names=model.names)]
            return boxes, elapsed, {key: float(value) for key, value in result.speed.items()}
        first = next(iter(images.values()))
        frame = cv2.imread(str(safe_child(roots["original"], first["path"])))
        if frame is None:
            raise ValueError("warmup source image failed decode")
        for size in sizes:
            for _ in range(warmup):
                predict(frame, size)
        environment = dict(started_utc=datetime.now(timezone.utc).isoformat(), environment_sha256=environment_sha256,
                           fingerprint=fingerprint,
                           versions={name: version(name) for name in ("torch", "ultralytics", "opencv-python", "numpy")},
                           actual_parameter_device=str(next(model.model.parameters()).device),
                           actual_parameter_dtype=str(next(model.model.parameters()).dtype), precision_arguments=precision,
                           gpu_name=torch.cuda.get_device_name(int(device)) if gpu else None,
                           cuda_version=torch.version.cuda, source_metadata_checked=verified_metadata)
        if gpu and not environment["actual_parameter_device"].startswith("cuda"):
            raise RuntimeError("requested CUDA but actual model parameters are not on CUDA")
        if environment["actual_parameter_dtype"] != "torch.float32":
            raise RuntimeError("FP32 was requested but actual model parameters have a different dtype")
        atomic_json(destination / "execution_environment.json",
                    dict(schema="workstation-feature-free-environment-v1", config_sha256=config_sha256,
                         executions=history + [environment]))
        with owned_open(owned_output_path(destination, "predictions.jsonl"), "a") as stream:
            for index, (sha, image) in enumerate(images.items()):
                order = list(sizes) if index % 2 == 0 else list(reversed(sizes))
                missing = [size for size in order if (sha, size) not in predictions]
                if not missing:
                    continue
                started = time.perf_counter()
                source = safe_child(roots["original"], image["path"])
                payload = source.read_bytes()
                if hashlib.sha256(payload).hexdigest() != sha:
                    raise ValueError("native image changed since index was built")
                import numpy as np
                frame = cv2.imdecode(np.frombuffer(payload, np.uint8), cv2.IMREAD_COLOR)
                if frame is None or frame.shape[:2] != (image["height"], image["width"]):
                    raise ValueError("native PNG decode/raster mismatch")
                decode_ms = (time.perf_counter() - started) * 1000
                for size in missing:
                    boxes, elapsed, speeds = predict(frame, size)
                    row = dict(schema="workstation-feature-free-prediction-v1", config_sha256=config_sha256,
                               environment_sha256=environment_sha256,
                               image_sha256=sha, representative_path=image["path"], imgsz=size,
                               width=image["width"], height=image["height"], boxes=boxes,
                               predict_wall_ms=elapsed, read_hash_decode_ms=decode_ms, model_speed_ms=speeds,
                               error=None)
                    validate_prediction(row, config_sha256)
                    stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
                    stream.flush()
                    predictions[(sha, size)] = row
                if (index + 1) % 100 == 0 or index + 1 == len(images):
                    print(f"BENCH {index + 1}/{len(images)} unique images; {len(predictions)}/{len(expected)} predictions", flush=True)
        if file_hash(weights) != config["weights_sha256"]:
            raise ValueError("model weights changed during benchmark")
    checked = verify_sources(manifest, roots, images=True)
    summary = compare_predictions(pairs, predictions, list(sizes), destination)
    summary.update(source_files_rechecked=checked, raw_predictions=len(predictions),
                   unique_images=len(images), source_bytes_unchanged=True,
                   reused_prediction_count=reused_count)
    if {row["environment_sha256"] for row in predictions.values()} and len({row["environment_sha256"] for row in predictions.values()}) != 1:
        raise ValueError("mixed prediction environments cannot share one latency summary")
    atomic_json(destination / "comparison_summary.json", summary)
    return summary
