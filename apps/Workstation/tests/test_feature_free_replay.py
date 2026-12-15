"""Analytical geometry and actual file-boundary contracts of the offline tool.

No YOLO/GPU is mocked as evidence of detector performance. These tests cover
independent known 3D points, original-file protection and diagnostic denominators.
"""
from copy import deepcopy
import json
import os
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from Workstation.tools.feature_free_replay_data import (
    atomic_json, build_index, canonical_hash, file_hash, latest_projection, load_index,
    protect_output, safe_child,
)
from Workstation.tools.feature_free_replay_geometry import compare_recorded, replay_index, triangulate
from Workstation.tools.feature_free_replay_benchmark import (
    benchmark, box_iou, compare_predictions, environment_history, read_prediction_cache, select_pairs,
    validate_cache_environment, verify_sources,
)


def geometry():
    camera = dict(camera_matrix=[[1000., 0, 639.5], [0, 1000., 359.5], [0, 0, 1]],
                  distortion_coefficients=[0.] * 5, width_px=1280, height_px=720)
    return dict(rotation=np.eye(3).tolist(), translation=[-20., 0., 0.],
                left_camera=deepcopy(camera), right_camera=deepcopy(camera),
                left_uv=[649.5, 359.5], right_uv=[629.5, 359.5],
                forward_m=1000., right_m=0., down_m=0., range_m=1000.)


def test_known_positive_and_negative_signed_depth():
    g = geometry()
    positive = triangulate(g)
    assert positive["values"] == pytest.approx([1000, 0, 0, 1000], abs=1e-9)
    assert positive["both_forward"]
    negative = triangulate(g, g["right_uv"], g["left_uv"])
    assert negative["values"] == pytest.approx([-1000, 0, 0, 1000], abs=1e-9)
    assert not negative["both_forward"] and negative["left_depth_m"] < 0


def test_parallel_rays_are_explicitly_uncomputed():
    g = geometry()
    result = triangulate(g, g["left_uv"], g["left_uv"])
    assert not result["computed"]
    assert result["values"] is None


def test_nonzero_distortion_and_nontrivial_canonical_transform():
    import cv2
    g = geometry()
    angle = .2
    R = np.array([[np.cos(angle), -np.sin(angle), 0], [np.sin(angle), np.cos(angle), 0], [0, 0, 1.]])
    C = np.array([20., 0, 0])
    T = -R @ C
    X = np.array([10., 5., 1000.])
    K = np.array(g["left_camera"]["camera_matrix"])
    D = np.array([.15, -.02, .001, -.001, .005])
    g.update(rotation=R.tolist(), translation=T.tolist())
    for side, rotation, translation in (("left", np.eye(3), np.zeros(3)), ("right", R, T)):
        uv = cv2.projectPoints(X.reshape(1, 3), cv2.Rodrigues(rotation)[0], translation, K, D)[0].ravel()
        g[side + "_uv"] = uv.tolist()
        g[side + "_camera"]["distortion_coefficients"] = D.tolist()
    # Both optical forward axes remain +Z; midpoint is (10,0,0), independent
    # of roll. Known public point is therefore F/R/D=(1000,0,5) metres.
    result = triangulate(g)
    assert result["values"] == pytest.approx([1000, 0, 5, np.hypot(1000, 5)], abs=1e-7)
    assert result["baseline_m"] == pytest.approx(20)


def dump_lines(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))


