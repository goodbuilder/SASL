"""Authoritative solver evidence survives package save/reopen without axis changes."""
from __future__ import annotations

import hashlib
import json

import pytest

from Workstation.workstation_core.recording_reader import read_measurement_stream
from Workstation.workstation_core.session_storage.finalize import save_session_files
from Workstation.workstation_core.session_storage.review import _measurement_review_mapping
from Workstation.workstation_core.session_storage.schema import SOLVER_EVIDENCE_STREAMS


class OnePass:
    def __init__(self, row):
        self.row = row
        self.iterations = 0

    def __iter__(self):
        self.iterations += 1
        assert self.iterations == 1
        yield self.row


def _save(root, **kwargs):
    return save_session_files(root, metadata={"session_id": "s", "measurement_id": "m000001"},
                              pair_rows=[{"pair_id": "pair-1"}], **kwargs)


def _evidence():
    return {
        "observation_sets": [{"observation_set_id": "obs-1", "target_points_ned_m": [[41., -13., 23.]],
                              "image_points_px": [[317., 119.]], "axis_contract": "North,East,Down; metres"}],
        "solver_configs": [{"solver_config_id": "cfg-1", "solver_id": "SQPNP", "seed": 123}],
        "solver_batches": [{"batch_id": "batch-1", "requested_solver_run_ids": ["run-1", "run-2"]}],
        "solver_runs": [{"solver_run_id": "run-1", "status": "FAILED", "reason": "degenerate"}],
        "pose_solutions": [{"pose_solution_id": "pose-1", "center_ned_m": [17., -3., 5.],
                            "rotation_ned_from_camera_rdf": [[0., 0., 1.], [1., 0., 0.], [0., 1., 0.]]}],
    }


