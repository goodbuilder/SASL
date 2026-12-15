"""Versioned solver identity without changes to numerical frame contracts."""
from __future__ import annotations

import hashlib
import json
from dataclasses import replace

import pytest

from Workstation.workstation_core.method_evaluation import (
    METHOD_EVALUATION_BUNDLE_SCHEMA_V2,
    METHOD_EVALUATION_REQUEST_SCHEMA_V2,
    METHOD_EVALUATION_SCHEMA_V2,
    MethodEvaluationBundle,
    MethodEvaluationOutcome,
    MethodEvaluationRequest,
    evaluate_method_request,
    failed_outcome,
)


def _digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, allow_nan=False,
        sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _legacy_record():
    # Independently specified saved v1 row; defaults must not add hash fields.
    payload = {
        "schema": "workstation-method-evaluation-v1",
        "measurement_id": "m", "pair_id": "p", "pair_sequence": 1,
        "snapshot_sha256": "a" * 64, "request_generation": 2,
        "method_id": "terrain_pnp", "method_instance_id": "legacy-profile",
        "status": "BLOCKED", "attempt_sha256": "", "attempt_payload": {},
        "geometry_sha256": "", "result": {}, "reasons": ["no input"],
        "warnings": [], "enqueued_monotonic_ns": 0,
        "worker_started_monotonic_ns": 0, "completed_monotonic_ns": 0,
        "queue_wait_ms": None, "evaluation_duration_ms": None, "reused_inputs": [],
    }
    return {**payload, "method_evaluation_sha256": _digest(payload)}


def _outcome(solver="SQPNP", *, method="terrain_pnp"):
    return MethodEvaluationOutcome(
        measurement_id="m", pair_id="p", pair_sequence=1,
        snapshot_sha256="a" * 64, request_generation=2,
        method_id=method, method_instance_id="profile",
        status="BLOCKED", reasons=("no input",),
        schema=METHOD_EVALUATION_SCHEMA_V2,
        solver_id=solver, solver_config_id=f"config:{solver}",
        solver_run_id=f"run:{solver}", observation_set_id="observations",
        batch_id="batch", pose_solution_id="",
    )


def _bundle(outcomes, **kwargs):
    return MethodEvaluationBundle(
        measurement_id="m", pair_id="p", pair_sequence=1,
        snapshot_sha256="a" * 64, request_generation=2,
        outcomes=outcomes, schema=METHOD_EVALUATION_BUNDLE_SCHEMA_V2, **kwargs,
    )


def test_legacy_outcome_and_bundle_keep_exact_canonical_hashes():
    record = _legacy_record()
    outcome = MethodEvaluationOutcome.from_mapping(record)
    assert outcome.to_record() == record
    payload = {
        "schema": "workstation-method-evaluation-bundle-v1",
        "measurement_id": "m", "pair_id": "p", "pair_sequence": 1,
        "snapshot_sha256": "a" * 64, "request_generation": 2,
        "primary_method_id": "pixhawk_rtk_live", "primary_outcome_sha256": "",
        "submitted_method_ids": ["terrain_pnp"], "planned_methods": {},
        "snapshot_payload": {}, "outcomes": [record],
    }
    stored = {**payload, "method_evaluation_bundle_sha256": _digest(payload)}
    assert MethodEvaluationBundle.from_mapping(stored).to_record() == stored


def test_v2_bundle_roundtrip_preserves_multiple_solver_results():
    sqp, epnp = _outcome(), _outcome("EPNP")
    bundle = _bundle((sqp, epnp))
    recovered = MethodEvaluationBundle.from_mapping(bundle.to_record())
    assert recovered.outcomes_for("terrain_pnp") == (sqp, epnp)
    assert recovered.submitted_method_ids == ("terrain_pnp",)
    assert recovered.outcome_for("terrain_pnp", solver_run_id="run:EPNP") == epnp
    assert recovered.outcome_for("terrain_pnp", solver_config_id="config:SQPNP") == sqp
    assert recovered.outcome_for("terrain_pnp", solver_run_id="missing") is None
    with pytest.raises(ValueError, match="ambiguous"):
        recovered.outcome_for("terrain_pnp")


