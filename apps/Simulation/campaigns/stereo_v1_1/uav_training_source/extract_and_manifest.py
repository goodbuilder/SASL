#!/usr/bin/env python3
"""Deterministic official AirSim archive -> complete checked source manifest."""
import argparse
import collections
import io
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import zipfile

from source import ARCHIVE, digest, mask_box, validate_archive, write_json

METHOD = "sequence-camera-frame-grid-v1"


def safe_member(info, sequence):
    name = info.filename
    path = PurePosixPath(name)
    if (path.is_absolute() or ".." in path.parts or "\\" in name
            or not path.parts or path.parts[0] != sequence
            or stat.S_ISLNK(info.external_attr >> 16)):
        raise ValueError(f"Unsafe ZIP member: {name}")
    return path


def extract_payload(payload, sequence, root, cameras=None):
    """Only allow known video/instance-mask members; reject traversal/symlinks."""
    seen = set()
    with zipfile.ZipFile(payload) as archive:
        for info in archive.infolist():
            path = safe_member(info, sequence)
            if info.is_dir():
                continue
            if info.filename in seen:
                raise ValueError("Duplicate archive member")
            seen.add(info.filename)
            relative = str(path)
            prefix = re.escape(sequence)
            if not re.fullmatch(prefix + r"/(cam\d+i_s\.avi|mask\d+/cam\d+b_s_\d+\.jpeg)", relative):
                raise ValueError(f"Unexpected source filename; inspect naming before adapting: {relative}")
            camera = int(re.search(r"cam(\d+)[ib]_s", relative)[1])
            if cameras is not None and camera not in cameras:
                continue
            target = root.joinpath(*path.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(info) as src, target.open("xb") as dst:
                shutil.copyfileobj(src, dst)


def sequence_manifest(root, sequence, preview_root):
    """Decode all frames, check all instance masks, and checkpoint every camera."""
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw
    directory = root / sequence
    videos, masks = {}, collections.defaultdict(dict)
    for path in directory.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(directory).as_posix()
        video = re.fullmatch(r"cam(\d+)i_s\.avi", relative)
        mask = re.fullmatch(r"(mask\d+)/cam(\d+)b_s_(\d+)\.jpeg", relative)
        if video:
            camera = int(video[1])
            if camera in videos:
                raise ValueError("Duplicate camera")
            videos[camera] = path
        elif mask:
            instance, camera, index = mask[1], int(mask[2]), int(mask[3])
            if index in masks[(camera, instance)]:
                raise ValueError("Duplicate camera/instance/frame mask")
            masks[(camera, instance)][index] = path
    if len(videos) < 2:
        raise ValueError("At least two cameras required for source pairing validation")
    if {camera for camera, _ in masks} != set(videos):
        raise ValueError("Video/mask camera sets differ")
    instance_sets = [{instance for camera, instance in masks if camera == c} for c in sorted(videos)]
    if not instance_sets[0] or any(s != instance_sets[0] for s in instance_sets):
        raise ValueError("Every camera must contain the same instance-mask streams")
    rows, checkpoints, camera_counts, excluded_samples = [], [], {}, []
    short_sizes = collections.Counter()
    for camera, video in sorted(videos.items()):
        instances = sorted(instance_sets[0], key=lambda x: int(x[4:]))
        capture = cv2.VideoCapture(str(video))
        if not capture.isOpened():
            raise ValueError("Video cannot be opened")
        count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if count < 2:
            capture.release()
            raise ValueError("Need valid video frame count including frame0 and frame1")
        if any(index >= count for instance in instances for index in masks[(camera, instance)]):
            capture.release()
            raise ValueError("Mask frame index exceeds video frame count")
        targets = {0, 1, count // 2, count - 1}
        tiles = []
        try:
            for index in range(count):
                ok, frame = capture.read()
                if not ok:
                    raise ValueError("Video ends before final mask frame")
                height, width = frame.shape[:2]
                paths, boxes, foreground_pixels = [], [], []
                sample_id = f"airsim{sequence.split()[-1]}_cam{camera}_frame{index:06d}"
                expected = [directory / instance / f"cam{camera}b_s_{index}.jpeg" for instance in instances]
                invalid = [{"path": path.relative_to(root).as_posix(),
                            "reason": "missing_instance_mask" if not path.is_file() else "zero_byte_instance_mask"}
                           for path in expected if not path.is_file() or path.stat().st_size == 0]
                if invalid:
                    excluded_samples.append({"id": sample_id, "sequence": sequence, "camera": camera,
                                             "frame_index0": index, "reason": "incomplete_instance_annotations",
                                             "invalid_annotations": invalid})
                # Never use remaining instance masks from an incompletely annotated frame.
                for path in ([] if invalid else expected):
                    paths.append(path.relative_to(root).as_posix())
                    with Image.open(path) as mask:
                        if mask.size != (width, height):
                            raise ValueError("RGB/mask dimensions differ")
                        support = int((np.asarray(mask.convert("L")) > 127).sum())
                        if support > width * height / 2:
                            raise ValueError("Mask foreground exceeds 50%; verify polarity/threshold")
                        foreground_pixels.append(support)
                        box = mask_box(mask, 127)
                    if box is not None:
                        boxes.append(box)
                        short_sizes[min(box[1])] += 1
                if not invalid:
                    rows.append({"id": sample_id, "sequence": sequence,
                                 "video": video.relative_to(root).as_posix(),
                                 "frame_index0": index, "instance_masks": paths})
                if index in targets:
                    rgb = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                    draw = ImageDraw.Draw(rgb)
                    for xywh, _ in boxes:
                        x, y, w, h = xywh
                        draw.rectangle(((x-w/2)*width, (y-h/2)*height,
                                        (x+w/2)*width, (y+h/2)*height), outline="red", width=3)
                    rgb.thumbnail((640, 360))
                    tile = Image.new("RGB", (640, 390), "black")
                    tile.paste(rgb, (0, 30))
                    ImageDraw.Draw(tile).text((5, 5), f"{sequence} camera {camera} frame {index}" + (" EXCLUDED: incomplete annotations" if invalid else ""), fill="white")
                    tiles.append(tile)
                    checkpoints.append({"camera": camera, "frame_index0": index,
                                        "raster_wh": [width, height], "boxes": len(boxes),
                                        "excluded": bool(invalid), "invalid_annotations": invalid,
                                        "box_wh_pixels": [b[1] for b in boxes],
                                        "foreground_pixels_per_instance": foreground_pixels,
                                        "decoded_rgb_sha256": hashlib.sha256(frame.tobytes()).hexdigest()})
            if capture.read()[0]:
                raise ValueError("Video has frames beyond final mask")
        finally:
            capture.release()
        sheet = Image.new("RGB", (1280, 780), "black")
        for i, tile in enumerate(tiles):
            sheet.paste(tile, ((i % 2) * 640, (i // 2) * 390))
        preview_root.mkdir(parents=True, exist_ok=True)
        sheet.save(preview_root / f"{sequence.replace(' ', '_')}_cam{camera}.jpg")
        camera_counts[str(camera)] = count
    if len(set(camera_counts.values())) != 1:
        raise ValueError("Camera frame counts differ within the same source sequence")
    if not short_sizes:
        raise ValueError("All instance masks are empty; verify source mask polarity/content")
    return rows, {"sequence": sequence, "camera_frame_counts": camera_counts,
                  "accepted_samples": len(rows), "excluded_samples": excluded_samples,
                  "excluded_sample_count": len(excluded_samples),
                  "checkpoints": checkpoints, "box_short_side_pixel_counts": dict(sorted(short_sizes.items())),
                  "passed": True}


def build(archive_path, output, sequences):
    identity = validate_archive(archive_path)
    allowed = {f"AirSim {i}" for i in range(1, 11)}
    if not sequences or not set(sequences).issubset(allowed) or len(set(sequences)) != len(sequences):
        raise ValueError("Use unique AirSim1–10 sequence IDs only")
    splits = {s: ("train" if int(s.split()[-1]) <= 6 else "val" if s == "AirSim 7" else "test") for s in sequences}
    if set(splits.values()) != {"train", "val", "test"}:
        raise ValueError("Selected sequence set must cover train1–6, val7 and test8–10")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    (output / ".gitignore").write_text("*\n")
    # Link when possible; copied bytes otherwise. Required artifact lives in owned root.
    target = output / ARCHIVE
    try:
        target.hardlink_to(Path(archive_path).resolve())
    except OSError:
        shutil.copyfile(archive_path, target)
    rows, checks = [], []
    with zipfile.ZipFile(archive_path) as outer:
        for sequence in sorted(sequences, key=lambda s: int(s.split()[-1])):
            payload = io.BytesIO(outer.read(f"YOLOv5_drone_detection/{sequence}.zip"))
            extract_payload(payload, sequence, output)
            entries, report = sequence_manifest(output, sequence, output / "pairing_previews")
            rows.extend(entries)
            checks.append(report)
    report = {"method": METHOD, "archive": identity, "passed": True,
              "incomplete_annotation_policy": "exclude_entire_camera_frame",
              "sequence_splits": splits,
              "sample_grid_sha256": hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest(),
              "excluded_samples": [row for check in checks for row in check["excluded_samples"]],
              "excluded_sample_count": sum(check["excluded_sample_count"] for check in checks),
              "criteria": ["complete zero-based camera/instance grid or explicitly excluded incomplete camera-frame", "same mask instances on every camera",
                           "all RGB frames decoded; exact frame-count match", "all RGB/mask raster dimensions equal",
                           "mask support <=50% of raster", "0/1/midpoint/last checkpoints on every camera"],
              "split_status": "provisional scientific split; numeric frame and object-size checks passed; review held-out coverage before tuning",
              "sequence_checks": checks,
              "limitation": "Numeric checks establish file/index/dimension integrity; preview review is still needed to assess semantic mask alignment."}
    write_json(output / "pairing_validation.json", report)
    manifest = {"official_archive": ARCHIVE, "mask_threshold": 127, "current_study_excluded": True,
                "excluded_samples": report["excluded_samples"], "excluded_sample_count": report["excluded_sample_count"],
                "forbidden_training_image_sha256": [], "sequence_splits": splits,
                "pairing_evidence": "Complete deterministic camera/frame grid; see hash-bound pairing_validation.json and pairing_previews/",
                "pairing_validation": "pairing_validation.json",
                "pairing_validation_sha256": digest(output / "pairing_validation.json"), "samples": rows}
    write_json(output / "manifest.json", manifest)
    return {"samples": len(rows), "excluded_annotation_samples": report["excluded_sample_count"],
            "sequences": splits, "manifest": "manifest.json", "pairing_checks_passed": True}


def inspect_payload(payload, output, sequence, cameras):
    """Bounded nested-payload check; never produces a production manifest."""
    if sequence not in {f"AirSim {i}" for i in range(1, 11)} or len(set(cameras)) < 2:
        raise ValueError("Choose an AirSim sequence and at least two cameras")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    (output / ".gitignore").write_text("*\n")
    extract_payload(payload, sequence, output, set(cameras))
    rows, checks = sequence_manifest(output, sequence, output / "pairing_previews")
    report = {"method": METHOD, "partial_inspection_only": True, "official_archive_verified": False,
              "payload_sha256": digest(payload), "samples_checked": len(rows), "sequence_check": checks}
    write_json(output / "partial_pairing_validation.json", report)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--archive", type=Path)
    mode.add_argument("--inspect-payload", type=Path)
    p.add_argument("--output", required=True, type=Path, help="new owned source root")
    p.add_argument("--sequences", type=int, nargs="+", default=list(range(1, 11)))
    p.add_argument("--sequence-id", type=int, default=1, help="partial nested-payload inspection only")
    p.add_argument("--cameras", type=int, nargs="+", default=[1, 2], help="partial inspection cameras")
    a = p.parse_args()
    result = (build(a.archive, a.output, [f"AirSim {i}" for i in a.sequences]) if a.archive else
              inspect_payload(a.inspect_payload, a.output, f"AirSim {a.sequence_id}", a.cameras))
    print(json.dumps(result, indent=2))
