#!/usr/bin/env python3
"""Future YOLOv8n gate; training requires --run, a bound human review, and local weights."""
import argparse
from datetime import datetime
import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path
import re

from weights import verify
from source import SOURCE_PREPARATION_VERSION, digest, write_json

REVIEW_SCHEMA = "uav-prepared-dataset-review-v1"
EXPECTED_SOURCE_DOMAIN = "AirSim simulated UAV sequences"
EXPECTED_TARGET_DOMAIN = "PX4/Gazebo X500"
ULTRALYTICS_SOFTWARE_SOURCE_URL = (
    "https://github.com/ultralytics/ultralytics/blob/v8.3.78/ultralytics/utils/downloads.py")
ULTRALYTICS_CITATION_SOURCE_URL = (
    "https://github.com/ultralytics/ultralytics/blob/v8.3.78/CITATION.cff")
ULTRALYTICS_MODEL_DOCS_URL = "https://docs.ultralytics.com/models/yolov8"
OFFICIAL_BASE_WEIGHT_ASSET_URL = (
    "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt")


def sequence_split_digest(sequence_splits):
    """Stable hash used by review and training receipts for the sequence split map."""
    return hashlib.sha256(json.dumps(sequence_splits, sort_keys=True).encode()).hexdigest()


def _review_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Prepared-dataset review requires non-empty {field}")


def _expected_contact_sheets(source_root, provenance):
    """Verify the source pairing report and return its exact per-camera preview hashes."""
    source_root = Path(source_root).resolve()
    pairing_path = source_root / "pairing_validation.json"
    pairing_contract = provenance.get("pairing_validation") or {}
    expected_pairing_sha256 = pairing_contract.get("sha256")
    if (pairing_contract.get("passed") is not True or not expected_pairing_sha256
            or not pairing_path.is_file() or digest(pairing_path) != expected_pairing_sha256):
        raise ValueError("Review requires the provenance-matched pairing_validation.json")
    pairing = json.loads(pairing_path.read_text())
    splits = provenance.get("sequence_splits")
    if (pairing.get("passed") is not True or pairing.get("sequence_splits") != splits
            or pairing.get("archive") != provenance.get("archive")):
        raise ValueError("Review pairing report differs from prepared provenance")

    checks = pairing.get("sequence_checks")
    if not isinstance(checks, list) or {item.get("sequence") for item in checks} != set(splits):
        raise ValueError("Review pairing report does not cover every prepared sequence")
    expected = []
    seen_sequences = set()
    for check in checks:
        sequence = check.get("sequence")
        if sequence in seen_sequences:
            raise ValueError("Review pairing report has duplicate sequence checks")
        seen_sequences.add(sequence)
        if not re.fullmatch(r"AirSim (?:[1-9]|10)", sequence or ""):
            raise ValueError("Review pairing report has an unexpected sequence name")
        cameras = check.get("camera_frame_counts")
        if not isinstance(cameras, dict) or len(cameras) < 2:
            raise ValueError("Review requires at least two checked cameras per sequence")
        for camera in sorted(cameras, key=lambda value: int(value)):
            if not camera.isdigit() or int(camera) < 1:
                raise ValueError("Review pairing report has an invalid camera id")
            relative = f"pairing_previews/{sequence.replace(' ', '_')}_cam{camera}.jpg"
            preview = (source_root / relative).resolve()
            if not preview.is_relative_to(source_root) or not preview.is_file():
                raise ValueError(f"Review contact sheet is missing: {relative}")
            expected.append({"path": relative, "sha256": digest(preview)})
    return sorted(expected, key=lambda row: row["path"])


