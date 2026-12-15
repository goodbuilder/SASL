"""Lossless derived solver-run table and its canonical JSONL provenance."""
from __future__ import annotations

import json

import pyarrow.parquet as pq
import pytest

from Workstation.workstation_core.recording_reader import read_measurement_stream
from Workstation.workstation_core.session_parquet import (
    SOLVER_RESULTS_FILENAME, finalize_solver_results, read_lossless_rows, verify_parquet_artifact,
)
from Workstation.workstation_core.session_storage.finalize import save_session_files
from Workstation.workstation_core.session_storage.review import _measurement_review_mapping


def _runs():
    return [
        {"solver_run_id": "run-1", "batch_id": "batch-1", "method_id": "terrain_pnp",
         "solver_id": "SQPNP", "solver_config_id": "config-1", "observation_set_id": "obs-1",
         "pose_solution_id": "pose-1", "status": "SUCCEEDED", "reason": "", "execution_ms": 2.5,
         "started_monotonic_ns": 1230000000, "completed_monotonic_ns": 1232500000,
         "quality": {"nested": [True, None, 9007199254740993]},
         "center_ned_m": [41., -13., 23.], "ray_camera_rdf": [2., 7., 19.]},
        {"solver_run_id": "run-2", "method_id": "terrain_pnp", "solver_id": "IPPE",
         "status": "INPUT_MISSING", "reason": "nonplanar", "execution_ms": 0.1},
    ]


def _save(root, **kwargs):
    return save_session_files(root, metadata={"session_id": root.parent.parent.name, "measurement_id": "m000001"},
                              pair_rows=[{"pair_id": "pair-1"}], **kwargs)


def test_solver_parquet_typed_fields_and_full_json_preserve_independent_source(tmp_path):
    path = tmp_path / SOLVER_RESULTS_FILENAME
    source = _runs()
    receipt = finalize_solver_results(path, iter(source))
    assert receipt.row_count == 2
    assert receipt.authoritative is False
    columns = pq.read_table(path).to_pylist()
    first = columns[0]
    assert (first["record_kind"], first["solver_run_id"], first["method_id"], first["solver_id"],
            first["execution_ms"], first["status"]) == ("pose_solver_run", "run-1", "terrain_pnp", "SQPNP", 2.5, "SUCCEEDED")
    assert json.loads(first["row_json"])["center_ned_m"] == [41., -13., 23.]
    assert json.loads(first["row_json"])["ray_camera_rdf"] == [2., 7., 19.]
    expected = [{**row, "record_kind": "pose_solver_run"} for row in source]
    assert read_lossless_rows(path, "solver_results") == expected
    assert all("record_kind" not in row for row in source)
    assert verify_parquet_artifact(path, "solver_results").schema_sha256 == receipt.schema_sha256


def test_finalized_solver_table_derives_from_verified_raw_runs_and_reopens(tmp_path):
    root = tmp_path / "s" / "measurements" / "m000001"
    saved = _save(root, solver_evidence={"solver_runs": _runs()})
    assert saved.solver_results_parquet == root / "data" / SOLVER_RESULTS_FILENAME
    assert saved.solver_results_parquet in saved.outputs
    manifest = json.loads(saved.manifest.read_text())
    raw = list(read_measurement_stream(root, "raw/solver_runs").rows)
    derived = read_lossless_rows(saved.solver_results_parquet, "solver_results")
    assert derived == [{**row, "record_kind": "pose_solver_run"} for row in raw]
    descriptor = manifest["artifact_details"]["solver_results"]
    assert descriptor["derived_from"] == [manifest["artifact_details"]["solver_runs"]]
    assert descriptor["row_count"] == 2
    assert descriptor["relative_path"] == "data/solver_results.parquet"
    assert manifest["resource_files"]["solver_results_parquet"] == descriptor["relative_path"]
    review = _measurement_review_mapping(root, session_root=root.parent.parent)
    assert any(row["role"] == "solver_results" and row["status"] == "VERIFIED" for row in review["artifacts"])


@pytest.mark.parametrize("field, replacement", [("sha256", "0" * 64), ("row_count", 99),
                                                 ("schema_sha256", "0" * 64), ("derived_from", [])])
def test_corrupt_solver_manifest_is_rejected(tmp_path, field, replacement):
    root = tmp_path / "s" / "measurements" / "m000001"
    saved = _save(root, solver_evidence={"solver_runs": _runs()})
    manifest = json.loads(saved.manifest.read_text())
    manifest["artifact_details"]["solver_results"][field] = replacement
    saved.manifest.write_text(json.dumps(manifest))
    with pytest.raises(OSError, match="solver_results"):
        _measurement_review_mapping(root, session_root=root.parent.parent)


def test_legacy_save_has_no_solver_parquet_and_opt_in_empty_has_empty_table(tmp_path):
    legacy = _save(tmp_path / "s" / "measurements" / "m000001")
    assert legacy.solver_results_parquet is None
    assert not (legacy.context_json.parent / SOLVER_RESULTS_FILENAME).exists()
    modern = _save(tmp_path / "s2" / "measurements" / "m000001", solver_evidence={})
    assert read_lossless_rows(modern.solver_results_parquet, "solver_results") == []


def test_wrong_record_kind_is_not_silently_relabelled(tmp_path):
    with pytest.raises(ValueError, match="record_kind"):
        finalize_solver_results(tmp_path / SOLVER_RESULTS_FILENAME,
                                [{"solver_run_id": "run-1", "record_kind": "target_measurement", "status": "VALID"}])


