"""Synthetic 39-slot converter contract; no detector or optimizer execution."""
import json
import tempfile
import unittest
from pathlib import Path
import admit_new_detector_raw39 as gate
import new_detector_replay as replay


class CampaignAdmission(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.raw = self.root / "raw"
        self.raw.mkdir()
        self.parent = self.root / "parent"
        self.parent.mkdir()
        self.weights = self.root / "weights.pt"
        self.weights.write_bytes(b"SYNTHETIC TEST WEIGHTS; NO INFERENCE")
        lock = self.root / "runtime.json"
        replay.write(lock, {"python": "3.10.12", "packages": {p: "1.2.3" for p in replay.RUNTIME_PACKAGES}})
        provenance = self.root / "training.json"
        replay.write(provenance, {"synthetic_fixture": True})
        selected, slots, entries = [], [], []
        for rig, path, rep in sorted(gate.matrix()):
            run = f"{rig}-{path}-R{rep:02d}"
            relative = f"recordings/{run}/a01"
            attempt = self.raw / relative
            attempt.mkdir(parents=True)
            replay.write(attempt / "run_manifest.json", {"run_id": run, "attempt_id": "a01"})
            (attempt / "checksums.sha256").write_text("SYNTHETIC ANCHOR\n")
            index, observations = [], {}
            for side in ("left", "right"):
                bag = attempt / "raw_images_or_lossless_bag" / side
                bag.mkdir(parents=True)
                (bag / "metadata.yaml").write_text("SYNTHETIC\n")
                (bag / f"{side}_0.db3").write_bytes(b"SYNTHETIC BAG")
                row = {"run_id": run, "attempt_id": "a01", "simulation_epoch": 0,
                       "frame_id": side+":0", "camera_id": side, "image_timestamp_ns": 100,
                       "receive_timestamp_ns": 101, "original_image_reference": side+"#1"}
                index.append(row)
                observations[side] = {**row, "detection_status": "DETECTED", "bbox_xyxy_px": [1., 2., 5., 6.],
                                      "bbox_center_uv_px": [3., 4.], "confidence": .8, "image_width_px": 10, "image_height_px": 10}
            pair = {"pair_id": "pair0", "left_frame_id": "left:0", "right_frame_id": "right:0", "simulation_epoch": 0}
            (attempt / "image_index.jsonl").write_text("".join(json.dumps(r)+"\n" for r in index))
            (attempt / "pair_index.jsonl").write_text(json.dumps(pair)+"\n")
            manifest = self.root / "replays" / run / "manifest.json"
            frozen = replay.freeze(attempt, self.weights, replay.sha(self.weights), lock, provenance, manifest,
                                   confidence=.1, nms_iou=.7, imgsz=736, target_hz=20., device="cpu")
            for row in observations.values():
                row["yolo_weights_sha256"] = frozen["detector"]["sha256"]
                row["ultralytics_version"] = frozen["detector"]["ultralytics_version"]
            execution = manifest.parent / "execution"
            directory = execution / "observations"
            directory.mkdir(parents=True)
            for side in ("left", "right"):
                (directory / f"observations_{side}.jsonl").write_text(json.dumps(observations[side])+"\n")
            paired = {**pair, "valid_yolo_pair": True}
            for side in ("left", "right"):
                for field in ("detection_status", "bbox_xyxy_px", "confidence"):
                    paired[f"{side}_{field}"] = observations[side][field]
            (directory / "paired_observations.jsonl").write_text(json.dumps(paired)+"\n")
            counts = {s: {"source_frames": 1, "inference_error": 0, "detected": 1, "not_detected": 0, "skipped_rate_limit": 0} for s in ("left", "right")}
            replay.write(directory / "observation_summary.json", {"status": "COMPLETE", "counts": counts})
            receipt = {"status": "REPLAY_COMPLETE_NO_INFERENCE_ERRORS", "manifest_sha256": replay.sha(manifest),
                       "source_sha256": frozen["source_sha256"], "detector": frozen["detector"], "runtime": frozen["runtime"],
                       "output_sha256": {name: replay.sha(directory / name) for name in replay.OUTPUTS}}
            replay.write(execution / "replay_receipt.json", receipt)
            entries.append({"run_id": run, "attempt_id": "a01", "manifest": str(manifest.relative_to(self.root)),
                            "execution": str(execution.relative_to(self.root)), "manifest_sha256": replay.sha(manifest),
                            "receipt_sha256": replay.sha(execution / "replay_receipt.json")})
            selected.append({"run_id": run, "attempt_id": "a01", "recording_path": relative,
                             "rig_group": rig, "path_id": path, "repetition": rep, "frame_count": 2,
                             "source_sha256": {name: replay.sha(attempt / name) for name in ("checksums.sha256", "run_manifest.json", "image_index.jsonl", "pair_index.jsonl")}})
            slots.append({"run_id": run, "rig_group": rig, "path_id": path, "repetition": rep, "status": "RAW_DATA_READY",
                          "collection_contract": {"schema_version": "1.1", "pipeline_mode": "raw_only"},
                          "attempts": [{"attempt_id": "a01", "recording_path": relative}]})
        replay.write(self.raw / "run_status.json", {"run_slots": slots, "planned_run_count": 39, "raw_data_ready_count": 39})
        self.protocol = self.root / "protocol.json"
        replay.write(self.protocol, {"schema_version": "stereo_calibration_campaign_v1_2", "document_version": "1.2"})
        self.source = self.parent / "replay_input_freeze.json"
        replay.write(self.source, {"purpose": "supplemental_validation_only", "replace_paper_primary_results": False,
                                   "raw_root_from_analysis_root": "../raw", "source_campaign_status_sha256": replay.sha(self.raw / "run_status.json"),
                                   "parent_protocol_sha256": replay.sha(self.protocol), "selected_runs": selected})
        self.inventory = self.root / "attempts.json"
        replay.write(self.inventory, {"attempts": entries})
        self.output = self.root / "new_analysis"

    def admit(self):
        return gate.admit(self.source, replay.sha(self.source), self.inventory, self.protocol, self.output)

    def test_39_slots_admit_to_unchanged_consumer_without_metrics(self):
        before = {str(p): replay.sha(p) for p in self.raw.rglob("*") if p.is_file()}
        self.admit()
        result = replay.read(self.output / "new_detector_campaign_admission.json")
        self.assertEqual((result["selected_count"], result["calibration_runs"], result["validation_runs"]), (39, 31, 8))
        self.assertFalse(result["optimizer_run"])
        self.assertFalse(result["v0_metrics_read"])
        self.assertEqual(len(result["attempts"]), 39)
        self.assertEqual(before, {str(p): replay.sha(p) for p in self.raw.rglob("*") if p.is_file()})
        self.assertEqual(len(list((self.output / "preprocessing/observations").glob("*/*/replay_admission.json"))), 39)

    def test_missing_v0_attempt_rejected_before_output_creation(self):
        value = replay.read(self.inventory)
        value["attempts"] = [e for e in value["attempts"] if e["run_id"] != "G1-V0-R03"]
        self.inventory.unlink(); replay.write(self.inventory, value)
        with self.assertRaisesRegex(ValueError, "39 selected replay"):
            self.admit()
        self.assertFalse(self.output.exists())

    def test_hash_consistent_wrong_optical_center_is_rejected(self):
        inventory = replay.read(self.inventory)
        entry = inventory["attempts"][0]
        execution = self.root / entry["execution"]
        path = execution / "observations/observations_left.jsonl"
        row = json.loads(path.read_text())
        row["bbox_center_uv_px"] = [0., 0.]
        path.write_text(json.dumps(row)+"\n")
        receipt_path = execution / "replay_receipt.json"
        receipt = replay.read(receipt_path)
        receipt["output_sha256"][path.name] = replay.sha(path)
        receipt_path.unlink(); replay.write(receipt_path, receipt)
        entry["receipt_sha256"] = replay.sha(receipt_path)
        self.inventory.unlink(); replay.write(self.inventory, inventory)
        with self.assertRaisesRegex(ValueError, "center/confidence"):
            self.admit()
        self.assertFalse(self.output.exists())

    def test_tampered_producer_output_rejected_before_output_creation(self):
        entry = replay.read(self.inventory)["attempts"][0]
        path = self.root / entry["execution"] / "observations/observations_left.jsonl"
        path.write_text("{}\n")
        with self.assertRaisesRegex(ValueError, "producer output changed"):
            self.admit()
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
