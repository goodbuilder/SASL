from __future__ import annotations

import json
from pathlib import Path

import pytest

from campaigns.stereo_v1_1 import run_image_loss_sensitivity as sensitivity


def _jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def _synthetic_new_detector_bundle(tmp_path: Path):
    campaign = tmp_path / "campaign"
    raw = campaign / "raw" / "G0-P0-R01" / "a01"
    detector_root = tmp_path / "detector-new"
    detector = detector_root / "G0-P0-R01" / "a01"
    campaign.mkdir(parents=True)
    (campaign / "run_status.json").write_text('{"schema_version":"fixture"}\n', encoding="utf-8")

    index = [{"image_timestamp_ns": 1_000_000_000 + i * 1_000_000,
              "frame_id": f"L{i:03d}"} for i in range(200)]
    pair_index = [{"pair_id": f"pair-{i:03d}", "simulation_epoch": 0} for i in range(200)]
    _jsonl(raw / "image_index.jsonl", index)
    _jsonl(raw / "pair_index.jsonl", pair_index)
    _jsonl(raw / "events.jsonl", [
        {"event": "science_start", "simulation_epoch": 0, "simulation_timestamp_ns": 900_000_000},
        {"event": "science_end", "simulation_epoch": 0, "simulation_timestamp_ns": 1_300_000_000},
    ])

    # Deliberately place stale, visibly different detections in the raw attempt.
    # The paired-loss runner must read the explicit detector-root bundle below.
    stale_left = [{"frame_id": f"L{i:03d}", "detection_status": "DETECTED",
                   "bbox_center_uv_px": [11.0, 12.0], "image_width_px": 1280,
                   "image_height_px": 720} for i in range(200)]
    stale_right = [{"frame_id": f"R{i:03d}", "detection_status": "DETECTED",
                    "bbox_center_uv_px": [13.0, 14.0], "image_width_px": 1280,
                    "image_height_px": 720} for i in range(200)]
    _jsonl(raw / "observations_left.jsonl", stale_left)
    _jsonl(raw / "observations_right.jsonl", stale_right)
    _jsonl(raw / "paired_observations.jsonl", [
        {"pair_id": f"pair-{i:03d}", "left_frame_id": f"L{i:03d}",
         "right_frame_id": f"R{i:03d}", "simulation_epoch": 0,
         "pair_midpoint_timestamp_ns": 1_000_000_000 + i * 1_000_000}
        for i in range(200)
    ])

    new_left = [{**row, "bbox_center_uv_px": [21.0, 22.0]} for row in stale_left]
    new_right = [{**row, "bbox_center_uv_px": [23.0, 24.0]} for row in stale_right]
    _jsonl(detector / "observations_left.jsonl", new_left)
    _jsonl(detector / "observations_right.jsonl", new_right)
    # Keep exact source pairing, but put the new detector output in its own root.
    (detector / "paired_observations.jsonl").write_bytes((raw / "paired_observations.jsonl").read_bytes())
    detector_summary = {
        "schema_version": "stereo_v1_1_yolo_observation_v1", "status": "COMPLETE",
        "run_id": "G0-P0-R01", "attempt_id": "a01",
        "model_sha256": "a" * 64, "ultralytics_version": "8.4.127",
        "pinned_ultralytics_version": "8.4.127", "confidence": 0.1,
        "nms_iou": 0.7, "inference_imgsz_px": 736, "parameter_source": "fixture",
        "image_index_sha256": sensitivity._sha256(raw / "image_index.jsonl"),
        "pair_index_sha256": sensitivity._sha256(raw / "pair_index.jsonl"),
    }
    (detector / "observation_summary.json").write_text(
        json.dumps(detector_summary, sort_keys=True) + "\n", encoding="utf-8")
    slot = {"run_id": "G0-P0-R01", "attempts": [{"attempt_id": "a01", "recording_path": "raw/G0-P0-R01/a01"}]}
    manifest = sensitivity._build_detector_manifest(campaign, detector_root, [slot],
                                                      required_run_ids=("G0-P0-R01",))
    manifest_path = tmp_path / "detector_source_manifest.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True) + "\n", encoding="utf-8")
    return campaign, detector_root, slot, manifest_path, raw


