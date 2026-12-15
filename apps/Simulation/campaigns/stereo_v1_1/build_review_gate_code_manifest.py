#!/usr/bin/env python3
"""Write a portable SHA-256 manifest for the code used in a reviewer run."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
from typing import Iterable


REPOSITORY_ROOT = Path(__file__).resolve().parents[4]
SOURCE_FILES = (
    ".gitignore",
    "apps/Simulation/campaigns/stereo_v1_1/analyze_campaign.py",
    "apps/Simulation/campaigns/stereo_v1_1/analysis_execution.py",
    "apps/Simulation/campaigns/stereo_v1_1/analysis_inputs.py",
    "apps/Simulation/campaigns/stereo_v1_1/analysis_variant_comparison.py",
    "apps/Simulation/campaigns/stereo_v1_1/bag_index.py",
    "apps/Simulation/campaigns/stereo_v1_1/derived_artifacts.py",
    "apps/Simulation/campaigns/stereo_v1_1/generate_drone_rtk_observations.py",
    "apps/Simulation/campaigns/stereo_v1_1/gt_alignment.py",
    "apps/Simulation/campaigns/stereo_v1_1/gps_yaw90.py",
    "apps/Simulation/campaigns/stereo_v1_1/trajectory_contract.py",
    "apps/Simulation/campaigns/stereo_v1_1/analyze_raw39_primary.py",
    "apps/Simulation/campaigns/stereo_v1_1/raw39_primary_report.py",
    "apps/Simulation/campaigns/stereo_v1_1/raw39_primary_report_workbook.mjs",
    "apps/Simulation/campaigns/stereo_v1_1/calibration_solver.py",
    "apps/Simulation/campaigns/stereo_v1_1/camera_frame_contract.py",
    "apps/Simulation/campaigns/stereo_v1_1/generate_sensor_observations.py",
    "apps/Simulation/campaigns/stereo_v1_1/paper_reanalysis_statistics.py",
    "apps/Simulation/campaigns/stereo_v1_1/new_detector_replay.py",
    "apps/Simulation/campaigns/stereo_v1_1/postprocess_detections.py",
    "apps/Simulation/campaigns/stereo_v1_1/admit_new_detector_raw39.py",
    "apps/Simulation/campaigns/stereo_v1_1/check_review_gate_acceptance.py",
    "apps/Simulation/campaigns/stereo_v1_1/REVIEW_GATE_ACCEPTANCE.md",
    "apps/Simulation/campaigns/stereo_v1_1/prepare_review_gate_receipt.py",
    "apps/Simulation/campaigns/stereo_v1_1/build_review_gate_code_manifest.py",
    "apps/Simulation/campaigns/stereo_v1_1/test_build_review_gate_code_manifest.py",
    "apps/Simulation/campaigns/stereo_v1_1/run_image_loss_sensitivity.py",
    "apps/Simulation/campaigns/stereo_v1_1/test_run_image_loss_sensitivity_outputs.py",
    "apps/Simulation/campaigns/stereo_v1_1/run_initial_yaw_sensitivity.py",
    "apps/Simulation/campaigns/stereo_v1_1/run_paper_review_permutation_analysis.py",
    "apps/Simulation/campaigns/stereo_v1_1/IMAGE_LOSS_CONTRACT.md",
    "apps/Simulation/campaigns/stereo_v1_1/PAPER_REVIEW_ANALYSES.md",
    "apps/Simulation/campaigns/stereo_v1_1/uav_training_source/README.md",
    "apps/Simulation/campaigns/stereo_v1_1/uav_training_source/source.py",
    "apps/Simulation/campaigns/stereo_v1_1/uav_training_source/extract_and_manifest.py",
    "apps/Simulation/campaigns/stereo_v1_1/uav_training_source/train_future.py",
    "apps/Simulation/campaigns/stereo_v1_1/uav_training_source/weights.py",
    "apps/Simulation/campaigns/stereo_v1_1/uav_training_source/train-config.yaml",
    "apps/Simulation/campaigns/stereo_v1_1/uav_training_source/requirements-source.txt",
    "apps/Simulation/campaigns/stereo_v1_1/uav_training_source/requirements-train.txt",
    "apps/Simulation/campaigns/stereo_v1_1/uav_training_source/test_source.py",
    "apps/Simulation/campaigns/stereo_v1_1/test_new_detector_replay.py",
    "apps/Simulation/campaigns/stereo_v1_1/test_admit_new_detector_raw39.py",
    "apps/Simulation/campaigns/stereo_v1_1/test_review_gate_acceptance.py",
    "apps/Simulation/tests/test_run_image_loss_sensitivity.py",
    "apps/Simulation/tests/test_stereo_v1_1_calibration_solver.py",
    "apps/Simulation/tests/test_paper_review_run_output_roots.py",
    "apps/Simulation/tests/test_prepare_review_gate_receipt.py",
    "apps/Simulation/tests/test_raw39_analysis_inputs.py",
    "apps/Simulation/tests/test_raw39_primary_report.py",
)
PACKAGE_NAMES = ("torch", "torchvision", "ultralytics", "numpy", "Pillow", "opencv-python")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def package_versions() -> dict[str, str | None]:
    versions: dict[str, str | None] = {}
    for package in PACKAGE_NAMES:
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    return versions


def git_revision(root: Path) -> dict[str, str | None]:
    try:
        revision = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, check=True,
            capture_output=True, text=True, timeout=5,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return {"status": "UNAVAILABLE", "revision": None}
    return {"status": "AVAILABLE", "revision": revision}


def build_manifest(
    root: Path,
    output: Path,
    source_files: Iterable[str] = SOURCE_FILES,
) -> dict[str, object]:
    root = Path(root).resolve()
    output = Path(output)
    if not output.is_absolute():
        output = root / output
    output = output.resolve()

    files = []
    seen: set[str] = set()
    for relative in source_files:
        if relative in seen:
            raise ValueError(f"duplicate source path: {relative}")
        seen.add(relative)
        candidate = (root / relative).resolve()
        if not candidate.is_relative_to(root):
            raise ValueError(f"source path escapes repository root: {relative}")
        if not candidate.is_file():
            raise FileNotFoundError(f"required source file is missing: {relative}")
        files.append({
            "path": Path(relative).as_posix(),
            "bytes": candidate.stat().st_size,
            "sha256": sha256_file(candidate),
        })

    try:
        python = platform.python_version()
    except Exception:  # pragma: no cover - platform metadata is runtime-provided
        python = sys.version.split()[0]
    return {
        "schema": "review-gate-code-manifest-v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "path_contract": "all source paths are repository-relative POSIX paths",
        "git": git_revision(root),
        "runtime": {
            "python": python,
            "platform": platform.platform(),
            "packages": package_versions(),
        },
        "files": files,
    }


def main(argv: list[str] | None = None, *,
         source_files: Iterable[str] = SOURCE_FILES) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path,
                        help="output path, normally <RUN_ROOT>/analysis/code_manifest.json")
    parser.add_argument("--root", type=Path, default=REPOSITORY_ROOT,
                        help="repository root; defaults to the root derived from this script")
    args = parser.parse_args(argv)
    result = build_manifest(args.root, args.output, source_files)
    destination = args.output if args.output.is_absolute() else args.root / args.output
    destination = destination.resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    try:
        output_locator = destination.relative_to(args.root.resolve()).as_posix()
    except ValueError:
        output_locator = destination.name
    print(json.dumps({"status": "PASS", "output": output_locator,
                      "file_count": len(result["files"]), "git_status": result["git"]["status"]},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
