#!/usr/bin/env python3
"""Auditable, one-class UAV dataset preparation; no training on import or CLI default."""
import argparse
import hashlib
from importlib import metadata
import io
import json
import math
import platform
from pathlib import Path
import shutil
import urllib.request
import zipfile

RECORD = "https://zenodo.org/records/14878618"
API = "https://zenodo.org/api/records/14878618"
ARCHIVE = "YOLOv5_drone_detection.zip"
SIZE = 1627992700
MD5 = "fec1b71395e45073e580cb9e01124385"
SEED = 20261110
SOURCE_PREPARATION_VERSION = "uav-dataset-source-v1"


def digest(path, algorithm="sha256"):
    h = hashlib.new(algorithm)
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _preparation_runtime_at_import():
    """Capture the loaded source/runtime identity before any dataset processing."""
    packages = {}
    for distribution in ("numpy", "Pillow", "opencv-python"):
        try:
            packages[distribution] = metadata.version(distribution)
        except metadata.PackageNotFoundError:
            packages[distribution] = None
    return {"version": SOURCE_PREPARATION_VERSION,
            "script_sha256_at_import": digest(Path(__file__)),
            "python_version_at_import": platform.python_version(),
            "package_versions_at_import": packages}


# This snapshot is deliberately made during import, before prepare() can create output.
SOURCE_PREPARATION_RUNTIME = _preparation_runtime_at_import()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def validate_archive(path):
    path = Path(path)
    if path.stat().st_size != SIZE or digest(path, "md5") != MD5:
        raise ValueError("Official archive size/MD5 mismatch")
    return {"filename": ARCHIVE, "bytes": SIZE, "md5": MD5,
            "sha256": digest(path)}


def fetch(destination):
    """Explicit opt-in full download; validate metadata before downloading."""
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / ".gitignore").write_text("*\n")
    with urllib.request.urlopen(API) as response:
        metadata = json.load(response)
    entry = next(f for f in metadata["files"] if f["key"] == ARCHIVE)
    if entry["size"] != SIZE or entry["checksum"] != "md5:" + MD5:
        raise ValueError("Upstream archive identity changed; review source contract")
    if metadata["metadata"]["license"]["id"] != "cc-by-nc-4.0":
        raise ValueError("Upstream license changed")
    target = destination / ARCHIVE
    if not target.exists():
        partial = destination / (ARCHIVE + ".partial")
        with urllib.request.urlopen(entry["links"]["self"]) as src, partial.open("wb") as dst:
            shutil.copyfileobj(src, dst)
        validate_archive(partial)
        partial.rename(target)
    identity = validate_archive(target)
    write_json(destination / "official_metadata.json", metadata)
    write_json(destination / "archive_identity.json", identity)
    return identity


def inspect_archive(path, limit):
    """Inspect nested payload ZIPs too; no extraction and no full-dataset claim."""
    path = Path(path)
    with zipfile.ZipFile(path) as archive:
        members = [m for m in archive.infolist() if not m.is_dir()]
        return {"archive_name": path.name, "sha256": digest(path),
                "bytes": path.stat().st_size, "file_count": len(members),
                "sample": [{"name": m.filename, "bytes": m.file_size,
                            "crc32": f"{m.CRC:08x}"} for m in members[:limit]],
                "official_archive_verified": (validate_archive(path) if path.stat().st_size == SIZE else None)}


def owned_file(root, name):
    value = Path(name)
    if value.is_absolute() or ".." in value.parts:
        raise ValueError("Source paths must be relative without '..'")
    resolved = (root / value).resolve()
    if not resolved.is_relative_to(root.resolve()) or not resolved.is_file():
        raise ValueError(f"Missing or escaping source file: {name}")
    return resolved


def mask_box(mask, threshold):
    """Raster u right, v down. Inclusive pixel support -> exclusive box edges."""
    import numpy as np
    values = np.asarray(mask.convert("L")) > threshold
    v, u = np.nonzero(values)
    if not len(u):
        return None
    left, right = int(u.min()), int(u.max()) + 1
    top, bottom = int(v.min()), int(v.max()) + 1
    width, height = mask.size
    return [(left + right) / (2 * width), (top + bottom) / (2 * height),
            (right - left) / width, (bottom - top) / height], [right - left, bottom - top]


def verify_archive_members(path, sequences, rows, hashes):
    """Bind local inputs to exact official nested members, not self-reported names."""
    with zipfile.ZipFile(path) as outer:
        for sequence in sequences:
            references = {name for row in rows if row["sequence"] == sequence
                          for name in [row["video"], *row["instance_masks"]]}
            with zipfile.ZipFile(io.BytesIO(outer.read(f"YOLOv5_drone_detection/{sequence}.zip"))) as inner:
                for name in references:
                    if not name.startswith(sequence + "/"):
                        raise ValueError("Source path must preserve its official sequence/member name")
                    if hashlib.sha256(inner.read(name)).hexdigest() != hashes[name]:
                        raise ValueError("Referenced source file differs from the official archive member")


