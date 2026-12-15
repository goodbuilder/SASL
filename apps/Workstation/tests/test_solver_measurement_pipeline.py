"""Multiple solver results survive frozen planning, projection and journal replay."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from Workstation.measurement.frozen_inputs import FrozenGeometryInputs
from Workstation.measurement.planning import plan_frozen_pair
from Workstation.measurement.projection import ResultProjectionService
from Workstation.measurement.commit import ResultCommitService
from Workstation.workstation_core.measurement_methods import MeasurementMethodStatus
from Workstation.workstation_core.method_evaluation import (
    METHOD_EVALUATION_REQUEST_SCHEMA_V2, METHOD_EVALUATION_BUNDLE_SCHEMA_V2,
    MethodEvaluationBundle, evaluate_method_request,
)
from Workstation.tests.measurement_fixtures import checkerboard_attempt, frozen_snapshot


def _status(solver="SQPNP", *, ready=True):
    return MeasurementMethodStatus(
        method_id="checkerboard_stereo", instance_id=f"pose:{solver}", ready=ready,
        reasons=() if ready else ("insufficient observations",),
        solver_id=solver, solver_config_id=f"config:{solver}",
        solver_run_id=f"pose-run:{solver}", pose_solution_id=f"pose:{solver}",
        observation_set_id="calibration-observations", batch_id="calibration-batch",
    )


def _plan(monkeypatch, *, legacy=False):
    attempt = checkerboard_attempt(1)
    snapshot = frozen_snapshot(attempt)
    statuses = ((_status(), _status("EPNP"), _status("AP3P")) if not legacy else (
        MeasurementMethodStatus(method_id="checkerboard_stereo", instance_id="legacy", ready=True),))
    context = FrozenGeometryInputs(
        config=None, statuses=statuses, methods={}, errors={}, generation_id="generation",
        selection_reason="test", selected_method_id="checkerboard_stereo",
        selected_instance_id="pose:SQPNP",
    )
    frozen = SimpleNamespace(snapshot=snapshot, geometry_inputs=context)

    def resolve(_frozen, status, _context):
        if status.solver_id == "AP3P":
            raise ValueError("invalid correspondence geometry")
        return replace(attempt, measurement_method_instance_id=status.instance_id)

    monkeypatch.setattr("Workstation.measurement.planning.resolve_measurement_attempt", resolve)
    return plan_frozen_pair(frozen, enqueued_monotonic_ns=1), frozen


def test_frozen_plan_keeps_variants_and_explicit_failures_with_shared_inputs(monkeypatch):
    plan, frozen = _plan(monkeypatch)
    rows = tuple(row for row in plan.requests if row.method_id == "checkerboard_stereo")
    assert [row.solver_id for row in rows] == ["AP3P", "EPNP", "SQPNP"]
    assert len({row.execution_key for row in plan.requests}) == len(plan.requests)
    assert {row.schema for row in plan.requests} == {METHOD_EVALUATION_REQUEST_SCHEMA_V2}
    assert {row.snapshot_sha256 for row in plan.requests} == {frozen.snapshot.canonical_sha256()}
    assert {row.observation_set_id for row in plan.requests} == {frozen.snapshot.canonical_sha256()}
    assert rows[0].attempt_payload is None
    assert "invalid correspondence geometry" in rows[0].blocked_reasons[0]
    assert rows[1].pose_solution_id == "pose:EPNP"
    assert rows[1].solver_run_id != "pose-run:EPNP"
    assert plan.evidence["_selected"]["solver_config_id"] == "config:SQPNP"
    repeat = plan_frozen_pair(frozen, enqueued_monotonic_ns=999)
    assert tuple(row.execution_key for row in repeat.requests) == tuple(row.execution_key for row in plan.requests)
    for request in plan.requests:
        if request.method_id != "checkerboard_stereo":
            assert request.blocked_reasons


def test_legacy_plan_still_submits_only_ready_single_method(monkeypatch):
    plan, _ = _plan(monkeypatch, legacy=True)
    assert len(plan.requests) == 1
    assert not plan.requests[0].solver_run_id
    assert plan.requests[0].schema == "workstation-method-evaluation-request-v1"


def test_ambiguous_method_is_not_flattened_or_implicitly_selected(monkeypatch):
    plan, _ = _plan(monkeypatch)
    outcomes = tuple(evaluate_method_request(row) for row in plan.requests)
    bundle = MethodEvaluationBundle(
        measurement_id=plan.snapshot.measurement_id, pair_id=plan.snapshot.pair_id,
        pair_sequence=plan.snapshot.pair_sequence, snapshot_sha256=plan.snapshot.canonical_sha256(),
        request_generation=plan.snapshot.pair_sequence, outcomes=outcomes,
        schema=METHOD_EVALUATION_BUNDLE_SCHEMA_V2,
    )
    service = ResultProjectionService(state=None, inputs=None, actions=None)
    flattened = service._bundle_flat_fields(bundle)
    legacy_adapter = SimpleNamespace(outcomes=bundle.outcomes, to_record=lambda: {}, outcome_for=lambda _: None)
    assert service._bundle_flat_fields(legacy_adapter) == flattened
    assert "m_checkerboard_stereo_range_m" not in flattened
    record = SimpleNamespace(selected_solver_id="", selected_solver_config_id="")
    owner = SimpleNamespace(_measurement_registry=lambda: SimpleNamespace(record_for=lambda _: record))
    assert ResultCommitService._selected_outcome_for(owner, bundle, "checkerboard_stereo") is None
    record.selected_solver_config_id = "config:SQPNP"
    chosen = ResultCommitService._selected_outcome_for(owner, bundle, "checkerboard_stereo")
    assert chosen.solver_id == "SQPNP"
    row = service._method_result_row(bundle, chosen)
    assert row["solver_run_id"] == chosen.solver_run_id
    assert row["pose_solution_id"] == "pose:SQPNP"


def test_solver_journal_replay_keeps_selection_and_every_outcome(tmp_path, monkeypatch):
    from Workstation.workstation_core.measurement_data_store import MeasurementDataStore
    from Workstation.workstation_core.measurement_record import MeasurementRegistry
    from Workstation.workstation_core.measurement_journal import load_measurement_record
    plan, _ = _plan(monkeypatch)
    store = MeasurementDataStore(tmp_path, timestamped_filenames=True)
    registry = MeasurementRegistry(
        data_root_provider=lambda: tmp_path, per_run_storage=True,
        context_started=store.register_measurement, context_stopped=store.finish_measurement,
        journal_sink=lambda payload: store.enqueue("measurement.journal", payload, priority=True),
    )
    record = registry.begin(plan.snapshot.measurement_id, started_utc_ns=1_000_000_000,
                            started_monotonic_ns=10)
    record.set_selected_solver(method_id="checkerboard_stereo", solver_id="SQPNP",
                               solver_config_id="config:SQPNP")
    record.register_pair(plan.snapshot.canonical_payload(),
        submitted_method_ids=tuple(dict.fromkeys(row.method_id for row in plan.requests)),
        submitted_requests=tuple(row.to_mapping() for row in plan.requests),
        not_attempted=dict(plan.not_attempted), method_evidence=dict(plan.evidence))
    for request in plan.requests:
        registry.route_outcome(evaluate_method_request(request))
    registry.stop(plan.snapshot.measurement_id, stopped_utc_ns=9_000_000_000,
                  stopped_monotonic_ns=9_000_000_000)
    assert store.close(timeout_s=3)
    path = registry.context_for(plan.snapshot.measurement_id).stream_path("measurement_journal")
    monkeypatch.setattr("Workstation.workstation_core.measurement_record.derive_method_result",
        lambda *_: (_ for _ in ()).throw(AssertionError("recomputed")))
    before_bytes = path.read_bytes()
    rebuilt = load_measurement_record(path)
    assert path.read_bytes() == before_bytes
    assert rebuilt.selected_solver_id == "SQPNP"
    assert rebuilt.selected_solver_config_id == "config:SQPNP"
    assert len(rebuilt.snapshot().method_results) == len(plan.requests)
    rows = rebuilt.snapshot().method_results_for("checkerboard_stereo")
    assert {row.solver_id for row in rows} == {"SQPNP", "EPNP", "AP3P"}
    assert all(row.status != "PENDING" for row in rows)
    assert rebuilt.storage_snapshot()["raw_read_errors"] == 0


def test_shutdown_fail_pending_replay_replaces_each_solver_row_without_duplicates(tmp_path, monkeypatch):
    from Workstation.workstation_core.measurement_data_store import MeasurementDataStore
    from Workstation.workstation_core.measurement_record import MeasurementRegistry
    from Workstation.workstation_core.measurement_journal import load_measurement_record
    plan, _ = _plan(monkeypatch)
    requests = tuple(row for row in plan.requests if row.method_id == "checkerboard_stereo" and row.attempt_payload)
    assert len(requests) == 2
    store = MeasurementDataStore(tmp_path, timestamped_filenames=True)
    registry = MeasurementRegistry(data_root_provider=lambda: tmp_path, per_run_storage=True,
        context_started=store.register_measurement, context_stopped=store.finish_measurement,
        journal_sink=lambda payload: store.enqueue("measurement.journal", payload, priority=True))
    record = registry.begin(plan.snapshot.measurement_id, started_utc_ns=1_000_000_000,
                            started_monotonic_ns=10)
    record.register_pair(plan.snapshot.canonical_payload(),
        submitted_method_ids=("checkerboard_stereo",),
        submitted_requests=tuple(row.to_mapping() for row in requests), not_attempted={})
    assert record.pending_method_count() == 2
    assert record.fail_pending("shutdown interrupted solver") == 2
    registry.stop(plan.snapshot.measurement_id, stopped_utc_ns=9_000_000_000,
                  stopped_monotonic_ns=9_000_000_000)
    before_count = len(record.snapshot().method_results)
    assert store.close(timeout_s=3)
    path = registry.context_for(plan.snapshot.measurement_id).stream_path("measurement_journal")
    original_bytes = path.read_bytes()
    rebuilt = load_measurement_record(path)
    assert path.read_bytes() == original_bytes
    assert rebuilt.pending_method_count() == 0
    assert len(rebuilt.snapshot().method_results) == before_count
    rows = rebuilt.snapshot().method_results_for("checkerboard_stereo")
    assert len(rows) == 2
    assert {row.solver_id for row in rows} == {"EPNP", "SQPNP"}
    assert {row.status for row in rows} == {"FAILED"}
    assert {row.reason for row in rows} == {"shutdown interrupted solver"}