def recording(tmp_path, session="20260101_120000_123456789+0900"):
    root = tmp_path / "protected"
    directory = root / session
    raw = directory / "raw"
    native, nf, detections = [], {}, {}
    for side, uv in (("left", [649.5, 359.5]), ("right", [629.5, 359.5])):
        rel = f"frames/method-evaluation/{session}_pair-1-{side}.png"
        image = directory / rel
        image.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (1280, 720), "#465866").save(image)
        source_id = side + ":1:2"
        native.append(dict(event_type="native_frame_saved", relative_path=rel, sha256=file_hash(image),
                           source_native_frame_id=source_id, timestamp_s=1.25, width=1280, height=720))
        nf[f"native_{side}_png_path"] = rel
        nf[f"native_{side}_source_frame_id"] = source_id
        detections[side + "_detection"] = dict(width_px=1280, height_px=720,
            bbox_xyxy_px=[uv[0] - 10, uv[1] - 5, uv[0] + 10, uv[1] + 5], center_px=uv,
            class_id=2, class_name="drone", confidence=.8, app_receive_monotonic_s=1.25,
            pairing_timestamp_s=1.25, timestamp_metadata_items=[["source_native_frame_id", source_id]])
    pair_id = session + ":0001"
    snapshot = dict(pair_id=pair_id, pair_sequence=1, native_frames=nf, **detections)
    bundle = dict(_record_index=0, _record_operation="append", pair_id=pair_id, pair_sequence=1,
                  snapshot_sha256="source-snapshot", snapshot_payload=snapshot,
                  outcomes=[dict(method_id="fixture")], planned_methods={})
    final = deepcopy(bundle)
    final["_record_operation"] = "replace"
    final["snapshot_payload"]["left_detection"]["confidence"] = .9
    outcome = dict(pair_id=pair_id, pair_sequence=1, method_id="fixture", status="ESTIMATED", recorded_geometry=geometry())
    dump_lines(raw / f"{session}_native_frames.jsonl", native)
    dump_lines(raw / f"{session}_method_evaluations.jsonl", [bundle, final])
    dump_lines(raw / f"{session}_measurement_journal.jsonl", [dict(kind="outcome", payload=outcome)])
    return root, directory, outcome


def test_index_binds_exact_frames_projects_replacements_and_preserves_inputs(tmp_path):
    root, directory, _ = recording(tmp_path)
    before = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    out = tmp_path / "results"
    result = build_index(root, out)
    assert result["counts"]["pairs"] == 1 and result["counts"]["verified_images"] == 2
    manifest, pairs = load_index(out / "index.json")
    assert pairs[0]["images"]["left"]["confidence"] == .9
    assert pairs[0]["bundle_line"] == 2
    assert pairs[0]["methods"][0]["replay_ready"]
    assert verify_sources(manifest, {"original": root}) == 5
    after = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert before == after
    summary = replay_index(out / "index.json", tmp_path / "replay")
    assert summary["all_recorded_results_close"]
    assert summary["groups"]["original/fixture"]["outcomes"] == 1


def test_variant_keeps_same_pair_and_never_adds_observations(tmp_path):
    root, directory, outcome = recording(tmp_path)
    variant = tmp_path / "corrected"
    path = variant / directory.name / "raw" / f"{directory.name}_measurement_journal.jsonl"
    dump_lines(path, [dict(kind="outcome", payload=outcome)])
    (path.parent.parent / "repair_manifest.json").write_text(json.dumps({
        "source_relative_to_package": os.path.relpath(directory, path.parent.parent)}))
    out = tmp_path / "output"
    build_index(root, out, variant_root=variant)
    _, pairs = load_index(out / "index.json")
    assert len(pairs) == 1
    assert [m["variant"] for m in pairs[0]["methods"]] == ["original", "reverse_false_repair"]


def test_missing_native_image_remains_in_denominator(tmp_path):
    root, directory, _ = recording(tmp_path)
    next((directory / "frames").rglob("*-right.png")).unlink()
    out = tmp_path / "output"
    summary = build_index(root, out)
    _, pairs = load_index(out / "index.json")
    assert summary["counts"]["pairs"] == 1
    assert summary["counts"]["unavailable_images"] == 1
    assert not pairs[0]["complete_images"]
    assert pairs[0]["issues"]


@pytest.mark.parametrize("relative", ["../escape.png", "/absolute.png", "C:\\old\\image.png"])
def test_unsafe_source_paths_are_not_reopened(tmp_path, relative):
    with pytest.raises(ValueError):
        safe_child(tmp_path, relative)


def test_escaping_symlink_and_output_overlap_are_rejected(tmp_path):
    root = tmp_path / "protected"
    root.mkdir()
    outside = tmp_path / "elsewhere"
    outside.write_text("data")
    (root / "link").symlink_to(outside)
    with pytest.raises(ValueError):
        safe_child(root, "link")
    with pytest.raises(ValueError):
        protect_output(root / "new-results", [root])
    with pytest.raises(ValueError):
        protect_output(tmp_path, [root])


def test_orphan_replacement_and_tampered_pair_index_fail(tmp_path):
    p = tmp_path / "bad.jsonl"
    dump_lines(p, [dict(_record_index=0, _record_operation="replace")])
    with pytest.raises(ValueError, match="no preceding append"):
        latest_projection(p)
    root, _, _ = recording(tmp_path)
    out = tmp_path / "out"
    build_index(root, out)
    with (out / "pairs.jsonl").open("a") as stream:
        stream.write("{}\n")
    with pytest.raises(ValueError, match="hash mismatch"):
        load_index(out / "index.json")