def validate_review_receipt(review_path, provenance_path, source_root, provenance):
    """Fail closed unless a human review accepts these exact prepared inputs."""
    review_path = Path(review_path)
    if not review_path.is_file():
        raise ValueError("Prepared-dataset review receipt is required before training")
    try:
        review = json.loads(review_path.read_text())
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError("Prepared-dataset review receipt is unreadable JSON") from error
    if not isinstance(review, dict) or review.get("schema") != REVIEW_SCHEMA:
        raise ValueError(f"Prepared-dataset review schema must be {REVIEW_SCHEMA}")
    if review.get("decision") != "accepted":
        raise ValueError("Prepared-dataset review decision must be accepted")
    _review_text(review.get("reviewer"), "reviewer")
    reviewed_at = review.get("reviewed_at_utc")
    try:
        timestamp = datetime.fromisoformat(reviewed_at.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as error:
        raise ValueError("Prepared-dataset review requires an ISO-8601 UTC reviewed_at_utc") from error
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("Prepared-dataset review timestamp must include a UTC offset")
    if timestamp.utcoffset().total_seconds() != 0:
        raise ValueError("Prepared-dataset review timestamp must be UTC")

    sequence_splits = provenance.get("sequence_splits")
    if not isinstance(sequence_splits, dict) or not sequence_splits:
        raise ValueError("Prepared provenance has no sequence split map to review")
    expected_binding = {
        "prepared_provenance_sha256": digest(provenance_path),
        "sequence_split_sha256": sequence_split_digest(sequence_splits),
    }
    for field, expected in expected_binding.items():
        if review.get(field) != expected:
            raise ValueError(f"Prepared-dataset review {field} does not match current inputs")

    distribution = review.get("distribution_review")
    if not isinstance(distribution, dict) or distribution.get("reviewed") is not True:
        raise ValueError("Prepared-dataset distribution review is required")
    reviewed_splits = distribution.get("reviewed_splits")
    if (not isinstance(reviewed_splits, list) or len(reviewed_splits) != len(set(reviewed_splits))
            or set(reviewed_splits) != set(sequence_splits.values())):
        raise ValueError("Distribution review must cover every prepared split")
    _review_text(distribution.get("summary"), "distribution review summary")

    semantic_review = review.get("contact_sheet_semantic_mask_review")
    if not isinstance(semantic_review, dict) or semantic_review.get("reviewed") is not True:
        raise ValueError("Contact-sheet and semantic mask review is required")
    _review_text(semantic_review.get("summary"), "contact-sheet/semantic mask review summary")
    expected_sheets = _expected_contact_sheets(source_root, provenance)
    if semantic_review.get("contact_sheets") != expected_sheets:
        raise ValueError("Contact-sheet review must list every current per-camera sheet with its SHA256")

    coverage = review.get("intended_target_domain_coverage")
    if not isinstance(coverage, dict) or coverage.get("reviewed") is not True:
        raise ValueError("Intended target-domain coverage review is required")
    if coverage.get("source_domain") != EXPECTED_SOURCE_DOMAIN:
        raise ValueError(f"Review source_domain must be {EXPECTED_SOURCE_DOMAIN!r}")
    if coverage.get("target_domain") != EXPECTED_TARGET_DOMAIN:
        raise ValueError(f"Review target_domain must be {EXPECTED_TARGET_DOMAIN!r}")
    _review_text(coverage.get("assessment"), "target-domain coverage assessment")
    _review_text(coverage.get("known_gaps"), "target-domain known-gaps assessment")
    if coverage.get("accepted_for_experiment") is not True:
        raise ValueError("Reviewer must explicitly accept the source/target-domain gap for this experiment")
    return review


def _verify_staged_source_metadata(dataset_root, source_root, provenance):
    """Require exact manifest/pairing copies and the preparation identity in provenance."""
    dataset_root, source_root = Path(dataset_root).resolve(), Path(source_root).resolve()
    artifact_records = provenance.get("source_metadata_artifacts")
    if not isinstance(artifact_records, dict):
        raise ValueError("Prepared provenance is missing staged source metadata hashes")
    preparation = provenance.get("source_preparation")
    if (not isinstance(preparation, dict)
            or preparation.get("version") != SOURCE_PREPARATION_VERSION
            or not re.fullmatch(r"[0-9a-f]{64}", preparation.get("script_sha256_at_import", ""))
            or not isinstance(preparation.get("python_version_at_import"), str)
            or not preparation["python_version_at_import"].strip()):
        raise ValueError("Prepared provenance is missing a valid source preparation identity")
    package_versions = preparation.get("package_versions_at_import")
    required_packages = {"numpy", "Pillow", "opencv-python"}
    if (not isinstance(package_versions, dict) or not required_packages.issubset(package_versions)
            or any(not isinstance(package_versions[name], str) or not package_versions[name].strip()
                   for name in required_packages)):
        raise ValueError("Prepared provenance is missing source preparation runtime package versions")

    source_manifest = source_root / "manifest.json"
    staged_manifest = dataset_root / "manifest.json"
    manifest_record = artifact_records.get("manifest")
    input_manifest_sha256 = provenance.get("input_manifest_sha256")
    if (not isinstance(manifest_record, dict) or manifest_record.get("path") != "manifest.json"
            or manifest_record.get("sha256") != input_manifest_sha256
            or not source_manifest.is_file() or not staged_manifest.is_file()):
        raise ValueError("Prepared source manifest copy/hash record is missing")
    source_manifest_bytes, staged_manifest_bytes = source_manifest.read_bytes(), staged_manifest.read_bytes()
    manifest_sha256 = hashlib.sha256(source_manifest_bytes).hexdigest()
    if (source_manifest_bytes != staged_manifest_bytes or manifest_sha256 != input_manifest_sha256
            or digest(staged_manifest) != manifest_record.get("sha256")):
        raise ValueError("Staged manifest differs from the source-root manifest or provenance hash")

    try:
        manifest = json.loads(staged_manifest_bytes)
        source_pairing_relative = Path(manifest["pairing_validation"])
    except (KeyError, TypeError, json.JSONDecodeError) as error:
        raise ValueError("Staged source manifest has no valid pairing_validation reference") from error
    if source_pairing_relative.is_absolute() or ".." in source_pairing_relative.parts:
        raise ValueError("Source pairing_validation reference must stay inside source-root")
    source_pairing = (source_root / source_pairing_relative).resolve()
    if not source_pairing.is_relative_to(source_root):
        raise ValueError("Source pairing_validation reference escapes source-root")
    staged_pairing = dataset_root / "pairing_validation.json"
    pairing_record = artifact_records.get("pairing_validation")
    pairing_contract = provenance.get("pairing_validation") or {}
    if (not isinstance(pairing_record, dict) or pairing_record.get("path") != "pairing_validation.json"
            or pairing_record.get("sha256") != pairing_contract.get("sha256")
            or pairing_record.get("sha256") != manifest.get("pairing_validation_sha256")
            or not source_pairing.is_file() or not staged_pairing.is_file()):
        raise ValueError("Prepared pairing-validation copy/hash record is missing")
    source_pairing_bytes, staged_pairing_bytes = source_pairing.read_bytes(), staged_pairing.read_bytes()
    pairing_sha256 = hashlib.sha256(source_pairing_bytes).hexdigest()
    if (source_pairing_bytes != staged_pairing_bytes or pairing_sha256 != pairing_record.get("sha256")
            or digest(staged_pairing) != pairing_record.get("sha256")):
        raise ValueError("Staged pairing-validation report differs from source-root or provenance hash")


def build_model_identity_manifest(record, outputs, status):
    """Separate software-family identity from exact trained checkpoint bytes."""
    weight_receipt = record["initial_weights_receipt"]
    runtime_packages = record["runtime_packages"]
    return {
        "schema": "uav-model-identity-v1",
        "record_scope": (
            "Run-bound software identity, verified software citation metadata, and exact checkpoint-byte identity; "
            "not a scholarly article or model-paper citation."),
        "run_status": status,
        "software_identity": {
            "model_family": record["model_family"],
            "framework": "Ultralytics",
            "package": "ultralytics",
            "version": runtime_packages["ultralytics"],
            "software_source_url": ULTRALYTICS_SOFTWARE_SOURCE_URL,
            "model_docs_url": ULTRALYTICS_MODEL_DOCS_URL,
            "official_base_weight_asset_url": OFFICIAL_BASE_WEIGHT_ASSET_URL,
            "official_software_citation": {
                "type": "software",
                "title": "Ultralytics YOLO",
                "authors": ["Glenn Jocher", "Jing Qiu", "Ayush Chaurasia"],
                "citation_version": "8.0.0",
                "release_date": "2023-01-10",
                "url": "https://github.com/ultralytics/ultralytics",
                "source_url": ULTRALYTICS_CITATION_SOURCE_URL,
                "license": "AGPL-3.0",
            },
        },
        "initial_base_weight": {
            "source_url": weight_receipt["source_url"],
            "asset_id": weight_receipt["asset_id"],
            "sha256": weight_receipt["sha256"],
            "receipt_sha256": record["initial_weights_receipt_sha256"],
        },
        "fine_tuned_checkpoints": {
            key: outputs.get(f"weights/{key}.pt")
            for key in ("best", "last")
        },
        "training_framework_runtime": {
            "torch": runtime_packages["torch"],
            "torchvision": runtime_packages["torchvision"],
        },
        "identity_note": (
            "Model family and software version identify the implementation lineage; checkpoint SHA256 and byte count identify exact trained files. "
            "Inference runtime and replay freeze are recorded separately."
        ),
    }


def finish_receipt(run_dir, record, status):
    """Hash completed training outputs; paths are package-relative, never checkout-absolute."""
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / ".gitignore").write_text("*\n")
    outputs = {}
    for relative in ("weights/best.pt", "weights/last.pt", "results.csv", "args.yaml"):
        path = run_dir / relative
        if path.is_file():
            outputs[relative] = {"sha256": digest(path), "bytes": path.stat().st_size}
    required = {"weights/best.pt", "weights/last.pt", "results.csv"}
    if status == "completed" and not required.issubset(outputs):
        status = "incomplete_outputs"
    identity_path = run_dir / "model_identity_manifest.json"
    write_json(identity_path, build_model_identity_manifest(record, outputs, status))
    identity_sha256 = digest(identity_path)
    outputs["model_identity_manifest.json"] = {
        "sha256": identity_sha256, "bytes": identity_path.stat().st_size}
    result = {**record, "status": status, "output_artifacts": outputs,
              "model_identity_manifest": "model_identity_manifest.json",
              "model_identity_manifest_sha256": identity_sha256,
              "class_names": ["UAV"], "release_gate": "held-out PX4/Gazebo evaluation pending"}
    write_json(run_dir / "training_run_manifest.json", result)
    return result


