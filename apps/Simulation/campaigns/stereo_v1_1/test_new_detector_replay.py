"""Contract checks only: tiny synthetic bag files; never real model inference."""
import importlib.util
import json
import tempfile
import unittest
import sys
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("new_detector_replay", Path(__file__).with_name("new_detector_replay.py"))
replay = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(replay)


class ReplayContract(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.attempt = self.root / "raw" / "run" / "attempt"
        self.attempt.mkdir(parents=True)
        for name in ("image_index.jsonl", "pair_index.jsonl"):
            (self.attempt / name).write_text("{}\n")
        for side in ("left", "right"):
            bag = self.attempt / "raw_images_or_lossless_bag" / side
            bag.mkdir(parents=True)
            (bag / "metadata.yaml").write_text("synthetic: contract-test-only\n")
            (bag / f"{side}_0.db3").write_bytes(b"synthetic-not-a-real-bag")
        self.weights = self.root / "assets" / "weights.pt"
        self.weights.parent.mkdir()
        self.weights.write_bytes(b"synthetic-not-a-real-model")
        self.lock = {"python": "3.10.12", "packages": {name: "1.2.3" for name in replay.RUNTIME_PACKAGES}}
        self.lock_path = self.root / "runtime.json"
        replay.write(self.lock_path, self.lock)
        self.provenance = self.root / "training.json"
        replay.write(self.provenance, {"status": "SYNTHETIC_TEST_ONLY"})
        self.manifest = self.root / "derived" / "manifest.json"

    def freeze(self, **changes):
        kwargs = dict(confidence=0.1, nms_iou=0.7, imgsz=736, target_hz=20.0, device="cpu")
        kwargs.update(changes)
        return replay.freeze(self.attempt, self.weights, replay.sha(self.weights), self.lock_path,
                             self.provenance, self.manifest, **kwargs)

    def test_deterministic_manifest_relative_paths_and_no_gt_dependency(self):
        (self.attempt / "ground_truth.jsonl").write_text("DO NOT READ")
        first = self.freeze()
        expected = self.manifest.read_bytes()
        self.manifest.unlink()
        second = self.freeze()
        self.assertEqual(first, second)
        self.assertEqual(expected, self.manifest.read_bytes())
        self.assertFalse(Path(first["weights_from_manifest"]).is_absolute())
        self.assertFalse(Path(first["attempt_from_manifest"]).is_absolute())
        self.assertEqual(len(first["source_sha256"]), 6)
        self.assertNotIn("ground_truth.jsonl", first["source_sha256"])
        (self.attempt / "ground_truth.jsonl").write_text("CHANGED GT MUST NOT CHANGE INFERENCE FREEZE")
        replay.verify(self.manifest)

    def test_changed_raw_bag_is_rejected(self):
        self.freeze()
        bag = self.attempt / "raw_images_or_lossless_bag/left/left_0.db3"
        bag.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "frozen source"):
            replay.verify(self.manifest)

    def test_changed_weights_are_rejected(self):
        self.freeze()
        self.weights.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "weights changed"):
            replay.verify(self.manifest)

    def test_added_bag_segment_is_rejected(self):
        self.freeze()
        (self.attempt / "raw_images_or_lossless_bag/right/right_1.db3").write_bytes(b"new")
        with self.assertRaisesRegex(ValueError, "frozen source"):
            replay.verify(self.manifest)

    def test_invalid_threshold_is_rejected_before_manifest_write(self):
        for threshold in (float("nan"), -1, 1.01):
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                self.freeze(confidence=threshold)
        self.assertFalse(self.manifest.exists())

    def test_runtime_ranges_or_missing_dependency_are_rejected(self):
        for bad_version in ("*", ">=1.0", "1.*", ""):
            self.lock["packages"]["torch"] = bad_version
            with self.subTest(version=bad_version), self.assertRaises(ValueError):
                replay.validate_lock(self.lock)
        self.lock["packages"].pop("torch")
        with self.assertRaises(ValueError):
            replay.validate_lock(self.lock)

    def test_source_output_overlap_is_rejected(self):
        self.manifest = self.attempt / "derived/manifest.json"
        with self.assertRaisesRegex(ValueError, "must not overlap"):
            self.freeze()

    def test_manifest_is_write_once(self):
        self.freeze()
        with self.assertRaises(FileExistsError):
            self.freeze()

    def test_absolute_saved_dependency_is_rejected(self):
        value = self.freeze()
        self.manifest.unlink()
        value["weights_from_manifest"] = str(self.weights)
        replay.write(self.manifest, value)
        with self.assertRaisesRegex(ValueError, "absolute dependency"):
            replay.verify(self.manifest)

    def test_replay_bridge_uses_new_asset_and_restores_producer_manifest(self):
        self.freeze()
        post = SimpleNamespace(MODEL_MANIFEST="historical-manifest")
        calls = []

        def process(attempt, output, weights, device, **kwargs):
            self.assertEqual(replay.read(post.MODEL_MANIFEST)["sha256"], replay.sha(self.weights))
            self.assertEqual((attempt, weights, device), (self.attempt, self.weights, "cpu"))
            calls.append(kwargs)
            output.mkdir()
            for name in replay.OUTPUTS:
                (output / name).write_text("synthetic producer output\n")
            return {"counts": {"left": {"inference_error": 0}, "right": {"inference_error": 0}}}

        post.process = process
        torch = SimpleNamespace(manual_seed=lambda seed: None,
                                use_deterministic_algorithms=lambda flag: None,
                                backends=SimpleNamespace(cudnn=SimpleNamespace(benchmark=True, deterministic=False)),
                                version=SimpleNamespace(cuda=None))
        ultralytics = SimpleNamespace(YOLO=lambda weights: SimpleNamespace(names={0: "UAV"}))
        output = self.root / "execution"
        with patch.dict(sys.modules, {"torch": torch, "ultralytics": ultralytics}), \
             patch.object(replay, "runtime_lock", return_value=self.lock), \
             patch.object(replay.importlib, "import_module", return_value=post):
            receipt = replay.replay(self.manifest, output)
        self.assertEqual(post.MODEL_MANIFEST, "historical-manifest")
        self.assertEqual(calls, [{"target_hz": 20., "parameter_source": replay.SCHEMA}])
        self.assertEqual(receipt["status"], "REPLAY_COMPLETE_NO_INFERENCE_ERRORS")
        self.assertEqual(set(receipt["output_sha256"]), set(replay.OUTPUTS))
        self.assertTrue((output / "replay_receipt.json").is_file())

    def test_training_source_emits_compatible_class_contract(self):
        source_path = Path(__file__).with_name("uav_training_source") / "source.py"
        spec = importlib.util.spec_from_file_location("new_detector_training_source", source_path)
        source = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(source)
        fixture = self.root / "training_source_smoke"
        self.assertTrue(source.smoke(fixture)["passed"])
        provenance = replay.read(fixture / "prepared/provenance.json")
        self.assertEqual(provenance["class_names"], ["UAV"])
        self.assertIn("\n  0: UAV\n", (fixture / "prepared/dataset.yaml").read_text())
        config = self.freeze()["detector"]
        self.assertEqual({0: provenance["class_names"][0]}, {0: config["class_name"]})

    def test_model_hash_must_be_explicit(self):
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            replay.freeze(self.attempt, self.weights, "0" * 64, self.lock_path, self.provenance,
                          self.manifest, confidence=.1, nms_iou=.7, imgsz=736, target_hz=20., device="cpu")


if __name__ == "__main__":
    unittest.main()