def test_v2_rejects_duplicate_execution_and_primary_ambiguity():
    one = _outcome()
    with pytest.raises(ValueError, match="duplicate solver execution"):
        _bundle((one, one))
    with pytest.raises(ValueError, match="duplicate solver_run_id"):
        _bundle((one, replace(_outcome("EPNP"), solver_run_id=one.solver_run_id)))
    primary_one = _outcome(method="pixhawk_rtk_live")
    primary_two = _outcome("EPNP", method="pixhawk_rtk_live")
    with pytest.raises(ValueError, match="require primary_solver_run_id"):
        _bundle((primary_one, primary_two))
    bundle = _bundle((primary_one, primary_two), primary_solver_run_id=primary_two.solver_run_id)
    assert bundle.primary == primary_two
    assert MethodEvaluationBundle.from_mapping(bundle.to_record()).primary == primary_two
    with pytest.raises(ValueError, match="does not identify"):
        _bundle((primary_one,), primary_solver_run_id="missing")


def test_legacy_bundle_does_not_accept_solver_aware_outcomes():
    with pytest.raises(ValueError, match="v1 bundle requires v1 outcomes"):
        replace(_bundle((_outcome(),)), schema="workstation-method-evaluation-bundle-v1")
    legacy = MethodEvaluationOutcome.from_mapping(_legacy_record())
    with pytest.raises(ValueError, match="duplicate measurement method"):
        MethodEvaluationBundle(
            measurement_id="m", pair_id="p", pair_sequence=1, snapshot_sha256="a" * 64,
            request_generation=2, outcomes=(legacy, legacy),
        )


def test_v2_request_identity_propagates_through_blocked_and_failed_paths():
    request = MethodEvaluationRequest(
        measurement_id="m", pair_id="p", pair_sequence=1,
        snapshot_sha256="a" * 64, request_generation=2,
        method_id="terrain_pnp", method_instance_id="profile",
        blocked_reasons=("no input",), enqueued_monotonic_ns=1,
        schema=METHOD_EVALUATION_REQUEST_SCHEMA_V2,
        solver_id="SQPNP", solver_config_id="config", solver_run_id="run",
        observation_set_id="observations", batch_id="batch",
    )
    assert MethodEvaluationRequest.from_mapping(request.to_mapping()) == request
    assert request.execution_key == ("terrain_pnp", "config", "run")
    blocked = evaluate_method_request(request, worker_started_monotonic_ns=2)
    failed = failed_outcome(request, status="FAILED", reason="worker exited")
    for outcome in (blocked, failed):
        assert outcome.schema == METHOD_EVALUATION_SCHEMA_V2
        assert outcome.execution_key == request.execution_key
        assert outcome.observation_set_id == request.observation_set_id
        assert outcome.batch_id == request.batch_id


@pytest.mark.parametrize("field", ["solver_id", "solver_config_id", "solver_run_id", "observation_set_id"])
def test_v2_requires_complete_identity(field):
    with pytest.raises(ValueError, match=f"{field} is required"):
        replace(_outcome(), **{field: ""})


def test_identity_is_hashed_and_not_silently_accepted_in_v1():
    row = _outcome().to_record()
    row["solver_id"] = "tampered"
    with pytest.raises(ValueError, match="hash mismatch"):
        MethodEvaluationOutcome.from_mapping(row)
    row = _legacy_record()
    row["solver_id"] = "SQPNP"
    with pytest.raises(ValueError, match="requires evaluation schema v2"):
        MethodEvaluationOutcome.from_mapping(row)


def _solver_request(solver="SQPNP", *, method="terrain_pnp", sequence=1):
    return MethodEvaluationRequest(
        measurement_id="m", pair_id=f"p:{sequence}", pair_sequence=sequence,
        snapshot_sha256="a" * 64, request_generation=2,
        method_id=method, method_instance_id="profile", blocked_reasons=("no input",),
        schema=METHOD_EVALUATION_REQUEST_SCHEMA_V2,
        solver_id=solver, solver_config_id=f"config:{solver}",
        solver_run_id=f"run:{sequence}:{solver}", observation_set_id="observations",
    )