def test_selection_policy_and_missing_detections_are_not_hidden(tmp_path):
    root, _, _ = recording(tmp_path)
    out = tmp_path / "index"
    build_index(root, out)
    _, pairs = load_index(out / "index.json")
    # Fixture PNGs are identical, so assign explicit distinct cache IDs for
    # this pure selection/denominator check; not a claim about inference.
    pairs[0]["images"]["left"]["sha256"] = "left-image"
    pairs[0]["images"]["right"]["sha256"] = "right-image"
    historical = pairs[0]["images"]
    pred = {
        ("left-image", 416): dict(boxes=[dict(bbox=historical["left"]["bbox"], confidence=.7, class_id=2),
                                        dict(bbox=[1, 1, 10, 10], confidence=.99, class_id=99)], predict_wall_ms=1),
        ("right-image", 416): dict(boxes=[dict(bbox=historical["right"]["bbox"], confidence=.8, class_id=2)], predict_wall_ms=2),
    }
    result = compare_predictions(pairs, pred, [416], tmp_path)
    assert result["groups"]["416"]["both_detected_pairs"] == 1
    assert result["groups"]["416"]["same_class_pairs"] == 0
    assert result["groups"]["416"]["both_historical_box_associated_pairs"] == 0
    pred[("right-image", 416)]["boxes"] = []
    result = compare_predictions(pairs, pred, [416], tmp_path)
    assert result["groups"]["416/original/fixture"]["pairs"] == 1
    assert result["groups"]["416/original/fixture"]["computed"] == 0
    assert result["gt_state"] == "not_connected"


def cache_row(sha="a" * 64):
    return dict(schema="workstation-feature-free-prediction-v1", config_sha256="c" * 64,
                environment_sha256="e" * 64, image_sha256=sha, imgsz=416,
                width=1280, height=720, boxes=[], predict_wall_ms=1., read_hash_decode_ms=2., error=None)


def test_torn_cache_tail_is_preserved_but_middle_corruption_is_not_rewritten(tmp_path):
    path = tmp_path / "predictions.jsonl"
    row = cache_row()
    complete = json.dumps(row).encode() + b"\n"
    path.write_bytes(complete + b'{"image_sha')
    assert len(read_prediction_cache(path, config_sha256="c" * 64)) == 1
    assert path.read_bytes() == complete
    assert len(list(tmp_path.glob("*.torn-*"))) == 1
    corrupt = complete + b"bad\n" + complete
    path.write_bytes(corrupt)
    with pytest.raises(ValueError, match="nonterminal"):
        read_prediction_cache(path, config_sha256="c" * 64)
    assert path.read_bytes() == corrupt


def test_complete_cache_row_without_newline_can_resume_append(tmp_path):
    path = tmp_path / "predictions.jsonl"
    path.write_text(json.dumps(cache_row()))
    assert len(read_prediction_cache(path, config_sha256="c" * 64)) == 1
    assert path.read_bytes().endswith(b"\n")
    with path.open("a") as stream:
        stream.write(json.dumps(cache_row("b" * 64)) + "\n")
    assert len(read_prediction_cache(path, config_sha256="c" * 64)) == 2


def test_torn_utf8_cache_tail_is_preserved(tmp_path):
    path = tmp_path / "predictions.jsonl"
    complete = json.dumps(cache_row()).encode() + b"\n"
    tail = b'{"class_name":"' + "드".encode()[:2]
    path.write_bytes(complete + tail)
    assert len(read_prediction_cache(path, config_sha256="c" * 64)) == 1
    assert path.read_bytes() == complete
    assert next(tmp_path.glob("*.torn-*")).read_bytes() == tail


@pytest.mark.parametrize("change", ["missing_boxes", "nan_time", "wrong_config"])
def test_parseable_cache_corruption_is_rejected_without_mutation(tmp_path, change):
    row = cache_row()
    if change == "missing_boxes":
        del row["boxes"]
    elif change == "nan_time":
        row["predict_wall_ms"] = float("nan")
    else:
        row["config_sha256"] = "f" * 64
    path = tmp_path / "predictions.jsonl"
    path.write_text(json.dumps(row) + "\n")
    before = path.read_bytes()
    with pytest.raises(ValueError):
        read_prediction_cache(path, config_sha256="c" * 64)
    assert path.read_bytes() == before


