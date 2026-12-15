#!/usr/bin/env python3
"""Freeze/replay an explicit one-class detector without replacing historical assets.

Only bag images and image/pair identity indices enter inference. Coordinates are
original-image OpenCV optical [u,v] pixels (right,down), one camera per row;
no NED/FRD/stereo-center/world position conversion happens in this adapter.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.metadata
import json
import math
import os
import platform
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNTIME_PACKAGES = ("ultralytics", "torch", "torchvision", "numpy", "opencv-python", "zstandard", "PyYAML")
OUTPUTS = ("observations_left.jsonl", "observations_right.jsonl", "paired_observations.jsonl", "observation_summary.json")
SCHEMA = "stereo_v1_1_new_detector_replay_v1"


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n")


def separate(left, right):
    left, right = Path(left).resolve(), Path(right).resolve()
    if left == right or left.is_relative_to(right) or right.is_relative_to(left):
        raise ValueError("source and derived output roots must not overlap")


def validate_config(config):
    if not re.fullmatch(r"[0-9a-f]{64}", config["sha256"]):
        raise ValueError("explicit lowercase SHA-256 required")
    if config["class_name"] != "UAV" or config["inference_max_det"] != 1:
        raise ValueError("one-class UAV / max_det=1 contract required")
    for name in ("confidence", "nms_iou", "target_hz"):
        if not math.isfinite(config[name]):
            raise ValueError(f"non-finite {name}")
    if not (0 <= config["confidence"] <= 1 and 0 < config["nms_iou"] <= 1 and config["target_hz"] > 0):
        raise ValueError("invalid confidence/NMS/rate")
    if not isinstance(config["inference_imgsz_px"], int) or config["inference_imgsz_px"] <= 0:
        raise ValueError("positive integer image size required")


def validate_lock(lock):
    if set(lock) != {"python", "packages"} or set(lock["packages"]) != set(RUNTIME_PACKAGES):
        raise ValueError("runtime lock must pin Python and every inference package")
    if any(not isinstance(v, str) or not re.fullmatch(r"[0-9][0-9A-Za-z.+_-]*", v)
           for v in [lock["python"], *lock["packages"].values()]):
        raise ValueError("exact runtime versions required; wildcards/ranges are forbidden")


def runtime_lock():
    return {"python": platform.python_version(), "packages": {
        package: importlib.metadata.version(package) for package in RUNTIME_PACKAGES}}


def source_inventory(attempt):
    # Deliberate allowlist: GT, telemetry, calibration truth, cached detections,
    # evaluation outputs and training labels are never opened here.
    files = [attempt / "image_index.jsonl", attempt / "pair_index.jsonl"]
    for side in ("left", "right"):
        bag = attempt / "raw_images_or_lossless_bag" / side
        databases = sorted(bag.glob("*.db3"))
        if not databases:
            raise ValueError(f"no frozen {side} SQLite source bag")
        files += [bag / "metadata.yaml", *databases]
    inventory = {}
    for path in files:
        if not path.resolve().is_relative_to(attempt):
            raise ValueError("source file escapes attempt owner")
        inventory[path.relative_to(attempt).as_posix()] = sha(path)
    return inventory


def freeze(attempt, weights, expected_sha, lock_path, provenance, manifest_path,
           *, confidence, nms_iou, imgsz, target_hz, device):
    attempt, weights, manifest_path = map(lambda p: Path(p).resolve(), (attempt, weights, manifest_path))
    separate(attempt, manifest_path.parent)
    lock = read(lock_path)
    validate_lock(lock)
    config = {"sha256": expected_sha, "class_name": "UAV", "ultralytics_version": lock["packages"]["ultralytics"],
              "confidence": confidence, "nms_iou": nms_iou, "inference_imgsz_px": imgsz,
              "inference_max_det": 1, "target_hz": target_hz, "device": device}
    validate_config(config)
    if sha(weights) != expected_sha:
        raise ValueError("explicit weights hash mismatch")
    # Persist only relative paths; replay requires the same portable directory layout.
    value = {"schema_version": SCHEMA, "attempt_from_manifest": os.path.relpath(attempt, manifest_path.parent),
             "weights_from_manifest": os.path.relpath(weights, manifest_path.parent),
             "source_sha256": source_inventory(attempt), "detector": config, "runtime": lock,
             "training_provenance": read(provenance), "training_provenance_sha256": sha(provenance),
             "code_sha256": {name: sha(HERE / name) for name in (Path(__file__).name, "postprocess_detections.py")},
             "coordinate_contract": "original optical image [u,v] pixels, +u right, +v down; separate left/right cameras",
             "selection_policy": "highest-confidence class 0 after NMS; no GT-based selection or fallback",
             "dataset_source_identifier": "https://doi.org/10.5281/zenodo.14878618",
             "inference_inputs": ["rgb8 bag image pixels", "image_index identity", "pair_index identity"],
             "replay_status_at_freeze": "NOT_RUN"}
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    write(manifest_path, value)
    return value


def verify(manifest_path):
    manifest_path = Path(manifest_path).resolve()
    value = read(manifest_path)
    if value["schema_version"] != SCHEMA:
        raise ValueError("unsupported replay manifest")
    validate_config(value["detector"])
    validate_lock(value["runtime"])
    for field in ("attempt_from_manifest", "weights_from_manifest"):
        if Path(value[field]).is_absolute():
            raise ValueError("absolute dependency in replay manifest")
    attempt = (manifest_path.parent / value["attempt_from_manifest"]).resolve()
    weights = (manifest_path.parent / value["weights_from_manifest"]).resolve()
    if source_inventory(attempt) != value["source_sha256"] or sha(weights) != value["detector"]["sha256"]:
        raise ValueError("frozen source or weights changed")
    for name in (Path(__file__).name, "postprocess_detections.py"):
        if sha(HERE / name) != value["code_sha256"].get(name):
            raise ValueError("frozen producer source changed")
    return value, attempt, weights


def replay(manifest_path, output):
    value, attempt, weights = verify(manifest_path)
    output = Path(output).resolve()
    separate(attempt, output)
    if output.exists():
        raise FileExistsError("new derived output directory required")
    if runtime_lock() != value["runtime"]:
        raise ValueError("installed runtime differs from frozen exact versions")
    # ROS message ABI is provided by the sourced ROS environment; record it below.
    import torch
    from ultralytics import YOLO
    model = YOLO(str(weights))
    names = model.names
    if names != {0: "UAV"}:
        raise ValueError(f"weights must expose exactly {{0: 'UAV'}}, got {names!r}")
    del model
    torch.manual_seed(0)
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    post = importlib.import_module("postprocess_detections")
    config = value["detector"]
    # process() already owns letterbox inverse, pixel hashes, all-frame statuses,
    # pairing and existing output schema. Substitute only its process-local asset
    # manifest; the historical model manifest and producer files stay unchanged.
    output.mkdir(parents=True, exist_ok=False)
    asset = output / "detector_asset.json"
    write(asset, config)
    observations = output / "observations"
    previous = post.MODEL_MANIFEST
    try:
        post.MODEL_MANIFEST = asset
        summary = post.process(attempt, observations, weights, config["device"],
                               target_hz=config["target_hz"], parameter_source=SCHEMA)
    finally:
        post.MODEL_MANIFEST = previous
    # Freeze/post-verify also detects source mutation during inference.
    verify(manifest_path)
    errors = sum(side["inference_error"] for side in summary["counts"].values())
    receipt = {"schema_version": SCHEMA, "status": "INFERENCE_ERRORS" if errors else "REPLAY_COMPLETE_NO_INFERENCE_ERRORS",
               "manifest_sha256": sha(manifest_path), "source_sha256": value["source_sha256"],
               "output_sha256": {name: sha(observations / name) for name in OUTPUTS},
               "detector": config, "runtime": runtime_lock(), "ros_distro": os.environ.get("ROS_DISTRO"),
               "deterministic_algorithms_requested": True, "seed": 0,
               "cuda_build": torch.version.cuda, "counts": summary["counts"]}
    write(output / "replay_receipt.json", receipt)
    if errors:
        raise RuntimeError("inference failures preserved; output is not admissible")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    lock = sub.add_parser("runtime-lock", help="capture exact installed versions, no inference")
    lock.add_argument("--output", type=Path, required=True)
    freeze_parser = sub.add_parser("freeze")
    for flag in ("attempt", "weights", "runtime-lock", "training-provenance", "manifest"):
        freeze_parser.add_argument("--" + flag, type=Path, required=True)
    freeze_parser.add_argument("--weights-sha256", required=True)
    for flag in ("confidence", "nms-iou", "target-hz"):
        freeze_parser.add_argument("--" + flag, type=float, required=True)
    freeze_parser.add_argument("--imgsz", type=int, required=True)
    freeze_parser.add_argument("--device", required=True)
    for action in ("verify", "replay"):
        command = sub.add_parser(action)
        command.add_argument("--manifest", type=Path, required=True)
        if action == "replay":
            command.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "runtime-lock":
        value = runtime_lock(); validate_lock(value); write(args.output, value)
    elif args.action == "freeze":
        freeze(args.attempt, args.weights, args.weights_sha256, args.runtime_lock, args.training_provenance,
               args.manifest, confidence=args.confidence, nms_iou=args.nms_iou, imgsz=args.imgsz,
               target_hz=args.target_hz, device=args.device)
    elif args.action == "verify":
        verify(args.manifest)
    else:
        replay(args.manifest, args.output)
    print(json.dumps({"status": args.action.upper() + "_COMPLETE"}))


if __name__ == "__main__":
    main()
