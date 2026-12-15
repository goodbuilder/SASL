"""Read-only, portable input index for the feature-free recording experiment.

Native image pixels: top-left origin, u right, v down. Canonical R,T uses
optical RDF: X_right = R @ X_left + T (metres). Recorded public results are
attempt-local baseline-center FRD [Forward, Right, Down], not world NED.
No application settings, protected recordings, or live devices are changed.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import stat
import struct
import uuid
from typing import Any, Iterable, Mapping

INDEX_SCHEMA = "workstation-feature-free-index-v1"
PAIR_SCHEMA = "workstation-feature-free-pair-v1"
PIXEL_CONTRACT = "native pixels: origin top-left; u right, v down"
GEOMETRY_CONTRACT = "optical RDF: X_right=R_right_from_left X_left+T_m; public baseline-center FRD metres"
GEOMETRY_KEYS = (
    "rotation", "translation", "left_camera", "right_camera", "left_uv", "right_uv",
    "forward_m", "right_m", "down_m", "range_m", "left_depth_m", "right_depth_m",
    "ray_gap_m", "ray_angle_deg", "triangulation_reason", "status",
)


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_hash(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def json_lines(path: Path) -> Iterable[tuple[int, dict]]:
    with path.open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except ValueError as exc:
                raise ValueError(f"{path.name}:{number}: invalid JSON") from exc
            if not isinstance(value, dict):
                raise ValueError(f"{path.name}:{number}: expected object")
            yield number, value


def latest_projection(path: Path) -> list[tuple[int, dict]]:
    """Project source-local append/replace IDs, retaining the last exact bytes' row."""
    rows: dict[int, tuple[int, dict]] = {}
    for number, row in json_lines(path):
        index = row.get("_record_index")
        operation = row.get("_record_operation")
        if type(index) is not int or index < 0 or operation not in {"append", "replace"}:
            raise ValueError(f"{path.name}:{number}: unsupported projection identity")
        if operation == "replace" and index not in rows:
            raise ValueError(f"{path.name}:{number}: replacement has no preceding append")
        if operation == "append" and index in rows:
            raise ValueError(f"{path.name}:{number}: duplicate append identity")
        rows[index] = (number, row)
    return [rows[key] for key in sorted(rows)]


def safe_child(root: Path, relative: str) -> Path:
    """Historical absolute paths must never be used to reopen an input."""
    token = PurePosixPath(str(relative))
    if (not relative or token.is_absolute() or PureWindowsPath(str(relative)).is_absolute()
            or ".." in token.parts or "\\" in str(relative) or "://" in str(relative)):
        raise ValueError(f"unsafe relative input path: {relative}")
    path = (root / token).resolve(strict=True)
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"input path escapes selected root: {relative}")
    if not path.is_file():
        raise ValueError(f"input is not a regular file: {relative}")
    return path


def protect_output(output: Path, roots: Iterable[Path]) -> Path:
    destination = output.expanduser().resolve()
    for root in roots:
        source = root.expanduser().resolve()
        if destination.is_relative_to(source) or source.is_relative_to(destination):
            raise ValueError("output must be disjoint from every protected recording tree")
    return destination