def test_explicit_detector_manifest_uses_new_observations_not_cached_attempt_files(tmp_path):
    campaign, detector_root, slot, manifest_path, _raw = _synthetic_new_detector_bundle(tmp_path)
    manifest, directories = sensitivity._validate_detector_manifest(
        manifest_path, campaign, detector_root, [slot], required_run_ids=("G0-P0-R01",))
    pairs, summary = sensitivity._image_pairs_from_detector_directory(
        campaign, slot, directories["G0-P0-R01"])
    assert manifest["detector"]["model_sha256"] == "a" * 64
    assert summary["both_detected_science_pair_count"] == 200
    assert len(pairs) == 200
    assert pairs[0]["left_uv_px"] == [21.0, 22.0]
    assert pairs[0]["right_uv_px"] == [23.0, 24.0]
    manifest_sha = sensitivity._sha256(manifest_path)
    assert sensitivity._verify_huber_detector_provenance(
        campaign, [slot], {"detector_source_manifest_sha256": manifest_sha},
        manifest, manifest_sha, required_run_ids=("G0-P0-R01",)
    ) == "MATCHED_HUBER_EXPLICIT_DETECTOR_MANIFEST_BINDING"
    with pytest.raises(ValueError, match="cannot reuse archived Huber fits"):
        sensitivity._verify_huber_detector_provenance(
            campaign, [slot], {}, manifest, manifest_sha,
            required_run_ids=("G0-P0-R01",))


def test_detector_manifest_rejects_changed_output_hash(tmp_path):
    campaign, detector_root, slot, manifest_path, _raw = _synthetic_new_detector_bundle(tmp_path)
    detector_output = detector_root / "G0-P0-R01" / "a01" / "observations_left.jsonl"
    detector_output.write_text(detector_output.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="detector output hash mismatch"):
        sensitivity._validate_detector_manifest(
            manifest_path, campaign, detector_root, [slot], required_run_ids=("G0-P0-R01",))


def test_selected_pair_identity_is_loss_independent_and_required_for_huber_reuse():
    pairs = [{"pair_id": f"pair-{i:03d}", "left_uv_px": [1.0, 2.0],
              "right_uv_px": [3.0, 4.0]} for i in range(200)]
    huber_case = {"calibration_run_id": "G0-P0-R01", "mc_seed": 5,
                  "method": "A_rtk_independent", "attitude_variant": "RPY_IMU",
                  "data_scope": "matched_200", "selected_pair_ids": [row["pair_id"] for row in pairs]}
    sensitivity._assert_huber_pair_identity(huber_case, pairs, run_id="G0-P0-R01", trial=5,
                                             method="A_rtk_independent", variant="RPY_IMU")
    fingerprint_huber = sensitivity._paired_input_hashes(pairs, {"sensor": 7}, [{"rtk": 8}], {"yaw": 0})
    fingerprint_squared = sensitivity._paired_input_hashes(pairs, {"sensor": 7}, [{"rtk": 8}], {"yaw": 0})
    assert fingerprint_huber == fingerprint_squared
    huber_case["selected_pair_ids"] = [row["pair_id"] for row in pairs[:-1]]
    with pytest.raises(ValueError, match="pair IDs differ"):
        sensitivity._assert_huber_pair_identity(huber_case, pairs, run_id="G0-P0-R01", trial=5,
                                                 method="A_rtk_independent", variant="RPY_IMU")


