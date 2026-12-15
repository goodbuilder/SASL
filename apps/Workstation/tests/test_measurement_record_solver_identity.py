"""Pending and completed solver results share identity without overwriting siblings."""
from dataclasses import replace

import pytest

from Workstation.workstation_core.measurement_record import MeasurementRecord
from Workstation.workstation_core.method_evaluation import (
    METHOD_EVALUATION_REQUEST_SCHEMA_V2, METHOD_EVALUATION_SCHEMA_V2,
)
from Workstation.tests.measurement_fixtures import (
    MEASUREMENT_ID, STARTED_LOCAL, checkerboard_attempt, frozen_snapshot, request_for, outcome_for,
)


def setup_record():
    record = MeasurementRecord(
        measurement_id=MEASUREMENT_ID, file_prefix="test", workbook_path=None,
        started_local=STARTED_LOCAL, started_utc_ns=1, started_monotonic_ns=1,
    )
    attempt = checkerboard_attempt(1)
    snapshot = frozen_snapshot(attempt)
    identity = dict(solver_id="SQPNP", solver_config_id="config-a", solver_run_id="run-a", observation_set_id="obs")
    request = replace(request_for(attempt, snapshot), schema=METHOD_EVALUATION_REQUEST_SCHEMA_V2, **identity)
    return record, attempt, snapshot, request


def test_pending_completed_and_late_sibling_outcomes_preserve_exact_identity():
    record, attempt, snapshot, first = setup_record()
    second = replace(first, solver_id="EPNP", solver_run_id="run-b")
    record.register_pair(snapshot.canonical_payload(), submitted_method_ids=(first.method_id,),
                         submitted_requests=(first.to_mapping(), second.to_mapping()), not_attempted={},
                         method_evidence={first.method_id + "/config-a": {"ready": True, "source": "variant"}, "_selected": {"ready": True}})
    rows = record.results_snapshot()["rows"]
    assert len(rows) == 2
    assert [row["solver_run_id"] for row in rows] == ["run-a", "run-b"]
    assert all(row["status"] == "PENDING" for row in rows)
    assert all(row["evidence"]["source"] == "variant" for row in rows)
    assert record._comparison_participants == {first.method_id}
    assert record.pending_method_count() == 2
    base = outcome_for(attempt, snapshot)
    first_outcome = replace(base, schema=METHOD_EVALUATION_SCHEMA_V2, solver_id=first.solver_id,
                            solver_config_id=first.solver_config_id, solver_run_id=first.solver_run_id,
                            observation_set_id="obs")
    record.note_outcome(first_outcome.to_record())
    assert record.pending_method_count() == 1
    completed = record.results_snapshot()["rows"][0]
    assert completed["solver_run_id"] == rows[0]["solver_run_id"]
    assert completed["derived"]["range_m"] > 0
    second_outcome = replace(first_outcome, solver_id="EPNP", solver_run_id="run-b", status="FAILED", result={}, reasons=("bad fit",))
    record.note_outcome(second_outcome.to_record())
    record.note_outcome(first_outcome.to_record())
    assert record.pending_method_count() == 0
    assert [row["status"] for row in record.results_snapshot()["rows"]] == [first_outcome.status, "FAILED"]
    assert len(record.snapshot().method_results_for(first.method_id)) == 2


def test_fail_pending_keeps_solver_identity_and_pair_membership():
    record, attempt, snapshot, request = setup_record()
    record.register_pair(snapshot.canonical_payload(), submitted_method_ids=(),
                         submitted_requests=(request.to_mapping(),), not_attempted={})
    assert record.pending_method_keys() == ((snapshot.pair_id, request.method_id, "SQPNP", "config-a", "run-a"),)
    assert record.fail_pending("shutdown") == 1
    row = record.results_snapshot()["rows"][0]
    assert row["status"] == "FAILED"
    assert row["outcome"]["solver_run_id"] == "run-a"
    assert row["outcome"]["pair_id"] == snapshot.pair_id
    assert record.results_snapshot()["all_terminal"]


def test_cross_pair_admission_rejected_and_legacy_keys_unchanged():
    record, attempt, snapshot, request = setup_record()
    bad = replace(request, pair_id="other-pair")
    with pytest.raises(ValueError, match="different measurement pair"):
        record.register_pair(snapshot.canonical_payload(), submitted_method_ids=(),
                             submitted_requests=(bad.to_mapping(),), not_attempted={})
    assert record.snapshot().pairs == ()
    record.register_pair(snapshot.canonical_payload(), submitted_method_ids=(request.method_id,), not_attempted={})
    assert record.pending_method_keys() == ((snapshot.pair_id, request.method_id),)
    record.note_outcome(outcome_for(attempt, snapshot).to_record())
    assert record.pending_method_count() == 0
    assert "solver_id" not in record.results_snapshot()["rows"][0]
