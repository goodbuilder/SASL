"""Targeted coordinate, provenance and split-contract checks (synthetic only)."""
import json
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from PIL import Image
from source import (SOURCE_PREPARATION_RUNTIME, SOURCE_PREPARATION_VERSION,
                    SequentialVideoReader, digest, mask_box, owned_file, prepare, smoke, verify_archive_members)
from train_future import finish_receipt, gate, sequence_split_digest, validate_review_receipt
from weights import ASSET_ID, URL, verify
from extract_and_manifest import build, extract_payload


class SourceContractTest(unittest.TestCase):
    def test_single_pixel_and_full_raster_edges(self):
        mask = Image.new("L", (10, 20))
        mask.putpixel((9, 19), 255)
        self.assertEqual(mask_box(mask, 127), ([0.95, 0.975, 0.1, 0.05], [1, 1]))
        self.assertEqual(mask_box(Image.new("L", (10, 20), 255), 127),
                         ([0.5, 0.5, 1.0, 1.0], [10, 20]))
        self.assertIsNone(mask_box(Image.new("L", (10, 20)), 127))

    def test_smoke_hashes_histogram_and_no_sequence_leak(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "smoke"
            self.assertTrue(smoke(root)["passed"])
            report = json.loads((root / "prepared/provenance.json").read_text())
            self.assertEqual(len(report["source_file_sha256"]), 6)
            self.assertEqual(report["class_names"], ["UAV"])
            self.assertIn("0: UAV", (root / "prepared/dataset.yaml").read_text())
            self.assertEqual(sum(report["small_object_histogram_short_side_pixels"].values()), 3)
            manifest_path = root / "fixture/manifest.json"
            manifest = json.loads(manifest_path.read_text())
            manifest["samples"][1]["image"] = manifest["samples"][0]["image"]
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "multiple source sequences"):
                prepare(manifest_path, root / "fixture", root / "bad", allow_fixture=True)

    def test_source_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "relative"):
                owned_file(Path(directory), "../outside.png")

    def test_current_study_cannot_impersonate_archive_member(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mini_fixture.zip"
            nested = io.BytesIO()
            name = "AirSim 1/cam1i_s.avi"
            with zipfile.ZipFile(nested, "w") as z:
                z.writestr(name, b"external-public-video")
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("YOLOv5_drone_detection/AirSim 1.zip", nested.getvalue())
            rows = [{"sequence": "AirSim 1", "video": name, "instance_masks": []}]
            verify_archive_members(path, ["AirSim 1"], rows,
                                   {name: hashlib.sha256(b"external-public-video").hexdigest()})
            with self.assertRaisesRegex(ValueError, "differs"):
                verify_archive_members(path, ["AirSim 1"], rows,
                                       {name: hashlib.sha256(b"current-study-video").hexdigest()})

    def test_training_gate_rejects_synthetic_fixture(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "smoke"
            smoke(root)
            with self.assertRaisesRegex(ValueError, "external AirSim-only"):
                gate(root / "prepared/dataset.yaml", "missing.pt", "missing_receipt.json",
                     "missing_review.json", root / "fixture")

    def test_training_gate_requires_review_before_accepting_other_missing_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "smoke"
            smoke(root)
            prepared = root / "prepared"
            provenance_path = prepared / "provenance.json"
            provenance = json.loads(provenance_path.read_text())
            sequence_splits = {"AirSim 1": "train", "AirSim 7": "val", "AirSim 8": "test"}
            for row, sequence in zip(provenance["samples"], sequence_splits):
                row["sequence"] = sequence
            provenance.update({"sequence_splits": sequence_splits,
                               "synthetic_fixture": False,
                               "archive_member_hashes_verified": True,
                               "current_study_excluded": True,
                               "archive": {"filename": "fixture.zip", "bytes": 1, "md5": "fixture", "sha256": "fixture"}})
            source_root = root / "external_source"
            (source_root / "pairing_previews").mkdir(parents=True)
            source_manifest = json.loads((root / "fixture/manifest.json").read_text())
            source_manifest.update({"sequence_splits": sequence_splits,
                                    "pairing_validation": "pairing_validation.json",
                                    "current_study_excluded": True,
                                    "synthetic_fixture": False})
            pairing = {"passed": True, "archive": provenance["archive"],
                       "sequence_splits": sequence_splits,
                       "sequence_checks": [{"sequence": sequence, "camera_frame_counts": {"1": 2, "2": 2}}
                                           for sequence in sequence_splits]}
            pairing_path = source_root / "pairing_validation.json"
            pairing_path.write_text(json.dumps(pairing))
            source_manifest["pairing_validation_sha256"] = digest(pairing_path)
            source_manifest_path = source_root / "manifest.json"
            source_manifest_path.write_text(json.dumps(source_manifest))
            (prepared / "manifest.json").write_bytes(source_manifest_path.read_bytes())
            (prepared / "pairing_validation.json").write_bytes(pairing_path.read_bytes())
            provenance["input_manifest_sha256"] = digest(source_manifest_path)
            provenance["source_metadata_artifacts"] = {
                "manifest": {"path": "manifest.json", "sha256": digest(source_manifest_path)},
                "pairing_validation": {"path": "pairing_validation.json", "sha256": digest(pairing_path)}}
            provenance["source_preparation"] = {
                "version": SOURCE_PREPARATION_VERSION,
                "script_sha256_at_import": "a" * 64,
                "python_version_at_import": "3.10.12",
                "package_versions_at_import": {"numpy": "1.26.4", "Pillow": "11.0.0", "opencv-python": "4.10.0.84"}}
            provenance["pairing_validation"] = {"passed": True, "sha256": digest(pairing_path)}
            for sequence in sequence_splits:
                for camera in (1, 2):
                    (source_root / "pairing_previews" / f"{sequence.replace(' ', '_')}_cam{camera}.jpg").write_bytes(b"sheet")
            provenance_path.write_text(json.dumps(provenance))
            with self.assertRaisesRegex(ValueError, "review receipt is required"):
                gate(prepared / "dataset.yaml", "missing.pt", "missing_receipt.json",
                     root / "missing_review.json", source_root)
            staged_manifest = prepared / "manifest.json"
            original_manifest = staged_manifest.read_bytes()
            staged_manifest.write_bytes(b"changed manifest")
            with self.assertRaisesRegex(ValueError, "Staged manifest differs"):
                gate(prepared / "dataset.yaml", "missing.pt", "missing_receipt.json",
                     root / "missing_review.json", source_root)
            staged_manifest.write_bytes(original_manifest)
            staged_pairing = prepared / "pairing_validation.json"
            original_pairing = staged_pairing.read_bytes()
            staged_pairing.write_bytes(b"changed pairing report")
            with self.assertRaisesRegex(ValueError, "Staged pairing-validation report differs"):
                gate(prepared / "dataset.yaml", "missing.pt", "missing_receipt.json",
                     root / "missing_review.json", source_root)
            staged_pairing.write_bytes(original_pairing)

    def _review_fixture(self, root):
        source_root = root / "source"
        preview_root = source_root / "pairing_previews"
        preview_root.mkdir(parents=True)
        sequence_splits = {"AirSim 1": "train", "AirSim 7": "val", "AirSim 8": "test"}
        archive = {"filename": "fixture.zip", "bytes": 1, "md5": "fixture", "sha256": "fixture"}
        pairing = {"passed": True, "archive": archive, "sequence_splits": sequence_splits,
                   "sequence_checks": [{"sequence": sequence, "camera_frame_counts": {"1": 2, "2": 2}}
                                       for sequence in sequence_splits]}
        pairing_path = source_root / "pairing_validation.json"
        pairing_path.write_text(json.dumps(pairing))
        sheets = []
        for sequence in sequence_splits:
            for camera in (1, 2):
                relative = f"pairing_previews/{sequence.replace(' ', '_')}_cam{camera}.jpg"
                preview = source_root / relative
                preview.write_bytes(f"sheet:{sequence}:{camera}".encode())
                sheets.append({"path": relative, "sha256": hashlib.sha256(preview.read_bytes()).hexdigest()})
        sheets.sort(key=lambda row: row["path"])
        provenance_path = root / "provenance.json"
        provenance = {"sequence_splits": sequence_splits, "archive": archive,
                      "pairing_validation": {"passed": True, "sha256": digest(pairing_path)}}
        provenance_path.write_text(json.dumps(provenance))
        review = {"schema": "uav-prepared-dataset-review-v1", "decision": "accepted",
                  "reviewer": "Test reviewer", "reviewed_at_utc": "2026-11-10T00:00:00Z",
                  "prepared_provenance_sha256": digest(provenance_path),
                  "sequence_split_sha256": sequence_split_digest(sequence_splits),
                  "distribution_review": {"reviewed": True,
                                          "reviewed_splits": ["train", "val", "test"],
                                          "summary": "Reviewed all split counts and object-size bins."},
                  "contact_sheet_semantic_mask_review": {"reviewed": True,
                                                         "summary": "Reviewed each per-camera contact sheet for alignment and polarity.",
                                                         "contact_sheets": sheets},
                  "intended_target_domain_coverage": {"reviewed": True,
                                                       "source_domain": "AirSim simulated UAV sequences",
                                                       "target_domain": "PX4/Gazebo X500",
                                                       "assessment": "Acceptable for a held-out domain transfer experiment.",
                                                       "known_gaps": "AirSim training source does not represent PX4/Gazebo X500 capture conditions.",
                                                       "accepted_for_experiment": True}}
        review_path = root / "prepared_dataset_review.json"
        review_path.write_text(json.dumps(review))
        return review_path, provenance_path, source_root, provenance, review

    def test_prepared_dataset_review_is_bound_to_provenance_split_and_all_contact_sheets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            review_path, provenance_path, source_root, provenance, review = self._review_fixture(root)
            accepted = validate_review_receipt(review_path, provenance_path, source_root, provenance)
            self.assertEqual(accepted["decision"], "accepted")
            self.assertEqual(len(accepted["contact_sheet_semantic_mask_review"]["contact_sheets"]), 6)

            review["prepared_provenance_sha256"] = "0" * 64
            review_path.write_text(json.dumps(review))
            with self.assertRaisesRegex(ValueError, "prepared_provenance_sha256"):
                validate_review_receipt(review_path, provenance_path, source_root, provenance)

            review["prepared_provenance_sha256"] = digest(provenance_path)
            review["sequence_split_sha256"] = "0" * 64
            review_path.write_text(json.dumps(review))
            with self.assertRaisesRegex(ValueError, "sequence_split_sha256"):
                validate_review_receipt(review_path, provenance_path, source_root, provenance)

            review["sequence_split_sha256"] = sequence_split_digest(provenance["sequence_splits"])
            review["contact_sheet_semantic_mask_review"]["contact_sheets"].pop()
            review_path.write_text(json.dumps(review))
            with self.assertRaisesRegex(ValueError, "every current per-camera sheet"):
                validate_review_receipt(review_path, provenance_path, source_root, provenance)

    def test_prepared_dataset_review_requires_all_three_review_decisions(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            review_path, provenance_path, source_root, provenance, review = self._review_fixture(root)
            cases = (
                ("distribution_review", {"reviewed": False}, "distribution review is required"),
                ("contact_sheet_semantic_mask_review", {"reviewed": False}, "Contact-sheet and semantic mask review is required"),
                ("intended_target_domain_coverage", {"reviewed": False}, "Intended target-domain coverage review is required"),
            )
            for field, value, message in cases:
                with self.subTest(field=field):
                    original = review[field]
                    review[field] = value
                    review_path.write_text(json.dumps(review))
                    with self.assertRaisesRegex(ValueError, message):
                        validate_review_receipt(review_path, provenance_path, source_root, provenance)
                    review[field] = original
            review["decision"] = "not_reviewed"
            review_path.write_text(json.dumps(review))
            with self.assertRaisesRegex(ValueError, "decision must be accepted"):
                validate_review_receipt(review_path, provenance_path, source_root, provenance)

    def test_weight_receipt_detects_same_size_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            weight, receipt = root / "synthetic.bin", root / "receipt.json"
            weight.write_bytes(b"test")
            receipt.write_text(json.dumps({"source_url": URL, "asset_id": ASSET_ID,
                                          "bytes": 4, "sha256": hashlib.sha256(b"test").hexdigest()}))
            with patch("weights.SIZE", 4):
                verify(weight, receipt)
                weight.write_bytes(b"fail")
                with self.assertRaisesRegex(ValueError, "mismatch"):
                    verify(weight, receipt)

    def test_complete_miniature_archive_to_prepared_path(self):
        import cv2
        import numpy as np
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "miniature.zip"
            with zipfile.ZipFile(archive, "w") as outer:
                for number in (1, 7, 8):
                    sequence = f"AirSim {number}"
                    payload = io.BytesIO()
                    with zipfile.ZipFile(payload, "w") as inner:
                        for camera in (1, 2):
                            video = root / f"video{number}_{camera}.avi"
                            writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*"MJPG"), 25, (32, 24))
                            self.assertTrue(writer.isOpened())
                            for index in range(4):
                                writer.write(np.full((24, 32, 3), 20*number+camera+index, dtype=np.uint8))
                                mask = Image.new("L", (32, 24))
                                for y in range(5, 9):
                                    for x in range(10, 14):
                                        mask.putpixel((x, y), 255)
                                buffer = io.BytesIO()
                                mask.save(buffer, format="JPEG")
                                inner.writestr(f"{sequence}/mask1/cam{camera}b_s_{index}.jpeg", buffer.getvalue())
                                if not (number == 1 and camera == 2 and index == 2):
                                    inner.writestr(f"{sequence}/mask2/cam{camera}b_s_{index}.jpeg",
                                                  b"" if number == 1 and camera == 1 and index == 1 else buffer.getvalue())
                            writer.release()
                            inner.writestr(f"{sequence}/cam{camera}i_s.avi", video.read_bytes())
                    outer.writestr(f"YOLOv5_drone_detection/{sequence}.zip", payload.getvalue())
            identity = {"sha256": hashlib.sha256(archive.read_bytes()).hexdigest(), "synthetic_test_only": True}
            with patch("extract_and_manifest.validate_archive", return_value=identity), patch("source.validate_archive", return_value=identity):
                summary = build(archive, root / "extracted", ["AirSim 1", "AirSim 7", "AirSim 8"])
                self.assertEqual(summary["samples"], 22)
                source_hashes_before = {p.relative_to(root / "extracted").as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                        for p in (root / "extracted").rglob("*") if p.is_file() and p.suffix in (".avi", ".jpeg")}
                report = prepare(root / "extracted/manifest.json", root / "extracted", root / "prepared")
            self.assertEqual(report["class_names"], ["UAV"])
            self.assertEqual(sum(c["images"] for c in report["counts"].values()), 22)
            self.assertEqual(report["excluded_sample_count"], 2)
            self.assertEqual({e["invalid_annotations"][0]["reason"] for e in report["excluded_samples"]},
                             {"zero_byte_instance_mask", "missing_instance_mask"})
            for sample_id in ("airsim1_cam1_frame000001", "airsim1_cam2_frame000002"):
                self.assertFalse((root / f"prepared/images/train/{sample_id}.png").exists())
                self.assertFalse((root / f"prepared/labels/train/{sample_id}.txt").exists())
            self.assertEqual(report["counts"]["train"]["boxes"], 12)
            self.assertEqual(report["video_decoding"]["video_opens"], 6)
            self.assertEqual(report["video_decoding"]["explicit_seeks"], 2)
            self.assertEqual(report["video_decoding"]["decoded_frames"], 22)
            self.assertEqual((root / "prepared/manifest.json").read_bytes(),
                             (root / "extracted/manifest.json").read_bytes())
            self.assertEqual((root / "prepared/pairing_validation.json").read_bytes(),
                             (root / "extracted/pairing_validation.json").read_bytes())
            self.assertEqual(report["source_metadata_artifacts"]["manifest"]["sha256"],
                             digest(root / "prepared/manifest.json"))
            self.assertEqual(report["source_metadata_artifacts"]["pairing_validation"]["sha256"],
                             digest(root / "prepared/pairing_validation.json"))
            self.assertEqual(report["source_preparation"]["version"], SOURCE_PREPARATION_VERSION)
            self.assertEqual(report["source_preparation"]["script_sha256_at_import"],
                             SOURCE_PREPARATION_RUNTIME["script_sha256_at_import"])
            self.assertEqual(report["source_preparation"]["python_version_at_import"],
                             SOURCE_PREPARATION_RUNTIME["python_version_at_import"])
            self.assertTrue(all(report["source_preparation"]["package_versions_at_import"].values()))
            for name, expected in report["source_file_sha256"].items():
                self.assertEqual(expected, source_hashes_before[name])
                self.assertEqual(expected, hashlib.sha256((root / "extracted" / name).read_bytes()).hexdigest())
            # Independent old-style random-access decoding must produce identical PNG bytes.
            for row in report["samples"]:
                capture = cv2.VideoCapture(str(root / "extracted" / row["video"]))
                capture.set(cv2.CAP_PROP_POS_FRAMES, row["frame_index0"])
                ok, frame = capture.read()
                capture.release()
                self.assertTrue(ok)
                buffer = io.BytesIO()
                Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).save(buffer, format="PNG")
                self.assertEqual(hashlib.sha256(buffer.getvalue()).hexdigest(), row["image_sha256"])
                label = root / "prepared/labels" / row["split"] / (row["id"] + ".txt")
                self.assertEqual(label.read_text(), "0 0.3750000000 0.2916666667 0.1250000000 0.1666666667\n" * 2)
            validation = json.loads((root / "extracted/pairing_validation.json").read_text())
            self.assertTrue(validation["passed"])
            self.assertEqual(len(validation["sequence_checks"][0]["checkpoints"]), 8)

    def test_zero_byte_included_mask_is_rejected_not_negative(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "smoke"
            smoke(root)
            (root / "fixture/mask0.png").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "exclude entire camera-frame"):
                prepare(root / "fixture/manifest.json", root / "fixture", root / "rejected", allow_fixture=True)

    def test_sequential_reader_order_seek_and_release(self):
        created = []
        class Capture:
            def __init__(self, name):
                self.position, self.seeks, self.released = 0, [], False
                created.append(self)
            def isOpened(self):
                return True
            def get(self, prop):
                return self.position
            def set(self, prop, index):
                self.seeks.append(index)
                self.position = index
                return True
            def read(self):
                value = self.position
                self.position += 1
                return True, value
            def release(self):
                self.released = True
        with SequentialVideoReader(Capture) as reader:
            self.assertEqual([reader.read("first.avi", i) for i in (0, 1, 3, 2)], [0, 1, 3, 2])
            self.assertEqual(len(created), 1)
            self.assertEqual(created[0].seeks, [3, 2])
            self.assertEqual(reader.read("second.avi", 0), 0)
            self.assertTrue(created[0].released)
        self.assertTrue(all(c.released for c in created))
        with self.assertRaisesRegex(RuntimeError, "mask conversion"):
            with SequentialVideoReader(Capture) as reader:
                reader.read("third.avi", 0)
                raise RuntimeError("mask conversion failed")
        self.assertTrue(created[-1].released)

    def test_sequential_reader_failed_seek_releases_decoder(self):
        capture = unittest.mock.Mock()
        capture.isOpened.return_value = True
        capture.get.return_value = 0
        capture.set.return_value = False
        with SequentialVideoReader(lambda _: capture) as reader:
            with self.assertRaisesRegex(ValueError, "Cannot seek"):
                reader.read("video.avi", 3)
        capture.release.assert_called_once()

    def test_extraction_rejects_traversal(self):
        payload = io.BytesIO()
        with zipfile.ZipFile(payload, "w") as inner:
            inner.writestr("AirSim 1/../escape.txt", "bad")
        payload.seek(0)
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "Unsafe ZIP"):
                extract_payload(payload, "AirSim 1", Path(directory))

    def test_training_receipt_and_model_identity_bind_software_and_checkpoint_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            record = {"seed": 20261110, "model_family": "YOLOv8n",
                      "initial_weights_receipt": {"source_url": URL, "asset_id": ASSET_ID,
                                                   "sha256": "f" * 64},
                      "initial_weights_receipt_sha256": "e" * 64,
                      "runtime_packages": {"torch": "2.5.1", "torchvision": "0.20.1",
                                           "ultralytics": "8.3.78"}}
            incomplete = finish_receipt(root, record, "completed")
            self.assertEqual(incomplete["status"], "incomplete_outputs")
            self.assertEqual(incomplete["model_identity_manifest_sha256"],
                             digest(root / "model_identity_manifest.json"))
            incomplete_identity = json.loads((root / "model_identity_manifest.json").read_text())
            self.assertIsNone(incomplete_identity["fine_tuned_checkpoints"]["best"])
            (root / "weights").mkdir()
            for relative in ("weights/best.pt", "weights/last.pt", "results.csv"):
                (root / relative).write_bytes(b"synthetic-output")
            receipt = finish_receipt(root, record, "completed")
            self.assertEqual(receipt["status"], "completed")
            self.assertEqual(receipt["output_artifacts"]["weights/best.pt"]["sha256"], hashlib.sha256(b"synthetic-output").hexdigest())
            self.assertEqual(receipt["class_names"], ["UAV"])
            identity_path = root / "model_identity_manifest.json"
            identity = json.loads(identity_path.read_text())
            self.assertEqual(receipt["model_identity_manifest_sha256"], digest(identity_path))
            self.assertEqual(receipt["output_artifacts"]["model_identity_manifest.json"]["sha256"], digest(identity_path))
            self.assertEqual(identity["software_identity"]["model_family"], "YOLOv8n")
            self.assertEqual(identity["software_identity"]["version"], "8.3.78")
            self.assertEqual(identity["software_identity"]["software_source_url"],
                             "https://github.com/ultralytics/ultralytics/blob/v8.3.78/ultralytics/utils/downloads.py")
            software_citation = identity["software_identity"]["official_software_citation"]
            self.assertEqual(software_citation["type"], "software")
            self.assertEqual(software_citation["citation_version"], "8.0.0")
            self.assertEqual(software_citation["source_url"],
                             "https://github.com/ultralytics/ultralytics/blob/v8.3.78/CITATION.cff")
            self.assertIn("v8.3.0", identity["software_identity"]["official_base_weight_asset_url"])
            self.assertEqual(identity["initial_base_weight"]["source_url"], URL)
            self.assertEqual(identity["initial_base_weight"]["receipt_sha256"], "e" * 64)
            self.assertEqual(identity["fine_tuned_checkpoints"]["best"]["sha256"], digest(root / "weights/best.pt"))
            self.assertEqual(identity["fine_tuned_checkpoints"]["last"]["sha256"], digest(root / "weights/last.pt"))
            self.assertEqual(identity["training_framework_runtime"], {"torch": "2.5.1", "torchvision": "0.20.1"})
            self.assertIn("not a scholarly article or model-paper citation", identity["record_scope"])
            self.assertNotIn("doi", software_citation)


if __name__ == "__main__":
    unittest.main()