def _synthetic_raw39_replay_bundle(tmp_path: Path, monkeypatch):
    run_root = tmp_path / "fresh-run"
    analysis_root = run_root / "analysis"
    raw_root = run_root / "source_campaign"
    observations_root = analysis_root / "preprocessing" / "observations"
    gt_root = analysis_root / "frozen_inputs" / "ground_truth_views_v1"
    analysis_root.mkdir(parents=True)
    gt_root.mkdir(parents=True)
    primary = analysis_root / "primary"
    primary.mkdir()
    gt_manifest = analysis_root / "frozen_inputs" / "ground_truth_views_manifest_v1.json"
    gt_manifest.write_text('{"schema_version":"fixture"}\n', encoding="utf-8")
    protocol = analysis_root / "frozen_inputs" / "parent_spec_v1_2.json"
    protocol.parent.mkdir(parents=True, exist_ok=True)
    protocol.write_text('{"schema_version":"fixture"}\n', encoding="utf-8")
    raw_root.mkdir()
    (raw_root / "run_status.json").write_text('{"schema_version":"fixture"}\n', encoding="utf-8")

    slots, frozen_runs = [], []
    raw_pairs = [{"pair_id": "pair-000", "left_frame_id": "L000",
                  "right_frame_id": "R000", "simulation_epoch": 0,
                  "pair_midpoint_timestamp_ns": 1_000_000_000}]
    raw_index = [{"image_timestamp_ns": 1_000_000_000, "frame_id": "L000"}]
    stale = [{"frame_id": "L000", "detection_status": "DETECTED",
              "bbox_center_uv_px": [11.0, 12.0], "image_width_px": 1280,
              "image_height_px": 720}]
    for index in range(39):
        run_id, attempt_id = f"RUN-{index:02d}", "a01"
        recording = f"recordings/{run_id}/{attempt_id}"
        raw_attempt = raw_root / recording
        _jsonl(raw_attempt / "image_index.jsonl", raw_index)
        _jsonl(raw_attempt / "pair_index.jsonl", raw_pairs)
        _jsonl(raw_attempt / "events.jsonl", [
            {"event": "science_start", "simulation_epoch": 0,
             "simulation_timestamp_ns": 900_000_000},
            {"event": "science_end", "simulation_epoch": 0,
             "simulation_timestamp_ns": 1_100_000_000},
        ])
        _jsonl(raw_attempt / "observations_left.jsonl", stale)
        _jsonl(raw_attempt / "observations_right.jsonl", stale)
        _jsonl(raw_attempt / "paired_observations.jsonl", raw_pairs)
        (raw_attempt / "camera_truth.json").write_text('{"fixture":true}\n', encoding="utf-8")
        (raw_attempt / "raw_state_index.jsonl").write_text('{"fixture":true}\n', encoding="utf-8")
        (raw_attempt / "checksums.sha256").write_text("fixture\n", encoding="utf-8")
        (raw_attempt / "run_manifest.json").write_text('{"fixture":true}\n', encoding="utf-8")
        source_names = ("image_index.jsonl", "pair_index.jsonl", "events.jsonl",
                        "camera_truth.json", "raw_state_index.jsonl",
                        "checksums.sha256", "run_manifest.json")
        source_hashes = {name: sensitivity._sha256(raw_attempt / name) for name in source_names}
        slots.append({"run_id": run_id, "attempts": [{"attempt_id": attempt_id,
            "recording_path": recording}]})
        frozen_runs.append({"run_id": run_id, "attempt_id": attempt_id,
            "recording_path": recording, "source_sha256": source_hashes})

    freeze = {"schema_version": "raw39_supplemental_replay_input_freeze_v1",
        "purpose": "supplemental_validation_only", "replace_paper_primary_results": False,
        "analysis_status": "NOT_RUN", "v0_position_errors_read": False,
        "old_analysis_results_reused_as_new": False,
        "source_campaign_status_sha256": sensitivity._sha256(raw_root / "run_status.json"),
        "selected_runs": frozen_runs,
        "detector": {"model_sha256": "a" * 64, "ultralytics_version": "8.4.127",
            "confidence": 0.1, "nms_iou": 0.7, "imgsz": 736, "target_hz": 20.0}}
    replay_path = analysis_root / "replay_input_freeze.json"
    replay_path.write_text(json.dumps(freeze, sort_keys=True) + "\n", encoding="utf-8")
    replay_sha = sensitivity._sha256(replay_path)
    detector_root = observations_root
    for frozen in frozen_runs:
        run_id, attempt_id = frozen["run_id"], frozen["attempt_id"]
        directory = detector_root / run_id / attempt_id
        left = [{"frame_id": "L000", "detection_status": "DETECTED",
                 "bbox_center_uv_px": [21.0, 22.0], "image_width_px": 1280,
                 "image_height_px": 720}]
        right = [{"frame_id": "R000", "detection_status": "DETECTED",
                  "bbox_center_uv_px": [23.0, 24.0], "image_width_px": 1280,
                  "image_height_px": 720}]
        _jsonl(directory / "observations_left.jsonl", left)
        _jsonl(directory / "observations_right.jsonl", right)
        _jsonl(directory / "paired_observations.jsonl", raw_pairs)
        summary = {"status": "COMPLETE", "run_id": run_id, "attempt_id": attempt_id,
            "model_sha256": "a" * 64, "ultralytics_version": "8.4.127",
            "pinned_ultralytics_version": "8.4.127", "confidence": 0.1,
            "nms_iou": 0.7, "inference_imgsz_px": 736, "requested_target_hz": 20.0,
            "image_index_sha256": frozen["source_sha256"]["image_index.jsonl"],
            "pair_index_sha256": frozen["source_sha256"]["pair_index.jsonl"]}
        (directory / "observation_summary.json").write_text(
            json.dumps(summary, sort_keys=True) + "\n", encoding="utf-8")
        output_hashes = {name: sensitivity._sha256(directory / name)
                         for name in sensitivity.FRESH_OBSERVATION_FILES}
        admission = {"status": "REPLAY_COMPLETE_NO_INFERENCE_ERRORS",
            "run_id": run_id, "attempt_id": attempt_id,
            "input_freeze_sha256": replay_sha,
            "source_sha256": frozen["source_sha256"], "output_sha256": output_hashes,
            "detector": freeze["detector"]}
        (directory / "replay_admission.json").write_text(
            json.dumps(admission, sort_keys=True) + "\n", encoding="utf-8")

    contract = {"schema_version": "raw39_supplemental_primary_contract_v1",
        "analysis_id": "synthetic_raw39", "purpose": "supplemental_validation_only",
        "replace_paper_primary_results": False,
        "input_root_from_output_root": "../source_campaign",
        "observations_root_from_output_root": "preprocessing/observations",
        "ground_truth_root_from_output_root": "frozen_inputs/ground_truth_views_v1",
        "ground_truth_manifest_from_output_root": "frozen_inputs/ground_truth_views_manifest_v1.json",
        "protocol_path_from_output_root": "frozen_inputs/parent_spec_v1_2.json"}
    (analysis_root / "analysis_contract.json").write_text(
        json.dumps(contract, sort_keys=True) + "\n", encoding="utf-8")

    def slots_for_raw_source(root, *, fresh_qc=False):
        assert root.resolve() == raw_root.resolve()
        return {}, slots

    def observation_dir(root, slot, observation_root=None):
        return observation_root / slot["run_id"] / slot["attempts"][-1]["attempt_id"]

    monkeypatch.setattr(sensitivity, "raw_source_slots", slots_for_raw_source)
    monkeypatch.setattr(sensitivity, "raw_observation_directory", observation_dir)
    context = sensitivity._fresh_run_context(run_root)
    return context, raw_root, slots