def test_output_symlink_cannot_overwrite_a_protected_source(tmp_path):
    root, directory, _ = recording(tmp_path)
    target = next((directory / "raw").glob("*journal.jsonl"))
    before = target.read_bytes()
    output = tmp_path / "out"
    output.mkdir()
    (output / "pair_comparison.jsonl").symlink_to(target)
    with pytest.raises(ValueError, match="symlinks"):
        compare_predictions([], {}, [416], output)
    assert target.read_bytes() == before
    (output / "predictions.jsonl").symlink_to(target)
    with pytest.raises(ValueError, match="symlinks"):
        read_prediction_cache(output / "predictions.jsonl", config_sha256="c" * 64)
    assert target.read_bytes() == before


def test_output_cache_hardlink_cannot_truncate_a_source(tmp_path):
    target = tmp_path / "source"
    target.write_bytes(b'{"torn')
    linked = tmp_path / "predictions.jsonl"
    os.link(target, linked)
    with pytest.raises(ValueError, match="single-link"):
        read_prediction_cache(linked, config_sha256="c" * 64)
    assert target.read_bytes() == b'{"torn'


def test_missing_variant_session_preserves_variant_denominators(tmp_path):
    root, directory, outcome = recording(tmp_path)
    recording(tmp_path, "20260101_130000_123456789+0900")
    variant = tmp_path / "variant"
    path = variant / directory.name / "raw" / f"{directory.name}_measurement_journal.jsonl"
    dump_lines(path, [dict(kind="outcome", payload=outcome)])
    (path.parent.parent / "repair_manifest.json").write_text(json.dumps({
        "source_relative_to_package": os.path.relpath(directory, path.parent.parent)}))
    index = tmp_path / "index"
    build_index(root, index, variant_root=variant)
    _, pairs = load_index(index / "index.json")
    assert len(pairs) == 2 and all(len(pair["methods"]) == 2 for pair in pairs)
    summary = replay_index(index / "index.json", tmp_path / "replay")
    assert summary["groups"]["reverse_false_repair/fixture"]["outcomes"] == 2
    assert summary["groups"]["reverse_false_repair/fixture"]["computed"] == 1
    assert not summary["all_recorded_results_close"]


def test_orphan_cache_cannot_be_adopted_without_loading_inference(tmp_path):
    root, _, _ = recording(tmp_path)
    index = tmp_path / "index"
    build_index(root, index)
    output = tmp_path / "benchmark"
    output.mkdir()
    raw = output / "predictions.jsonl"
    raw.write_text(json.dumps(cache_row()) + "\n")
    weights = tmp_path / "fixture.pt"
    weights.write_bytes(b"not-a-loadable-model")
    with pytest.raises(ValueError, match="orphan"):
        benchmark(index / "index.json", root, output, weights=weights)
    assert not (output / "benchmark_config.json").exists()


def test_runtime_identity_is_required_and_cannot_change_on_resume():
    predictions = {("a" * 64, 416): cache_row()}
    with pytest.raises(ValueError, match="provenance"):
        validate_cache_environment(predictions, [])
    history = [dict(environment_sha256="e" * 64)]
    validate_cache_environment(predictions, history, "e" * 64)
    with pytest.raises(ValueError, match="runtime/GPU changed"):
        validate_cache_environment(predictions, history, "f" * 64)


def test_atomic_environment_snapshot_resumes_without_line_delimiter(tmp_path):
    path = tmp_path / "execution_environment.json"
    first = dict(environment_sha256="e" * 64, started_utc="first")
    value = dict(schema="workstation-feature-free-environment-v1", config_sha256="c" * 64, executions=[first])
    path.write_text(json.dumps(value))
    history = environment_history(tmp_path, "c" * 64)
    value["executions"] = history + [dict(environment_sha256="e" * 64, started_utc="second")]
    atomic_json(path, value)
    assert len(environment_history(tmp_path, "c" * 64)) == 2


def test_interrupted_atomic_environment_replace_preserves_previous_snapshot(tmp_path, monkeypatch):
    path = tmp_path / "execution_environment.json"
    value = dict(schema="workstation-feature-free-environment-v1", config_sha256="c" * 64, executions=[])
    atomic_json(path, value)
    original = path.read_bytes()
    def interrupt(*args):
        raise OSError("simulated interrupted publication")
    monkeypatch.setattr(os, "replace", interrupt)
    with pytest.raises(OSError):
        atomic_json(path, {**value, "executions": [dict(environment_sha256="e" * 64)]})
    assert path.read_bytes() == original
    assert environment_history(tmp_path, "c" * 64) == []