def test_solver_streams_are_one_pass_verified_canonical_and_review_reopenable(tmp_path):
    root = tmp_path / "s" / "measurements" / "m000001"
    expected = _evidence()
    sources = {name: OnePass(rows[0]) for name, rows in expected.items()}
    saved = _save(root, solver_evidence=sources)
    manifest = json.loads(saved.manifest.read_text())
    assert manifest["schema"] == "workstation-measurement-storage-v5"
    assert manifest["schema_version"] == 5
    review = _measurement_review_mapping(root, session_root=root.parent.parent)
    assert review["solver_evidence"] == expected
    for name, (role, path, _identity) in SOLVER_EVIDENCE_STREAMS.items():
        assert sources[name].iterations == 1
        assert list(read_measurement_stream(root, role).rows) == expected[name]
        raw = (root / path).read_bytes()
        assert raw == (json.dumps(expected[name][0], ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n").encode()
        detail = manifest["artifact_details"][name]
        assert detail["sha256"] == hashlib.sha256(raw).hexdigest()
        assert detail["row_count"] == 1
        assert role in manifest["completeness"]["required_authoritative_roles"]
        assert root / path in saved.authoritative_jsonl_files


def test_legacy_save_remains_v4_and_omits_new_streams(tmp_path):
    root = tmp_path / "s" / "measurements" / "m000001"
    saved = _save(root)
    manifest = json.loads(saved.manifest.read_text())
    assert manifest["schema_version"] == 4
    assert not set(SOLVER_EVIDENCE_STREAMS).intersection(manifest["artifact_details"])
    assert "solver_evidence" not in _measurement_review_mapping(root, session_root=root.parent.parent)


def test_empty_opt_in_materializes_all_five_required_streams(tmp_path):
    root = tmp_path / "s" / "measurements" / "m000001"
    _save(root, solver_evidence={})
    review = _measurement_review_mapping(root, session_root=root.parent.parent)
    assert review["solver_evidence"] == {key: [] for key in SOLVER_EVIDENCE_STREAMS}


@pytest.mark.parametrize("evidence, error", [
    ({"unknown": []}, "unknown solver evidence"),
    ({"solver_runs": [{}]}, "solver_run_id"),
    ({"solver_runs": [{"solver_run_id": "same"}, {"solver_run_id": "same"}]}, "duplicate"),
    ({"solver_runs": [{"solver_run_id": "run", "value": float("nan")}]}, "non-finite"),
])
def test_malformed_evidence_refuses_publication(tmp_path, evidence, error):
    root = tmp_path / "s" / "measurements" / "m000001"
    with pytest.raises((TypeError, ValueError), match=error):
        _save(root, solver_evidence=evidence)
    assert not (root / "measurement.json").exists()


def test_tampered_solver_file_refuses_review_and_reader(tmp_path):
    root = tmp_path / "s" / "measurements" / "m000001"
    _save(root, solver_evidence=_evidence())
    (root / "data/raw/solver_runs.jsonl").write_text('{"solver_run_id": "corrupt"}\n')
    with pytest.raises(OSError):
        read_measurement_stream(root, "raw/solver_runs")
    with pytest.raises(OSError):
        _measurement_review_mapping(root, session_root=root.parent.parent)


def test_v5_missing_required_descriptor_refuses_review(tmp_path):
    root = tmp_path / "s" / "measurements" / "m000001"
    _save(root, solver_evidence={})
    manifest_path = root / "measurement.json"
    manifest = json.loads(manifest_path.read_text())
    del manifest["artifact_details"]["solver_runs"]
    manifest_path.write_text(json.dumps(manifest))
    with pytest.raises(OSError, match="omits authoritative stream"):
        _measurement_review_mapping(root, session_root=root.parent.parent)


def test_save_worker_detaches_evidence_and_passes_it_to_finalizer(tmp_path, monkeypatch):
    from Workstation.workers import session_workers
    calls = []
    evidence = _evidence()
    worker = session_workers.SessionSaveWorker(output_dir=tmp_path, metadata={}, pair_rows=[],
                                                camera_rows={}, px4_rows={}, solver_evidence=evidence)
    evidence["solver_runs"][0]["status"] = "MUTATED"
    monkeypatch.setattr(session_workers, "save_session_files", lambda *args, **kwargs: calls.append(kwargs) or object())
    worker.run()
    assert calls[0]["solver_evidence"]["solver_runs"][0]["status"] == "FAILED"


def test_recovery_snapshot_wins_over_live_optical_snapshot():
    from Workstation.recording.session_save import _solver_evidence_for_save
    recovered = _evidence()
    live = _evidence()
    live["solver_runs"][0]["status"] = "SUCCESS"
    metadata = {"solver_evidence": recovered,
                "optical_pose": {"snapshot": {"solver_evidence": live}}}
    snapshot = _solver_evidence_for_save(metadata)
    assert snapshot == recovered
    snapshot["solver_runs"][0]["status"] = "CHANGED"
    assert recovered["solver_runs"][0]["status"] == "FAILED"
    assert _solver_evidence_for_save({"optical_pose": {"snapshot": {"solver_evidence": live}}}) == live
    assert _solver_evidence_for_save({}) is None


def test_solver_review_sheets_include_failures_configs_and_summary(tmp_path):
    from zipfile import ZipFile
    from xml.etree import ElementTree as ET
    from Workstation.workstation_core.session_review import MeasurementReview, write_session_review_xlsx
    evidence = _evidence()
    evidence["solver_runs"] = [
        {"solver_run_id": "run-1", "method_id": "terrain_pnp", "solver_id": "SQPNP",
         "solver_config_id": "cfg-1", "status": "SUCCESS", "duration_ms": 2.},
        {"solver_run_id": "run-2", "method_id": "terrain_pnp", "solver_id": "SQPNP",
         "solver_config_id": "cfg-1", "status": "FAILED", "duration_ms": 4., "reason": "bad point"},
    ]
    review = MeasurementReview.from_mapping({"measurement_id": "m000001", "solver_evidence": evidence})
    assert review.solver_evidence["solver_runs"][1]["reason"] == "bad point"
    path = write_session_review_xlsx(tmp_path, session_id="s", measurements=[review])
    with ZipFile(path) as archive:
        main = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        names = [sheet.attrib["name"] for sheet in workbook.find(main + "sheets")]
        assert {"SolverRuns", "SolverConfigs", "SolverSummary"}.issubset(names)
        for name, required in (("SolverRuns", ("bad point", "FAILED", "SQPNP", "execution_ms")),
                               ("SolverConfigs", ("cfg-1",)),
                               ("SolverSummary", ("success_count", "mean_duration_ms", "FAILED"))):
            index = names.index(name) + 1
            xml = archive.read(f"xl/worksheets/sheet{index}.xml").decode()
            assert all(value in xml for value in required)
            if name == "SolverRuns":
                assert "<t>duration_ms</t>" not in xml


def test_unadmitted_empty_optical_ledger_does_not_opt_save_into_v5():
    from Workstation.recording.session_save import _solver_evidence_for_save
    empty = {key: [] for key in SOLVER_EVIDENCE_STREAMS}
    assert _solver_evidence_for_save({"optical_pose": {"snapshot": {"solver_evidence": empty}}}) is None
    assert _solver_evidence_for_save({"solver_evidence": empty}) is None
    empty["solver_batches"] = [{"batch_id": "b", "status": "COMPLETED"}]
    assert _solver_evidence_for_save({"optical_pose": {"snapshot": {"solver_evidence": empty}}}) == empty