def test_submission_validation_keeps_solver_variants_and_rejects_duplicate_runs():
    from Workstation.workstation_core.method_evaluation_workers import validate_submission
    requests = (_solver_request(), _solver_request("EPNP"))
    assert validate_submission(requests) == requests
    with pytest.raises(ValueError, match="duplicate solver execution"):
        validate_submission((requests[0], requests[0]))
    with pytest.raises(ValueError, match="cannot mix"):
        validate_submission((requests[0], replace(requests[1],
            schema="workstation-method-evaluation-request-v1", solver_id="", solver_config_id="",
            solver_run_id="", observation_set_id="")))


def test_runtime_close_preserves_every_solver_and_backpressure_within_one_pair():
    from Workstation.workstation_core.method_evaluation_workers import _MethodEvaluationRuntime
    runtime = _MethodEvaluationRuntime(start_workers=False, queue_limit=1)
    one, two = _solver_request(), _solver_request("EPNP")
    try:
        admitted = runtime.submit((one, two))
        assert admitted.submitted_method_ids == ("terrain_pnp",)
        assert admitted.submitted_execution_keys == (one.execution_key, two.execution_key)
        assert runtime.pending_method_count("terrain_pnp") == 1
        poll = runtime.poll()
        assert [(row.solver_id, row.status) for row in poll.outcomes] == [("EPNP", "BACKPRESSURE_BLOCKED")]
        closed = runtime.close()
        assert len(closed.completed_bundles) == 1
        bundle = closed.completed_bundles[0]
        assert bundle.schema == METHOD_EVALUATION_BUNDLE_SCHEMA_V2
        assert [(row.solver_id, row.status) for row in bundle.outcomes] == [
            ("SQPNP", "FAILED"), ("EPNP", "BACKPRESSURE_BLOCKED")]
    finally:
        runtime.close()


def test_same_pair_solver_messages_cannot_acknowledge_a_sibling_run():
    from types import SimpleNamespace
    from Workstation.workstation_core.method_evaluation_workers import (
        _MethodEvaluationRuntime, _request_identity,
    )
    one, two = _solver_request(), _solver_request("EPNP")
    slot = SimpleNamespace(current=two)
    assert not _MethodEvaluationRuntime._matches_current(_request_identity(one), slot)
    assert _MethodEvaluationRuntime._matches_current(_request_identity(two), slot)


def test_real_spawned_worker_returns_every_solver_in_canonical_bundle():
    import time
    from Workstation.workstation_core.method_evaluation_workers import MethodEvaluationCoordinator
    runtime = MethodEvaluationCoordinator()
    requests = (_solver_request(), _solver_request("EPNP"))
    outcomes, bundles = [], []
    try:
        runtime.submit(requests)
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline and not bundles:
            poll = runtime.poll()
            outcomes.extend(poll.outcomes)
            bundles.extend(poll.completed_bundles)
            time.sleep(.01)
        assert len(bundles) == 1
        assert {row.solver_run_id for row in outcomes} == {row.solver_run_id for row in requests}
        assert [row.solver_id for row in bundles[0].outcomes] == ["SQPNP", "EPNP"]
        assert {row.status for row in bundles[0].outcomes} == {"BLOCKED"}
        assert runtime.pending_jobs() == {}
    finally:
        runtime.close()
        assert runtime.wait_closed(10)


def test_successful_solver_aware_evaluation_preserves_existing_coordinate_result():
    # Reuse an existing independent checkerboard fixture; identity changes must
    # not change its optical RDF -> baseline-center FRD triangulation result.
    from test_method_evaluation import _attempt, _request
    legacy_request = _request(attempt_payload=_attempt().canonical_payload())
    legacy = evaluate_method_request(legacy_request, worker_started_monotonic_ns=2_000)
    request = replace(legacy_request,
        schema=METHOD_EVALUATION_REQUEST_SCHEMA_V2,
        solver_id="ITERATIVE", solver_config_id="checkerboard-config",
        solver_run_id="checkerboard-run", observation_set_id="checkerboard-input",
        pose_solution_id="checkerboard-pose",
    )
    result = evaluate_method_request(request, worker_started_monotonic_ns=2_000)
    assert result.status == legacy.status == "VALID"
    assert result.result == legacy.result
    assert result.geometry_sha256 == legacy.geometry_sha256
    assert result.execution_key == request.execution_key
    assert result.pose_solution_id == request.pose_solution_id
    assert MethodEvaluationOutcome.from_mapping(result.to_record()) == result