def test_fresh_raw39_manifest_handoff_uses_admitted_detector_outputs_only(tmp_path, monkeypatch):
    context, raw_root, slots = _synthetic_raw39_replay_bundle(tmp_path, monkeypatch)
    manifest_path, manifest = sensitivity._build_fresh_detector_manifest(context["run_root"])
    validated, directories = sensitivity._validate_fresh_detector_manifest(
        context, manifest_path, required_run_ids=("RUN-00",))
    slot = slots[0]
    pairs, summary = sensitivity._image_pairs_from_detector_directory(
        raw_root, slot, directories["RUN-00"])

    assert manifest_path == context["run_root"] / "analysis" / "detector_source_manifest.json"
    assert manifest["schema_version"] == sensitivity.FRESH_MANIFEST_SCHEMA
    assert len(validated["run_sources"]) == 39
    assert summary["both_detected_science_pair_count"] == 1
    assert pairs[0]["left_uv_px"] == [21.0, 22.0]
    assert pairs[0]["right_uv_px"] == [23.0, 24.0]
    assert pairs[0]["left_uv_px"] != [11.0, 12.0]


def test_fresh_raw39_path_rejects_missing_or_mismatched_manifest(tmp_path, monkeypatch):
    context, _raw_root, _slots = _synthetic_raw39_replay_bundle(tmp_path, monkeypatch)
    missing = context["run_root"] / "analysis" / "missing_detector_source_manifest.json"
    with pytest.raises(FileNotFoundError):
        sensitivity._validate_fresh_detector_manifest(context, missing)

    manifest_path, _manifest = sensitivity._build_fresh_detector_manifest(context["run_root"])
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["replay_input_freeze_sha256"] = "f" * 64
    manifest_path.write_text(json.dumps(manifest, sort_keys=True) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="does not match this raw39 analysis/replay freeze"):
        sensitivity._validate_fresh_detector_manifest(context, manifest_path)