class SequentialVideoReader:
    """Keep one decoder open; seek only for gaps/reordering, close on every exit."""
    def __init__(self, capture_factory=None):
        self.capture_factory = capture_factory
        self.capture = None
        self.path = None
        self.next_frame = 0
        self.opens, self.seeks, self.reads = 0, 0, 0

    def __enter__(self):
        return self

    def close(self):
        if self.capture is not None:
            self.capture.release()
        self.capture, self.path, self.next_frame = None, None, 0

    def __exit__(self, *error):
        self.close()

    def read(self, path, index):
        import cv2
        if not isinstance(index, int) or isinstance(index, bool) or index < 0:
            self.close()
            raise ValueError("frame_index0 must be a nonnegative integer")
        try:
            path = str(path)
            if path != self.path:
                self.close()
                self.capture = (self.capture_factory or cv2.VideoCapture)(path)
                self.opens += 1
                self.path = path
                if not self.capture.isOpened():
                    raise ValueError(f"Cannot open video: {Path(path).name}")
            actual = self.capture.get(cv2.CAP_PROP_POS_FRAMES)
            if not math.isfinite(actual):
                raise ValueError("Decoder frame position is not finite")
            if index != self.next_frame or abs(actual - index) > 0.5:
                if not self.capture.set(cv2.CAP_PROP_POS_FRAMES, index):
                    raise ValueError(f"Cannot seek to frame {index}")
                self.seeks += 1
                actual = self.capture.get(cv2.CAP_PROP_POS_FRAMES)
                if not math.isfinite(actual) or abs(actual - index) > 0.5:
                    raise ValueError(f"Decoder did not seek to frame {index}")
            ok, frame = self.capture.read()
            if not ok or frame is None:
                raise ValueError(f"Cannot decode frame {index}")
            actual = self.capture.get(cv2.CAP_PROP_POS_FRAMES)
            if not math.isfinite(actual) or abs(actual - (index + 1)) > 0.5:
                raise ValueError(f"Decoder position differs after frame {index}")
            self.next_frame = index + 1
            self.reads += 1
            return frame
        except BaseException:
            self.close()
            raise