def test_post_publication_solver_corruption_rolls_back_whole_generation(tmp_path, monkeypatch):
    from Workstation.workstation_core.session_storage import generation
    root = tmp_path / "s" / "measurements" / "m000001"
    previous = _save(root)
    previous_manifest = previous.manifest.read_bytes()
    publish = generation._publish_v2_generation

    def corrupt_after_publish(output_dir, generation_dir):
        publish(output_dir, generation_dir)
        (generation_dir / "data" / SOLVER_RESULTS_FILENAME).write_bytes(b"not parquet")

    monkeypatch.setattr(generation, "_publish_v2_generation", corrupt_after_publish)
    with pytest.raises(OSError, match="Parquet"):
        _save(root, solver_evidence={"solver_runs": _runs()})
    assert previous.manifest.read_bytes() == previous_manifest
    assert not (root / "data" / SOLVER_RESULTS_FILENAME).exists()


def test_opt_in_long_table_retains_pose_runs_and_two_solver_measurements(tmp_path):
    from Workstation.workstation_core.method_evaluation import (
        METHOD_EVALUATION_SCHEMA_V2, METHOD_EVALUATION_BUNDLE_SCHEMA_V2,
        MethodEvaluationOutcome, MethodEvaluationBundle,
    )
    root = tmp_path / "s" / "measurements" / "m000001"
    shared = dict(measurement_id="m000001", pair_id="pair-1", pair_sequence=1,
                  snapshot_sha256="a" * 64, request_generation=1)
    identity = dict(method_id="terrain_pnp", method_instance_id="profile",
                    observation_set_id="obs-1", batch_id="batch-1", schema=METHOD_EVALUATION_SCHEMA_V2)
    valid = MethodEvaluationOutcome(**shared, **identity, solver_id="SQPNP", solver_config_id="config-1",
                                    solver_run_id="measurement-sqp", pose_solution_id="pose-1", status="VALID",
                                    attempt_sha256="b" * 64, attempt_payload={"fixture": "independent"},
                                    geometry_sha256="c" * 64,
                                    result={"triangulated": {"range_m": 17.25,
                                            "point_m": [16., -3., 5.], "output_frame": "baseline_center_frd"}})
    blocked = MethodEvaluationOutcome(**shared, **identity, solver_id="IPPE", solver_config_id="config-2",
                                      solver_run_id="measurement-ippe", status="BLOCKED", reasons=("nonplanar",))
    bundle = MethodEvaluationBundle(**shared, schema=METHOD_EVALUATION_BUNDLE_SCHEMA_V2,
                                    outcomes=(valid, blocked))
    saved = _save(root, solver_evidence={"solver_runs": _runs()},
                  method_evaluation_bundle_rows=[bundle.to_record()])
    raw_pose = list(read_measurement_stream(root, "raw/solver_runs").rows)
    raw_measurement = list(read_measurement_stream(root, "raw/method_results/terrain_pnp").rows)
    result = read_lossless_rows(saved.solver_results_parquet, "solver_results")
    assert result == [*({**row, "record_kind": "pose_solver_run"} for row in raw_pose),
                      *({**row, "record_kind": "target_measurement"} for row in raw_measurement)]
    typed = pq.read_table(saved.solver_results_parquet).to_pylist()
    assert len(typed) == 4
    assert [row["record_kind"] for row in typed] == ["pose_solver_run", "pose_solver_run", "target_measurement", "target_measurement"]
    target = typed[2]
    assert (target["pair_id"], target["geometry_sha256"], target["solver_id"], target["target_range_m"]) == (
        "pair-1", "c" * 64, "SQPNP", 17.25)
    assert typed[3]["reason"] == "nonplanar"
    assert typed[3]["target_range_m"] is None
    manifest = json.loads(saved.manifest.read_text())
    assert manifest["artifact_details"]["solver_results"]["derived_from"] == [
        manifest["artifact_details"]["solver_runs"], manifest["artifact_details"]["method_result_terrain_pnp"]]
    assert manifest["artifact_details"]["solver_results"]["row_count"] == 4
    assert _measurement_review_mapping(root, session_root=root.parent.parent)["method_results"]["terrain_pnp"] == raw_measurement


def test_opt_in_legacy_target_outcome_keeps_missing_solver_identity(tmp_path):
    from Workstation.workstation_core.method_evaluation import MethodEvaluationOutcome, MethodEvaluationBundle
    root = tmp_path / "s" / "measurements" / "m000001"
    shared = dict(measurement_id="m000001", pair_id="pair-1", pair_sequence=1,
                  snapshot_sha256="a" * 64, request_generation=1)
    outcome = MethodEvaluationOutcome(**shared, method_id="terrain_pnp", method_instance_id="legacy",
                                       status="BLOCKED", reasons=("missing input",))
    bundle = MethodEvaluationBundle(**shared, outcomes=(outcome,))
    saved = _save(root, solver_evidence={}, method_evaluation_bundle_rows=[bundle.to_record()])
    typed = pq.read_table(saved.solver_results_parquet).to_pylist()
    assert len(typed) == 1
    assert typed[0]["record_kind"] == "target_measurement"
    assert typed[0]["solver_run_id"] is None
    assert json.loads(typed[0]["row_json"])["method_evaluation_sha256"] == outcome.canonical_sha256()
