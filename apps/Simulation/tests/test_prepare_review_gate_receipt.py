import csv
import hashlib
import json

import pytest

from apps.Simulation.campaigns.stereo_v1_1.check_review_gate_acceptance import (
    EXPECTED_GATE_IDS,
    check_acceptance,
)
from apps.Simulation.campaigns.stereo_v1_1.prepare_review_gate_receipt import (
    prepare_receipt,
)


def _matrix(path, root, *, mutate=None, status="PENDING_FUTURE_SIMULATION"):
    rows = []
    for index, gate_id in enumerate(EXPECTED_GATE_IDS):
        relative = f"evidence/{index:02d}.json"
        artifact = root / relative
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text(json.dumps({"gate": gate_id}) + "\n", encoding="utf-8")
        rows.append({"gate_id": gate_id, "future_simulation_gate_status": status,
                     "evidence_files": relative})
    if mutate:
        mutate(rows)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return rows


def test_receipt_binds_all_25_files_without_approving_gates(tmp_path):
    root = tmp_path / "run"
    root.mkdir()
    matrix = tmp_path / "matrix.csv"
    _matrix(matrix, root)

    receipt = prepare_receipt(matrix, root)

    assert receipt["review_status"] == "NOT_REVIEWED"
    assert set(receipt["gates"]) == set(EXPECTED_GATE_IDS)
    for gate_id, item in receipt["gates"].items():
        evidence = item["evidence"][0]
        expected = hashlib.sha256((root / evidence["path"]).read_bytes()).hexdigest()
        assert item["review_status"] == "NOT_REVIEWED"
        assert evidence["sha256"] == expected
def test_receipt_paths_match_checker_but_pending_rows_still_fail_closed(tmp_path):
    root = tmp_path / "run"
    root.mkdir()
    matrix = tmp_path / "matrix.csv"
    _matrix(matrix, root)
    receipt_path = root / "review_gate_receipt.json"
    receipt_path.write_text(json.dumps(prepare_receipt(matrix, root)), encoding="utf-8")

    result = check_acceptance(matrix, receipt_path, root)

    assert result["status"] == "FAIL"
    assert result["accepted_gate_count"] == 0
    assert all(any("requires PASS" in issue for issue in errors)
               for errors in result["open_gates"].values())


def test_receipt_rejects_traversal_paths(tmp_path):
    root = tmp_path / "run"
    root.mkdir()
    matrix = tmp_path / "matrix.csv"

    def mutate(rows):
        rows[0]["evidence_files"] = "../outside.json"

    _matrix(matrix, root, mutate=mutate)
    with pytest.raises(ValueError, match="escapes the run root"):
        prepare_receipt(matrix, root)


def test_receipt_rejects_missing_evidence_without_partial_output(tmp_path):
    root = tmp_path / "run"
    root.mkdir()
    matrix = tmp_path / "matrix.csv"

    def mutate(rows):
        rows[0]["evidence_files"] = "evidence/not-created.json"

    _matrix(matrix, root, mutate=mutate)
    with pytest.raises(FileNotFoundError, match="required evidence file is missing"):
        prepare_receipt(matrix, root)


def test_receipt_rejects_duplicate_or_missing_gate_ids(tmp_path):
    root = tmp_path / "run"
    root.mkdir()
    matrix = tmp_path / "matrix.csv"

    def mutate(rows):
        rows[-1]["gate_id"] = rows[0]["gate_id"]

    _matrix(matrix, root, mutate=mutate)
    with pytest.raises(ValueError, match="duplicate gate IDs"):
        prepare_receipt(matrix, root)