def write_json_new(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


def owned_output_path(root: Path, relative: str) -> Path:
    """Reject output child symlinks before any library/append/report mutation."""
    token = PurePosixPath(relative)
    if token.is_absolute() or ".." in token.parts or "\\" in relative:
        raise ValueError("unsafe output artifact path")
    cursor = root.resolve()
    for part in token.parts:
        cursor /= part
        if cursor.is_symlink():
            raise ValueError("mutable output artifacts must not be symlinks")
    return cursor


def owned_open(path: Path, mode: str):
    """Open only our own single-link regular artifacts, without following links."""
    modes = {"a": os.O_WRONLY | os.O_APPEND | os.O_CREAT,
             "x": os.O_WRONLY | os.O_CREAT | os.O_EXCL,
             "xb": os.O_WRONLY | os.O_CREAT | os.O_EXCL,
             "r+b": os.O_RDWR}
    fd = os.open(path, modes[mode] | getattr(os, "O_NOFOLLOW", 0), 0o600)
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        os.close(fd)
        raise ValueError("mutable output must be a single-link regular file")
    return os.fdopen(fd, mode, **({} if "b" in mode else {"encoding": "utf-8"}))


def atomic_json(path: Path, value: Any) -> None:
    path = owned_output_path(path.parent, path.name)
    temporary = path.with_name("." + path.name + "." + uuid.uuid4().hex + ".part")
    try:
        with owned_open(temporary, "x") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        # replace never follows an inserted destination symlink's target.
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as stream:
        header = stream.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or len(header) != 24:
        raise ValueError(f"not a native PNG: {path.name}")
    return struct.unpack(">II", header[16:24])


def journal_outcomes(path: Path) -> dict[tuple[str, str], dict]:
    outcomes = {}
    for number, record in json_lines(path):
        if record.get("kind") != "outcome":
            continue
        value = record.get("payload")
        if not isinstance(value, dict) or not value.get("pair_id") or not value.get("method_id"):
            raise ValueError(f"{path.name}:{number}: outcome identity missing")
        key = (value["pair_id"], value["method_id"])
        if key in outcomes and outcomes[key]["outcome_hash"] != canonical_hash(value):
            raise ValueError(f"{path.name}:{number}: conflicting duplicate outcome")
        geometry = value.get("recorded_geometry")
        outcomes[key] = {
            "journal_line": number,
            "outcome_hash": canonical_hash(value),
            "attempt_sha256": value.get("attempt_sha256"),
            "geometry_sha256": value.get("geometry_sha256"),
            "method_id": value["method_id"],
            "method_instance_id": value.get("method_instance_id"),
            "status": value.get("status"),
            "reasons": value.get("reasons", []),
            "geometry": ({key: geometry.get(key) for key in GEOMETRY_KEYS}
                         if isinstance(geometry, dict) else None),
        }
    return outcomes


def finite_sequence(value: Any, length: int) -> bool:
    return (isinstance(value, (tuple, list)) and len(value) == length
            and all(not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(v)
                    for v in value))


def geometry_ready(geometry: Any) -> bool:
    if not isinstance(geometry, Mapping):
        return False
    if not (finite_sequence(geometry.get("translation"), 3)
            and all(finite_sequence(geometry.get(side + "_uv"), 2) for side in ("left", "right"))):
        return False
    rotation = geometry.get("rotation")
    if not isinstance(rotation, (list, tuple)) or len(rotation) != 3 or not all(finite_sequence(row, 3) for row in rotation):
        return False
    for side in ("left", "right"):
        camera = geometry.get(side + "_camera")
        if not isinstance(camera, Mapping):
            return False
        matrix = camera.get("camera_matrix")
        if not isinstance(matrix, (list, tuple)) or len(matrix) != 3 or not all(finite_sequence(row, 3) for row in matrix):
            return False
        distortion = camera.get("distortion_coefficients")
        if not isinstance(distortion, (list, tuple)) or not finite_sequence(distortion, len(distortion)):
            return False
    return True


def build_index(data_root: Path, output: Path, *, variant_root: Path | None = None) -> dict:
    root = data_root.expanduser().resolve(strict=True)
    variant = variant_root.expanduser().resolve(strict=True) if variant_root else None
    destination = protect_output(output, [root] + ([variant] if variant else []))
    if (destination / "index.json").exists() or (destination / "pairs.jsonl").exists():
        raise FileExistsError("index output already exists; choose a new directory")
    destination.mkdir(parents=True, exist_ok=True)
    sources: dict[tuple[str, str], dict] = {}
    counts = Counter()
    issues = []
    session_summaries = []
    pairs = []

    def source(path: Path, source_root: Path, label: str) -> None:
        path = path.resolve(strict=True)
        if not path.is_relative_to(source_root):
            raise ValueError("source metadata escapes selected recording root")
        relative = path.relative_to(source_root).as_posix()
        sources[(label, relative)] = dict(root=label, path=relative, size_bytes=path.stat().st_size,
                                         sha256=file_hash(path))

    sessions = [p for p in sorted(root.iterdir()) if p.is_dir()
                and re.fullmatch(r"\d{8}_\d{6}_\d+\+\d{4}(?:-\d+)?", p.name)
                and (p / "raw" / f"{p.name}_method_evaluations.jsonl").is_file()]
    if not sessions:
        raise ValueError("no direct canonical measurement directories found")
    for directory in sessions:
        prefix = directory.name
        bundle_path = directory / "raw" / f"{prefix}_method_evaluations.jsonl"
        native_path = directory / "raw" / f"{prefix}_native_frames.jsonl"
        journal_path = directory / "raw" / f"{prefix}_measurement_journal.jsonl"
        for path in (bundle_path, native_path, journal_path):
            source(path, root, "original")
        native = {}
        for _line, event in json_lines(native_path):
            if event.get("event_type") == "native_frame_saved":
                relative = event["relative_path"]
                if relative in native and native[relative] != event:
                    raise ValueError("conflicting native frame descriptors")
                native[relative] = event
        method_sources = [("original", journal_outcomes(journal_path))]
        derivative_path = variant / prefix / "raw" / journal_path.name if variant else None
        if derivative_path and derivative_path.is_file():
            repair_path = derivative_path.parent.parent / "repair_manifest.json"
            if not repair_path.is_file():
                raise ValueError("requested Reverse derivative lacks repair_manifest.json")
            repair = json.loads(repair_path.read_text(encoding="utf-8"))
            relative_source = repair.get("source_relative_to_package")
            if not isinstance(relative_source, str) or (repair_path.parent / relative_source).resolve() != directory.resolve():
                raise ValueError("Reverse derivative source mapping does not match the original session")
            source(repair_path, variant, "reverse_false_repair")
            source(derivative_path, variant, "reverse_false_repair")
            method_sources.append(("reverse_false_repair", journal_outcomes(derivative_path)))
        elif variant:
            issues.append(dict(session=prefix, reason="variant_session_missing"))
            method_sources.append(("reverse_false_repair", {}))
        bundles = latest_projection(bundle_path)
        seen_pairs = set()
        before = counts.copy()
        for bundle_line, bundle in bundles:
            snapshot = bundle.get("snapshot_payload")
            if not isinstance(snapshot, dict):
                raise ValueError("bundle snapshot missing")
            pair_id = bundle["pair_id"]
            if pair_id in seen_pairs or pair_id != snapshot.get("pair_id"):
                raise ValueError("duplicate or inconsistent pair identity")
            seen_pairs.add(pair_id)
            pair = dict(schema=PAIR_SCHEMA, session=prefix, pair_id=pair_id,
                        pair_sequence=bundle["pair_sequence"], snapshot_sha256=bundle.get("snapshot_sha256"),
                        bundle_line=bundle_line, timestamp_basis=snapshot.get("timestamp_basis"),
                        capture_sync=snapshot.get("capture_sync", {}), images={}, methods=[], issues=[],
                        planned_unattempted_methods=sorted(bundle.get("planned_methods", {})))
            nf = snapshot.get("native_frames") or {}
            for side in ("left", "right"):
                det = snapshot.get(side + "_detection") or {}
                meta = dict(det.get("timestamp_metadata_items") or [])
                rel = nf.get(f"native_{side}_png_path")
                descriptor = native.get(rel)
                image = dict(path=None, sha256=None, source_frame_id=meta.get("source_native_frame_id"),
                             width=det.get("width_px"), height=det.get("height_px"),
                             bbox=det.get("bbox_xyxy_px"), center=det.get("center_px"),
                             class_id=det.get("class_id"), class_name=det.get("class_name"),
                             confidence=det.get("confidence"), app_receive_monotonic_s=det.get("app_receive_monotonic_s"),
                             pairing_timestamp_s=det.get("pairing_timestamp_s"),
                             stream_generation=meta.get("stream_generation"),
                             clock_epoch_id=meta.get("clock_epoch_id"),
                             rtcp_frame_ntp_unix_s=meta.get("rtcp_frame_ntp_unix_s"), verified=False)
                try:
                    if not descriptor or not rel:
                        raise ValueError("native descriptor missing")
                    path = safe_child(directory, rel)
                    if not finite_sequence(image["bbox"], 4) or not finite_sequence(image["center"], 2):
                        raise ValueError("invalid frozen detector coordinates")
                    if descriptor.get("source_native_frame_id") != image["source_frame_id"] or nf.get(f"native_{side}_source_frame_id") != image["source_frame_id"]:
                        raise ValueError("native/detection source-frame identity mismatch")
                    if png_size(path) != (image["width"], image["height"]):
                        raise ValueError("native raster size mismatch")
                    if descriptor.get("timestamp_s") != image["app_receive_monotonic_s"]:
                        # Serialization can differ by a few binary ulps, not by frame-scale time.
                        if not math.isclose(descriptor.get("timestamp_s"), image["app_receive_monotonic_s"], abs_tol=1e-9, rel_tol=0):
                            raise ValueError("native/detection receive timestamp mismatch")
                    source(path, root, "original")
                    fingerprint = sources[("original", path.relative_to(root).as_posix())]
                    if fingerprint["sha256"] != descriptor.get("sha256"):
                        raise ValueError("native PNG hash mismatch")
                    image.update(path=path.relative_to(root).as_posix(), sha256=fingerprint["sha256"], verified=True)
                    counts["verified_images"] += 1
                except (OSError, ValueError, TypeError) as exc:
                    pair["issues"].append(dict(side=side, reason=str(exc)))
                    counts["unavailable_images"] += 1
                pair["images"][side] = image
            original_method_ids = [outcome["method_id"] for outcome in bundle.get("outcomes", [])]
            for label, outcomes in method_sources:
                for method_id in original_method_ids:
                    record = outcomes.get((pair_id, method_id))
                    if record is None:
                        pair["methods"].append(dict(variant=label, method_id=method_id, geometry=None,
                                                    replay_ready=False, reason="journal_outcome_missing"))
                    else:
                        if label != "original":
                            original = method_sources[0][1].get((pair_id, method_id), {}).get("geometry")
                            corrected = record.get("geometry")
                            invariant = ("left_uv", "right_uv", "left_camera", "right_camera")
                            if (not original or not corrected or any(original.get(k) != corrected.get(k) for k in invariant)):
                                raise ValueError("Reverse derivative changed frozen detector pixels or camera intrinsics")
                        ready = geometry_ready(record["geometry"])
                        pair["methods"].append(dict(variant=label, **record, replay_ready=ready))
                        counts[f"method_records.{label}"] += 1
                        counts[f"replay_ready.{label}"] += ready
            pair["complete_images"] = all(image["verified"] for image in pair["images"].values())
            counts["pairs"] += 1
            counts["complete_image_pairs"] += pair["complete_images"]
            pairs.append(pair)
        session_summaries.append(dict(session=prefix, pairs=len(bundles),
                                      verified_images=counts["verified_images"] - before["verified_images"]))
        print(f"INDEX {prefix}: {len(bundles)} pairs", flush=True)
    # Re-read metadata and images once after indexing to detect changing source bytes.
    roots = {"original": root, "reverse_false_repair": variant}
    for info in sources.values():
        path = safe_child(roots[info["root"]], info["path"])
        if path.stat().st_size != info["size_bytes"] or file_hash(path) != info["sha256"]:
            raise ValueError("source changed while building index")
    pairs_path = destination / "pairs.jsonl"
    with pairs_path.open("x", encoding="utf-8") as stream:
        for pair in pairs:
            stream.write(json.dumps(pair, ensure_ascii=False, allow_nan=False) + "\n")
    manifest = dict(schema=INDEX_SCHEMA, pixel_contract=PIXEL_CONTRACT, geometry_contract=GEOMETRY_CONTRACT,
                    gt_state="not_connected", accuracy_claim="none; reproducibility and detector diagnostics only",
                    counts=dict(counts), sessions=session_summaries, issues=issues,
                    pairs_file="pairs.jsonl", pairs_sha256=file_hash(pairs_path),
                    source_roots=[label for label, path in roots.items() if path is not None],
                    sources=list(sources.values()),
                    variant_note="Reverse repair is a named derivative of the same observations, not additional samples")
    write_json_new(destination / "index.json", manifest)
    return manifest


def load_index(index_path: Path) -> tuple[dict, list[dict]]:
    manifest = json.loads(index_path.read_text(encoding="utf-8"))
    if manifest.get("schema") != INDEX_SCHEMA:
        raise ValueError("unsupported replay index schema")
    path = safe_child(index_path.parent, manifest["pairs_file"])
    if file_hash(path) != manifest["pairs_sha256"]:
        raise ValueError("pair index hash mismatch")
    pairs = [row for _, row in json_lines(path)]
    if len(pairs) != manifest["counts"]["pairs"] or len({p["pair_id"] for p in pairs}) != len(pairs):
        raise ValueError("pair count/identity mismatch")
    return manifest, pairs


def quantile(values: Iterable[float], fraction: float) -> float | None:
    ordered = sorted(float(v) for v in values if v is not None and math.isfinite(float(v)))
    if not ordered:
        return None
    index = (len(ordered) - 1) * fraction
    lower = int(index)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (index - lower)
