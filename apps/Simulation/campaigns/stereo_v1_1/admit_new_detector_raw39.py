#!/usr/bin/env python3
"""Read-only raw39 adapter converter; copy verified observations into a NEW root.

No inference, solver, GT projection, calibration or position metric is run.
Image optical [u,v] pixels and left/right identities pass through unchanged.
"""
from __future__ import annotations
import argparse
import json
import math
import os
import shutil
import sys
from pathlib import Path

import new_detector_replay as replay

HERE = Path(__file__).resolve().parent
SIM = HERE.parents[1]
sys.path.insert(0, str(SIM))
from campaigns.stereo_v1_1.analysis_inputs import observation_directory


def require(condition, message):
    if not condition:
        raise ValueError(message)


def matrix():
    return {(rig, path, rep) for rig, paths, repeats in (
        ("G0", ("P0", "P1", "P2", "P3", "P4", "V0"), 5),
        ("G1", ("P0", "P4", "V0"), 3)) for path in paths for rep in range(1, repeats + 1)}


def rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def relative_path(root, value):
    require(not Path(value).is_absolute(), "absolute package dependency")
    return (root / value).resolve()


def validate_observations(attempt, directory, run_id, attempt_id, detector):
    indices = rows(attempt / "image_index.jsonl")
    expected = {r["frame_id"]: r for r in indices}
    require(len(expected) == len(indices), "duplicate image identity")
    observations = {}
    for side in ("left", "right"):
        for row in rows(directory / f"observations_{side}.jsonl"):
            frame = row["frame_id"]
            require(frame in expected and frame not in observations, "unknown/duplicate observation frame")
            source = expected[frame]
            require(row["run_id"] == run_id and row["attempt_id"] == attempt_id, "observation run identity mismatch")
            require(row["camera_id"] == source["camera_id"] == side, "camera identity mismatch")
            for field in ("simulation_epoch", "image_timestamp_ns", "receive_timestamp_ns", "original_image_reference"):
                require(row[field] == source[field], f"source identity mismatch: {field}")
            require(row["yolo_weights_sha256"] == detector["sha256"] and row["ultralytics_version"] == detector["ultralytics_version"], "row detector identity mismatch")
            status = row["detection_status"]
            require(status in {"DETECTED", "NOT_DETECTED", "SKIPPED_RATE_LIMIT"}, "inference failure/invalid status")
            if status == "DETECTED":
                box, uv, confidence = row["bbox_xyxy_px"], row["bbox_center_uv_px"], row["confidence"]
                require(isinstance(box, list) and len(box) == 4 and isinstance(uv, list) and len(uv) == 2, "invalid optical box/center")
                require(all(isinstance(v, (int, float)) and math.isfinite(v) for v in box + uv + [confidence]), "nonfinite detection")
                x1, y1, x2, y2 = box
                require(0 <= x1 < x2 <= row["image_width_px"] and 0 <= y1 < y2 <= row["image_height_px"], "out-of-image bbox")
                require(uv == [(x1+x2)/2, (y1+y2)/2] and 0 <= confidence <= 1, "center/confidence contract")
            else:
                require(all(row[field] is None for field in ("bbox_xyxy_px", "bbox_center_uv_px", "confidence")), "missing detection must remain null")
            observations[frame] = row
    require(set(observations) == set(expected), "observation frame coverage incomplete")
    pairs = rows(attempt / "pair_index.jsonl")
    produced = rows(directory / "paired_observations.jsonl")
    require(len(pairs) == len(produced), "pair coverage incomplete")
    require(len({p["pair_id"] for p in pairs}) == len(pairs), "duplicate source pair")
    for source, result in zip(pairs, produced):
        require(all(result.get(key) == value for key, value in source.items()), "frozen pair identity changed")
        both = True
        for side in ("left", "right"):
            row = observations[source[f"{side}_frame_id"]]
            require(row["camera_id"] == side, "pair camera identity changed")
            for field, own_field in (("detection_status", "detection_status"), ("bbox_xyxy_px", "bbox_xyxy_px"), ("confidence", "confidence")):
                require(result[f"{side}_{field}"] == row[own_field], "pair detection differs from frame")
            both = both and row["detection_status"] == "DETECTED"
        require(result["valid_yolo_pair"] == both, "pair validity mismatch")
    summary = replay.read(directory / "observation_summary.json")
    require(summary["status"] == "COMPLETE", "producer did not complete")
    for side in ("left", "right"):
        own = [r for r in observations.values() if r["camera_id"] == side]
        counts = summary["counts"][side]
        require(counts["source_frames"] == len(own) and counts["inference_error"] == 0, "summary coverage/errors mismatch")
        for status, field in (("DETECTED", "detected"), ("NOT_DETECTED", "not_detected"), ("SKIPPED_RATE_LIMIT", "skipped_rate_limit")):
            require(counts[field] == sum(r["detection_status"] == status for r in own), "summary status counts mismatch")
    return len(indices)


