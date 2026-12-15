"""Synthetic acceptance fixtures; no simulation, hardware, or manuscript access."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("check_review_gate_acceptance.py")
SPEC = importlib.util.spec_from_file_location("check_review_gate_acceptance", SCRIPT)
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


def write_matrix(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


@pytest.fixture
def full_pass(tmp_path):
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    artifact = evidence / "result.json"
    artifact.write_text('{"synthetic": true}\n', encoding="utf-8")
    sha256 = hashlib.sha256(artifact.read_bytes()).hexdigest()
    rows = [{"gate_id": gate, "future_simulation_gate_status": "PASS"} for gate in checker.EXPECTED_GATE_IDS]
    payload = {"schema_version": 1, "gates": {
        gate: {"review_status": "PASS", "evidence": [{"path": "result.json", "sha256": sha256}]}
        for gate in checker.EXPECTED_GATE_IDS
    }}
    matrix = tmp_path / "matrix.csv"
    receipt = tmp_path / "receipt.json"
    write_matrix(matrix, rows)
    receipt.write_text(json.dumps(payload), encoding="utf-8")
    return matrix, receipt, evidence, rows, payload


def test_full_pass_fixture_and_cli_roots(full_pass, capsys):
    matrix, receipt, evidence, _, _ = full_pass
    result = checker.check_acceptance(matrix, receipt, evidence)
    assert result == {"status": "PASS", "expected_gate_count": 25, "accepted_gate_count": 25,
                      "errors": [], "open_gates": {}}
    assert checker.main(["--project-root", str(matrix.parent), "--matrix", matrix.name,
                         "--receipt", receipt.name, "--evidence-root", evidence.name]) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "PASS"


def test_reports_missing_duplicate_and_non_pass_together(full_pass, capsys):
    matrix, receipt, evidence, rows, _ = full_pass
    rows.pop()
    rows.append(dict(rows[0]))
    rows[1]["future_simulation_gate_status"] = "PENDING"
    write_matrix(matrix, rows)
    result = checker.check_acceptance(matrix, receipt, evidence)
    assert set(result["open_gates"]) == {"G-R1-1", "G-R1-2", "G-R3-7"}
    assert "found 2" in result["open_gates"]["G-R1-1"][0]
    assert "PENDING" in result["open_gates"]["G-R1-2"][0]
    assert "found 0" in result["open_gates"]["G-R3-7"][0]
    assert checker.main(["--matrix", str(matrix), "--receipt", str(receipt),
                         "--evidence-root", str(evidence)]) == 1
    assert json.loads(capsys.readouterr().out)["status"] == "FAIL"


def test_missing_evidence_and_hash_mismatch_are_reported(full_pass):
    matrix, receipt, evidence, _, payload = full_pass
    payload["gates"]["G-R1-1"]["evidence"][0]["path"] = "missing.json"
    payload["gates"]["G-R1-2"]["evidence"][0]["sha256"] = "0" * 64
    receipt.write_text(json.dumps(payload), encoding="utf-8")
    result = checker.check_acceptance(matrix, receipt, evidence)
    assert set(result["open_gates"]) == {"G-R1-1", "G-R1-2"}
    assert "missing or unreadable" in result["open_gates"]["G-R1-1"][0]
    assert "SHA-256 mismatch" in result["open_gates"]["G-R1-2"][0]


@pytest.mark.parametrize("bad_path", ["../result.json", "/tmp/result.json", "C:\\result.json"])
def test_rejects_nonportable_or_escaping_evidence_paths(full_pass, bad_path):
    matrix, receipt, evidence, _, payload = full_pass
    payload["gates"]["G-R1-1"]["evidence"][0]["path"] = bad_path
    receipt.write_text(json.dumps(payload), encoding="utf-8")
    assert "G-R1-1" in checker.check_acceptance(matrix, receipt, evidence)["open_gates"]


def test_missing_receipt_entry_and_empty_evidence_fail(full_pass):
    matrix, receipt, evidence, _, payload = full_pass
    del payload["gates"]["G-R1-1"]
    payload["gates"]["G-R1-2"]["evidence"] = []
    receipt.write_text(json.dumps(payload), encoding="utf-8")
    assert set(checker.check_acceptance(matrix, receipt, evidence)["open_gates"]) == {"G-R1-1", "G-R1-2"}


def test_matrix_pass_cannot_override_unreviewed_receipt(full_pass):
    matrix, receipt, evidence, _, payload = full_pass
    payload["gates"]["G-R1-1"]["review_status"] = "NOT_REVIEWED"
    receipt.write_text(json.dumps(payload), encoding="utf-8")
    result = checker.check_acceptance(matrix, receipt, evidence)
    assert result["status"] == "FAIL"
    assert result["accepted_gate_count"] == 24
    assert "receipt review_status must be PASS" in result["open_gates"]["G-R1-1"][0]


def test_optional_matrix_evidence_must_match_receipt(full_pass):
    matrix, receipt, evidence, rows, _ = full_pass
    for row in rows:
        row["evidence_files"] = '["result.json"]'
    write_matrix(matrix, rows)
    assert checker.check_acceptance(matrix, receipt, evidence)["status"] == "PASS"
    rows[0]["evidence_files"] = "unreceipted.json"
    write_matrix(matrix, rows)
    result = checker.check_acceptance(matrix, receipt, evidence)
    assert "differs from receipt" in result["open_gates"]["G-R1-1"][0]


def test_unreadable_inputs_report_all_open_gates(tmp_path):
    result = checker.check_acceptance(tmp_path / "absent.csv", tmp_path / "absent.json", tmp_path)
    assert result["status"] == "FAIL"
    assert len(result["errors"]) == 2
    assert len(result["open_gates"]) == 25


def test_unexpected_matrix_gate_and_duplicate_receipt_key_fail(full_pass):
    matrix, receipt, evidence, rows, _ = full_pass
    rows.append({"gate_id": "G-R4-1", "future_simulation_gate_status": "PASS"})
    write_matrix(matrix, rows)
    result = checker.check_acceptance(matrix, receipt, evidence)
    assert result["status"] == "FAIL"
    assert "unexpected matrix gate" in result["errors"][0]
    receipt.write_text('{"schema_version":1,"gates":{},"gates":{}}', encoding="utf-8")
    assert any("duplicate receipt key" in error
               for error in checker.check_acceptance(matrix, receipt, evidence)["errors"])


def test_symlink_escape_is_rejected(full_pass):
    matrix, receipt, evidence, _, payload = full_pass
    outside = evidence.parent / "outside.json"
    outside.write_text("outside", encoding="utf-8")
    (evidence / "link.json").symlink_to(outside)
    payload["gates"]["G-R1-1"]["evidence"][0]["path"] = "link.json"
    receipt.write_text(json.dumps(payload), encoding="utf-8")
    assert "escapes evidence root" in checker.check_acceptance(matrix, receipt, evidence)["open_gates"]["G-R1-1"][0]