def gate(dataset, weights, receipt, review_receipt, source_root):
    dataset = Path(dataset)
    report = json.loads((dataset.parent / "provenance.json").read_text())
    allowed = {f"AirSim {i}" for i in range(1, 11)}
    if (report.get("synthetic_fixture") or report.get("class_names") != ["UAV"]
            or not report.get("archive_member_hashes_verified")
            or not report.get("pairing_validation", {}).get("passed")
            or report.get("current_study_excluded") is not True
            or not set(report["sequence_splits"]).issubset(allowed)):
        raise ValueError("Training requires archive-verified external AirSim-only UAV preparation")
    expected_yaml = "train: images/train\nval: images/val\ntest: images/test\nnames:\n  0: UAV\n"
    if dataset.read_text() != expected_yaml:
        raise ValueError("Dataset YAML differs from the prepared local split contract")
    expected_files = set()
    for row in report["samples"]:
        split, sample_id = row["split"], row["id"]
        if split != report["sequence_splits"][row["sequence"]]:
            raise ValueError("Sequence split changed")
        for category, suffix, key in (("images", ".png", "image_sha256"), ("labels", ".txt", "label_sha256")):
            path = dataset.parent / category / split / (sample_id + suffix)
            if not path.resolve().is_relative_to(dataset.parent.resolve()) or digest(path) != row[key]:
                raise ValueError("Prepared image/label hash mismatch")
            if category == "images" and row[key] in report.get("forbidden_training_image_sha256", []):
                raise ValueError("Current-study/held-out image hash encountered")
            expected_files.add(path)
    actual_files = {p for category in ("images", "labels") for p in (dataset.parent / category).rglob("*") if p.is_file()}
    if actual_files != expected_files:
        raise ValueError("Unexpected image/label files added to prepared dataset")
    _verify_staged_source_metadata(dataset.parent, source_root, report)
    review = validate_review_receipt(review_receipt, dataset.parent / "provenance.json", source_root, report)
    return verify(weights, receipt), review, digest(review_receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--weights", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--source-root", required=True, type=Path,
                        help="verified source root containing the provenance-matched pairing report and contact sheets")
    parser.add_argument("--review", required=True, type=Path,
                        help="human-accepted prepared_dataset_review.json bound to this provenance and split")
    parser.add_argument("--batch", type=int, default=2)
    parser.add_argument("--device", default="0")
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--run", action="store_true", help="explicitly start the future experiment")
    args = parser.parse_args()
    weight_receipt, dataset_review, dataset_review_sha256 = gate(
        args.data, args.weights, args.receipt, args.review, args.source_root)
    if args.batch < 1:
        parser.error("--batch must be positive")
    for package, expected in {"torch": "2.5.1", "torchvision": "0.20.1", "ultralytics": "8.3.78"}.items():
        if importlib.metadata.version(package).split("+")[0] != expected:
            raise ValueError(f"Required {package}=={expected}")
    plan = {"weights_sha256": weight_receipt["sha256"],
            "prepared_dataset_review_sha256": dataset_review_sha256, "batch": args.batch,
            "device": args.device, "imgsz": 1280, "seed": 20261110, "class_names": ["UAV"]}
    print(json.dumps(plan, indent=2))
    if args.run:
        import torch
        from ultralytics import YOLO
        model = YOLO(str(args.weights.resolve()))
        config = Path(__file__).with_name("train-config.yaml")
        provenance_path = args.data.parent / "provenance.json"
        provenance = json.loads(provenance_path.read_text())
        record = {"schema": "uav-training-run-v1", "prepared_provenance_sha256": digest(provenance_path),
                  "prepared_dataset_review": dataset_review,
                  "prepared_dataset_review_sha256": dataset_review_sha256,
                  "dataset_yaml_sha256": digest(args.data),
                  "sequence_split_sha256": sequence_split_digest(provenance["sequence_splits"]),
                  "sequence_splits": provenance["sequence_splits"],
                  "initial_weights_receipt": weight_receipt, "initial_weights_receipt_sha256": digest(args.receipt),
                  "training_config_sha256": digest(config), "model_family": "YOLOv8n",
                  "model_config": model.model.yaml, "seed": 20261110, "imgsz": 1280, "epochs": 100,
                  "batch": args.batch, "device": args.device,
                  "python": platform.python_version(), "platform": platform.platform(),
                  "runtime_packages": {p: importlib.metadata.version(p) for p in ("torch", "torchvision", "ultralytics", "numpy", "Pillow", "opencv-python")},
                  "cuda_runtime": torch.version.cuda,
                  "gpu_names": [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]}
        try:
            model.train(cfg=str(config), data=str(args.data.resolve()), batch=args.batch, device=args.device,
                        project=str(args.project), name="yolov8n_uav_seed20261110")
        except BaseException as error:
            run_dir = getattr(getattr(model, "trainer", None), "save_dir", args.project / "yolov8n_uav_seed20261110")
            finish_receipt(run_dir, {**record, "error_type": type(error).__name__}, "failed")
            raise
        receipt = finish_receipt(model.trainer.save_dir,
                                 {**record, "epochs_completed": model.trainer.epoch + 1}, "completed")
        if receipt["status"] != "completed":
            raise RuntimeError("Training ended without required hashable outputs; inspect training_run_manifest.json")


if __name__ == "__main__":
    main()