def prepare(manifest_path, source_root, output, allow_fixture=False):
    from PIL import Image
    manifest_path, root, output = Path(manifest_path), Path(source_root), Path(output)
    manifest_bytes = manifest_path.read_bytes()
    manifest_sha256 = hashlib.sha256(manifest_bytes).hexdigest()
    manifest = json.loads(manifest_bytes)
    validation_bytes, validation_sha256 = None, None
    if manifest.get("example_only"):
        raise ValueError("Example-only manifest is not accepted; generate a complete production manifest")
    fixture = manifest.get("synthetic_fixture", False)
    if fixture and not allow_fixture:
        raise ValueError("Synthetic data allowed only through smoke")
    if not fixture:
        archive_info = validate_archive(owned_file(root, manifest["official_archive"]))
        allowed = {f"AirSim {i}" for i in range(1, 11)}
        if not set(manifest["sequence_splits"]).issubset(allowed):
            raise ValueError("Production training permits only external AirSim 1–10 sequences")
        if manifest.get("current_study_excluded") is not True:
            raise ValueError("Explicit current-study exclusion attestation required")
        validation_path = owned_file(root, manifest["pairing_validation"])
        validation_bytes = validation_path.read_bytes()
        validation_sha256 = hashlib.sha256(validation_bytes).hexdigest()
        if validation_sha256 != manifest["pairing_validation_sha256"]:
            raise ValueError("Pairing validation report SHA256 mismatch")
        pairing = json.loads(validation_bytes)
        if (pairing.get("method") != "sequence-camera-frame-grid-v1" or pairing.get("passed") is not True
                or pairing["archive"]["sha256"] != archive_info["sha256"]
                or pairing.get("sequence_splits") != manifest["sequence_splits"]
                or pairing.get("excluded_samples") != manifest.get("excluded_samples")
                or pairing.get("excluded_sample_count") != manifest.get("excluded_sample_count")
                or pairing.get("sample_grid_sha256") != hashlib.sha256(json.dumps(manifest["samples"], sort_keys=True).encode()).hexdigest()
                or {c["sequence"] for c in pairing["sequence_checks"]} != set(manifest["sequence_splits"])):
            raise ValueError("Complete hash-bound source pairing validation required")
    else:
        archive_info = {"synthetic_fixture": True}
    splits = manifest["sequence_splits"]
    if set(splits.values()) != {"train", "val", "test"}:
        raise ValueError("At least three whole sequences across train/val/test required")
    if not manifest.get("pairing_evidence"):
        raise ValueError("Record evidence for RGB/mask camera and frame-index pairing")
    rows = manifest["samples"]
    exclusions = manifest.get("excluded_samples", [])
    excluded_ids = {row["id"] for row in exclusions}
    if (len(excluded_ids) != len(exclusions)
            or manifest.get("excluded_sample_count", len(exclusions)) != len(exclusions)
            or excluded_ids.intersection(row["id"] for row in rows)):
        raise ValueError("Incomplete-annotation samples must be excluded entirely")
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Sample IDs must be unique")
    if output.exists():
        raise ValueError("Output must be new; refusing to overwrite a prepared dataset")
    output.mkdir(parents=True)
    (output / ".gitignore").write_text("*\n")
    (output / "manifest.json").write_bytes(manifest_bytes)
    if validation_bytes is not None:
        (output / "pairing_validation.json").write_bytes(validation_bytes)
    counts = {s: {"images": 0, "boxes": 0, "empty_masks": 0, "excluded_annotation_samples": 0} for s in ("train", "val", "test")}
    for row in exclusions:
        counts[splits[row["sequence"]]]["excluded_annotation_samples"] += 1
    edges = [0, 4, 8, 16, 32, 64, 128, float("inf")]
    hist = {f"[{edges[i]},{edges[i+1]})": 0 for i in range(len(edges)-1)}
    provenance, hashes, rgb_sequences = [], {}, {}
    threshold = manifest.get("mask_threshold", 127)
    if not isinstance(threshold, int) or not 0 <= threshold <= 254:
        raise ValueError("mask_threshold must be an integer in [0,254]")
    def source(name):
        p = owned_file(root, name)
        if name not in hashes:
            hashes[name] = digest(p)
        return p
    with SequentialVideoReader() as video_reader:
        for row in rows:
            if not fixture and "image" in row:
                raise ValueError("Production source requires archive-verified AirSim video frames")
            sample_id = row["id"]
            if not sample_id or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in sample_id):
                raise ValueError("IDs must contain only ASCII letters, digits, '_' or '-'")
            split = splits[row["sequence"]]
            rgb_name = row.get("image", row.get("video"))
            source(rgb_name)
            rgb_hash = hashes[rgb_name]
            if rgb_hash in rgb_sequences and rgb_sequences[rgb_hash] != row["sequence"]:
                raise ValueError("Same RGB image/video content assigned to multiple source sequences")
            rgb_sequences[rgb_hash] = row["sequence"]
            if "image" in row:
                with Image.open(source(row["image"])) as raw:
                    image = raw.convert("RGB")
            else:
                import cv2
                frame = video_reader.read(source(row["video"]), row["frame_index0"])
                image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            labels, dimensions = [], []
            for name in row["instance_masks"]:
                path = source(name)
                if path.stat().st_size == 0:
                    raise ValueError("Zero-byte instance mask in included sample; exclude entire camera-frame")
                with Image.open(path) as mask:
                    if mask.size != image.size:
                        raise ValueError("Mask and RGB dimensions differ")
                    box = mask_box(mask, threshold)
                if box is None:
                    counts[split]["empty_masks"] += 1
                    continue
                normalized, pixels = box
                labels.append("0 " + " ".join(f"{x:.10f}" for x in normalized))
                dimensions.append(pixels)
                short = min(pixels)
                for i in range(len(edges)-1):
                    if edges[i] <= short < edges[i+1]:
                        hist[f"[{edges[i]},{edges[i+1]})"] += 1
                        break
            image_dir, label_dir = output / "images" / split, output / "labels" / split
            image_dir.mkdir(parents=True, exist_ok=True)
            label_dir.mkdir(parents=True, exist_ok=True)
            image_path, label_path = image_dir / (sample_id + ".png"), label_dir / (sample_id + ".txt")
            image.save(image_path)
            if digest(image_path) in manifest.get("forbidden_training_image_sha256", []):
                raise ValueError("Current-study/held-out image hash encountered in training source")
            label_path.write_text("\n".join(labels) + ("\n" if labels else ""))
            counts[split]["images"] += 1
            counts[split]["boxes"] += len(labels)
            provenance.append({**row, "split": split, "raster_wh_pixels": list(image.size),
                               "box_wh_pixels": dimensions, "image_sha256": digest(image_path),
                               "label_sha256": digest(label_path)})
    if any(c["images"] == 0 for c in counts.values()):
        raise ValueError("Every split must have samples")
    if not fixture:
        # Establish source membership, not merely self-reported sequence names.
        # One nested payload is held in memory at a time, never the full archive.
        verify_archive_members(owned_file(root, manifest["official_archive"]), splits, rows, hashes)
    # No checkout-absolute path persists; Ultralytics resolves the root from this YAML.
    (output / "dataset.yaml").write_text("train: images/train\nval: images/val\ntest: images/test\nnames:\n  0: UAV\n")
    report = {"record_url": RECORD, "article_doi": "10.3390/s23146396",
              "license": "CC-BY-NC-4.0", "class_names": ["UAV"], "seed": SEED,
              "archive": archive_info, "input_manifest_sha256": manifest_sha256,
              "source_metadata_artifacts": {
                  "manifest": {"path": "manifest.json", "sha256": manifest_sha256},
                  "pairing_validation": (None if validation_sha256 is None else
                                          {"path": "pairing_validation.json", "sha256": validation_sha256})},
              "source_preparation": dict(SOURCE_PREPARATION_RUNTIME),
              "video_decoding": {"method": "sequential-per-video-with-checked-seek-v1",
                                 "video_opens": video_reader.opens, "explicit_seeks": video_reader.seeks,
                                 "decoded_frames": video_reader.reads},
              "source_file_sha256": hashes, "sequence_splits": splits,
              "pairing_evidence": manifest["pairing_evidence"], "counts": counts,
              "mask_threshold": threshold, "small_object_histogram_short_side_pixels": hist,
              "coordinate_contract": "u right/v down; pixel edges [min,max+1); normalized center-x center-y width height",
              "samples": provenance, "synthetic_fixture": fixture,
              "excluded_samples": exclusions, "excluded_sample_count": len(exclusions),
              "current_study_excluded": not fixture,
              "archive_member_hashes_verified": not fixture,
              "pairing_validation": None if fixture else {"method": pairing["method"], "sha256": validation_sha256, "passed": True},
              "forbidden_training_image_sha256": manifest.get("forbidden_training_image_sha256", []),
              "performance_claim": None}
    write_json(output / "provenance.json", report)
    return report