def admit(source_freeze, expected_freeze_sha, attempts_manifest, protocol, output):
    source_freeze, attempts_manifest, protocol, output = (Path(p).resolve() for p in (source_freeze, attempts_manifest, protocol, output))
    require(replay.sha(source_freeze) == expected_freeze_sha, "source freeze hash mismatch")
    source = replay.read(source_freeze)
    raw = relative_path(source_freeze.parent, source["raw_root_from_analysis_root"])
    replay.separate(raw, output)
    require(not output.exists(), "new analysis root must not exist")
    require(source["purpose"] == "supplemental_validation_only" and source["replace_paper_primary_results"] is False, "source disposition mismatch")
    require(replay.sha(protocol) == source["parent_protocol_sha256"], "immutable parent protocol mismatch")
    spec = replay.read(protocol)
    require(spec.get("schema_version") == "stereo_calibration_campaign_v1_2" and spec.get("document_version") == "1.2", "protocol version mismatch")
    status = replay.read(raw / "run_status.json")
    require(replay.sha(raw / "run_status.json") == source["source_campaign_status_sha256"], "raw status changed")
    selected = source["selected_runs"]
    require(len(selected) == 39 and {(r["rig_group"], r["path_id"], r["repetition"]) for r in selected} == matrix(), "39-slot calibration/V0 matrix mismatch")
    require(len({r["run_id"] for r in selected}) == 39, "duplicate selected run")
    slots = {r["run_id"]: r for r in status["run_slots"]}
    require(status["planned_run_count"] == status["raw_data_ready_count"] == len(slots) == 39, "raw status census mismatch")
    entries = replay.read(attempts_manifest)["attempts"]
    mapped = {(e["run_id"], e["attempt_id"]): e for e in entries}
    require(len(entries) == len(mapped) == 39 and set(mapped) == {(r["run_id"], r["attempt_id"]) for r in selected}, "exactly 39 selected replay attempts required")
    validated = []
    identity = None
    for selected_run in selected:
        run_id, attempt_id = selected_run["run_id"], selected_run["attempt_id"]
        require(run_id == f'{selected_run["rig_group"]}-{selected_run["path_id"]}-R{selected_run["repetition"]:02d}', "run name/matrix mismatch")
        slot = slots[run_id]
        require(slot["status"] == "RAW_DATA_READY" and slot["collection_contract"]["schema_version"] == "1.1", "raw slot not ready")
        require(all(slot[field] == selected_run[field] for field in ("rig_group", "path_id", "repetition")), "slot metadata mismatch")
        require(slot["attempts"][-1]["attempt_id"] == attempt_id and slot["attempts"][-1]["recording_path"] == selected_run["recording_path"], "selected attempt changed")
        attempt = relative_path(raw, selected_run["recording_path"])
        require(attempt.is_relative_to(raw), "source escapes raw root")
        anchors = selected_run["source_sha256"]
        require({"checksums.sha256", "run_manifest.json", "image_index.jsonl", "pair_index.jsonl"}.issubset(anchors), "raw anchors missing")
        for name, digest in anchors.items():
            path = relative_path(attempt, name)
            require(path.is_relative_to(attempt) and replay.sha(path) == digest, "raw source anchor changed")
        run_manifest = replay.read(attempt / "run_manifest.json")
        require(run_manifest["run_id"] == run_id and run_manifest["attempt_id"] == attempt_id, "flight manifest identity mismatch")
        entry = mapped[(run_id, attempt_id)]
        manifest = relative_path(attempts_manifest.parent, entry["manifest"])
        execution = relative_path(attempts_manifest.parent, entry["execution"])
        receipt_path = execution / "replay_receipt.json"
        require(replay.sha(manifest) == entry["manifest_sha256"] and replay.sha(receipt_path) == entry["receipt_sha256"], "attempt manifest/receipt changed")
        frozen, frozen_attempt, weights = replay.verify(manifest)
        require(frozen_attempt == attempt, "adapter bound to different raw attempt")
        receipt = replay.read(receipt_path)
        require(receipt["status"] == "REPLAY_COMPLETE_NO_INFERENCE_ERRORS" and receipt["manifest_sha256"] == replay.sha(manifest), "adapter receipt not complete/bound")
        require(receipt["source_sha256"] == frozen["source_sha256"] and receipt["detector"] == frozen["detector"] and receipt["runtime"] == frozen["runtime"], "adapter identity drift")
        current = {key: frozen[key] for key in ("detector", "runtime", "training_provenance_sha256", "code_sha256")}
        if identity is None:
            identity = current
        require(current == identity, "mixed models/runtime/config/training provenance across attempts")
        directory = execution / "observations"
        require(set(receipt["output_sha256"]) == set(replay.OUTPUTS), "producer inventory mismatch")
        for name in replay.OUTPUTS:
            require(replay.sha(directory / name) == receipt["output_sha256"][name], "producer output changed")
        require(validate_observations(attempt, directory, run_id, attempt_id, frozen["detector"]) == selected_run["frame_count"], "frozen frame census mismatch")
        validated.append((selected_run, manifest, receipt_path, directory, receipt))
    # No output is created until every input passes. No V0 metric is opened.
    output.mkdir(parents=True)
    frozen_dir = output / "frozen_inputs"
    frozen_dir.mkdir()
    shutil.copyfile(source_freeze, frozen_dir / "parent_replay_input_freeze.json")
    shutil.copyfile(protocol, frozen_dir / "parent_spec_v1_2.json")
    shutil.copyfile(attempts_manifest, frozen_dir / "attempts_inventory.historical.json")
    frozen = {**source, "schema_version": "raw39_new_detector_replay_input_freeze_v1",
              "raw_root_from_analysis_root": os.path.relpath(raw, output), "detector": identity["detector"],
              "new_detector_identity": identity, "analysis_status": "NOT_RUN", "v0_position_errors_read": False,
              "old_analysis_results_reused_as_new": False, "parent_replay_freeze_sha256": expected_freeze_sha,
              "admission_code_sha256": {p.name: replay.sha(p) for p in sorted(HERE.glob("*.py"))},
              "attempts_inventory_sha256": replay.sha(attempts_manifest)}
    frozen["selected_count"] = 39
    frozen["calibration_runs"] = 31
    frozen["validation_runs"] = 8
    frozen["total_source_frames"] = sum(r["frame_count"] for r in selected)
    frozen.pop("created_utc_ns", None)
    replay.write(output / "replay_input_freeze.json", frozen)
    receipts = []
    for selected_run, manifest, receipt_path, directory, receipt in validated:
        run_id, attempt_id = selected_run["run_id"], selected_run["attempt_id"]
        destination = output / "preprocessing/observations" / run_id / attempt_id
        destination.mkdir(parents=True)
        for name in replay.OUTPUTS:
            shutil.copyfile(directory / name, destination / name)
            require(replay.sha(destination / name) == receipt["output_sha256"][name], "copy hash mismatch")
        shutil.copyfile(manifest, destination / "adapter_manifest.historical.json")
        shutil.copyfile(receipt_path, destination / "adapter_receipt.json")
        admission = {"status": "REPLAY_COMPLETE_NO_INFERENCE_ERRORS", "run_id": run_id, "attempt_id": attempt_id,
                     "input_freeze_sha256": replay.sha(output / "replay_input_freeze.json"),
                     "source_sha256": selected_run["source_sha256"], "output_sha256": receipt["output_sha256"],
                     "adapter_manifest_sha256": replay.sha(manifest), "adapter_receipt_sha256": replay.sha(receipt_path),
                     "detector": identity["detector"]}
        replay.write(destination / "replay_admission.json", admission)
        # Exercise the actual unchanged analyzer consumer against the new tree.
        require(observation_directory(raw, slots[run_id], output / "preprocessing/observations") == destination, "existing analyzer consumer mismatch")
        receipts.append({"run_id": run_id, "attempt_id": attempt_id, "admission_sha256": replay.sha(destination / "replay_admission.json")})
    replay.write(output / "new_detector_campaign_admission.json", {"schema_version": "raw39_new_detector_campaign_admission_v1",
        "status": "ADMITTED_BEFORE_CALIBRATION_AND_V0_METRICS", "selected_count": 39, "calibration_runs": 31, "validation_runs": 8,
        "replay_input_freeze_sha256": replay.sha(output / "replay_input_freeze.json"), "attempts": receipts,
        "optimizer_run": False, "v0_metrics_read": False, "coordinate_conversion": False})
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source-freeze", "attempts-manifest", "protocol-path", "output-root"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--source-freeze-sha256", required=True)
    args = parser.parse_args()
    admit(args.source_freeze, args.source_freeze_sha256, args.attempts_manifest, args.protocol_path, args.output_root)
    print("NEW_DETECTOR_RAW39_ADMITTED")


if __name__ == "__main__":
    main()