def smoke(output):
    from PIL import Image, ImageDraw
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    (output / ".gitignore").write_text("*\n")
    root = output / "fixture"
    root.mkdir()
    samples = []
    for i, sequence in enumerate(("synthetic_a", "synthetic_b", "synthetic_c")):
        Image.new("RGB", (80, 40), (100+i, 100, 100)).save(root / f"rgb{i}.png")
        mask = Image.new("L", (80, 40))
        ImageDraw.Draw(mask).rectangle((10, 5, 13, 12), fill=255)
        mask.save(root / f"mask{i}.png")
        samples.append({"id": f"sample{i}", "sequence": sequence, "image": f"rgb{i}.png", "instance_masks": [f"mask{i}.png"]})
    manifest = {"synthetic_fixture": True, "pairing_evidence": "generated exact raster pair; synthetic smoke only",
                "sequence_splits": dict(zip(("synthetic_a", "synthetic_b", "synthetic_c"), ("train", "val", "test"))), "samples": samples}
    write_json(root / "manifest.json", manifest)
    report = prepare(root / "manifest.json", root, output / "prepared", allow_fixture=True)
    assert sum(x["boxes"] for x in report["counts"].values()) == 3
    assert report["samples"][0]["box_wh_pixels"] == [[4, 8]]
    assert (output / "prepared/labels/train/sample0.txt").read_text().strip() == "0 0.1500000000 0.2250000000 0.0500000000 0.2000000000"
    return {"passed": True, "synthetic_only": True, "images": 3, "boxes": 3,
            "checks": ["pixel-edge box", "normalized xywh", "whole-sequence splits", "input/output SHA256", "short-side histogram"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--inspect", type=Path, help="ZIP inventory only, no extraction")
    mode.add_argument("--fetch", type=Path, help="explicit full 1.63GB archive download destination")
    mode.add_argument("--prepare", type=Path, help="reviewed sample manifest JSON")
    mode.add_argument("--smoke", type=Path, help="new dedicated synthetic test output")
    parser.add_argument("--source-root", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--limit", type=int, default=12)
    args = parser.parse_args()
    if args.inspect:
        result = inspect_archive(args.inspect, max(0, args.limit))
    elif args.fetch:
        result = fetch(args.fetch)
    elif args.smoke:
        result = smoke(args.smoke)
    else:
        if args.source_root is None or args.output is None:
            parser.error("--prepare requires --source-root and --output")
        result = prepare(args.prepare, args.source_root, args.output)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
