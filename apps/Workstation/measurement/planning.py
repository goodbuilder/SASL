"""Canonical method fanout using a shared immutable pair snapshot.

Attitudes: body FRD -> earth NED, wxyz. GPS baselines: NED metres.
Optical R,t: X_right_RDF = R_right_from_left X_left_RDF + t_m.
Public point_m: baseline-center FRD; source_point_left_rdf_m: left optical RDF.
"""

from __future__ import annotations
import time
import hashlib
import json
from collections.abc import Mapping
from Workstation.workstation_core.immutable_json import freeze_json, thaw_json
from Workstation.measurement.geometry_resolver import resolve_measurement_attempt
from dataclasses import dataclass
from Workstation.workstation_core.measurement_methods import (
    MEASUREMENT_METHOD_IDS,
    MEASUREMENT_METHOD_MISSING_INSTANCE_REASONS,
    PIXHAWK_RTK_LIVE,
    latest_status_by_method,
    latest_status_by_solver,
)
from Workstation.workstation_core.method_evaluation import (
    FrozenMeasurementPairSnapshot,
    MethodEvaluationRequest,
    METHOD_EVALUATION_REQUEST_SCHEMA_V2,
)
from typing import Any, Callable
from Workstation.measurement import limits
from Workstation.measurement.ports import ValueInput
from Workstation.measurement.frozen_inputs import FrozenGeometryInputs, FrozenPairInputs
from Workstation.measurement.state import UNSET, read, MethodPlanningState


def _status_plan(statuses):
    """Keep v1 fanout unchanged; solver-aware batches retain every configuration."""
    statuses = tuple(statuses)
    solver_aware = any(row.solver_id for row in statuses)
    selected = latest_status_by_solver(statuses) if solver_aware else tuple(latest_status_by_method(statuses).values())
    rows = tuple((method, row) for method in MEASUREMENT_METHOD_IDS
                 for row in (tuple(item for item in selected if item.method_id == method) or (None,)))
    return rows, solver_aware


def _status_evidence_key(method_id, status, solver_aware):
    return f"{method_id}/{status.solver_config_id or status.instance_id}" if solver_aware and status else method_id


def _selected_solver_evidence(context, status_rows, evidence):
    if context is None or not context.selected_instance_id:
        return
    matches = tuple(status for method, status in status_rows if status is not None
                    and method == context.selected_method_id and status.instance_id == context.selected_instance_id)
    if len(matches) == 1:
        evidence["_selected"] = matches[0].to_mapping()


def _solver_request_fields(method_id, status, snapshot, solver_aware):
    if not solver_aware:
        return {}
    solver_id = status.solver_id if status and status.solver_id else "legacy_unspecified"
    config_id = status.solver_config_id if status and status.solver_config_id else "legacy:" + hashlib.sha256(
        json.dumps([method_id, status.instance_id if status else "missing"], separators=(",", ":")).encode()
    ).hexdigest()
    pose_id = status.pose_solution_id if status else ""
    identity = [snapshot.measurement_id, snapshot.pair_id, snapshot.pair_sequence,
                snapshot.canonical_sha256(), method_id, solver_id, config_id,
                status.instance_id if status else "", pose_id]
    run_id = "evaluation:" + hashlib.sha256(json.dumps(identity, separators=(",", ":")).encode()).hexdigest()
    return dict(schema=METHOD_EVALUATION_REQUEST_SCHEMA_V2, solver_id=solver_id,
        solver_config_id=config_id, solver_run_id=run_id,
        observation_set_id=snapshot.canonical_sha256(), pose_solution_id=pose_id,
        batch_id=status.batch_id if status else "")


def _blocked_solver_request(method_id, status, snapshot, enqueued_ns, reasons):
    return MethodEvaluationRequest(
        measurement_id=snapshot.measurement_id, pair_id=snapshot.pair_id,
        pair_sequence=snapshot.pair_sequence, snapshot_sha256=snapshot.canonical_sha256(),
        request_generation=snapshot.pair_sequence, method_id=method_id,
        method_instance_id=status.instance_id if status else "",
        snapshot_payload=snapshot.canonical_payload(), blocked_reasons=tuple(reasons),
        enqueued_monotonic_ns=enqueued_ns,
        **_solver_request_fields(method_id, status, snapshot, True),
    )


@dataclass(frozen=True)
class MethodPlanningInputs:
    pass


@dataclass(frozen=True)
class MethodPlanningActions:
    _freeze_measurement_pair_inputs: Callable[..., Any]
    _measurement_method_statuses: Callable[..., Any]
    _build_measurement_attempt: Callable[..., Any]


class MethodPlanningService:
    """Canonical method fanout using a shared immutable pair snapshot."""

    def __init__(
        self,
        *,
        state: MethodPlanningState,
        inputs: MethodPlanningInputs,
        actions: MethodPlanningActions,
    ) -> None:
        self.state = state
        self.inputs = inputs
        self.actions = actions

    def _plan_method_evaluations(self, pair: object) -> tuple[
        tuple[MethodEvaluationRequest, ...],
        dict[str, str],
        dict[str, dict[str, object]],
        FrozenMeasurementPairSnapshot,
    ]:
        """Requests for the ready methods only, plus why the others were not attempted."""
        frozen = self.actions._freeze_measurement_pair_inputs(pair)
        if isinstance(frozen, FrozenPairInputs):
            return plan_frozen_pair(
                frozen, enqueued_monotonic_ns=time.monotonic_ns()
            ).legacy_values()
        snapshot = frozen.get("snapshot")
        if not isinstance(snapshot, FrozenMeasurementPairSnapshot):
            raise TypeError("frozen Measurement snapshot unavailable")
        geometry_inputs = frozen.get("geometry_inputs")
        status_rows, solver_aware = _status_plan(
            geometry_inputs.statuses
            if isinstance(geometry_inputs, FrozenGeometryInputs)
            else self.actions._measurement_method_statuses()
        )
        requests: list[MethodEvaluationRequest] = []
        not_attempted: dict[str, str] = {}
        evidence: dict[str, dict[str, object]] = {}
        enqueued_ns = time.monotonic_ns()
        snapshot_sha256 = snapshot.canonical_sha256()
        snapshot_payload = snapshot.canonical_payload()
        for method_id, status in status_rows:
            evidence_key = _status_evidence_key(method_id, status, solver_aware)
            if status is None:
                not_attempted[method_id] = MEASUREMENT_METHOD_MISSING_INSTANCE_REASONS[
                    method_id
                ]
                if solver_aware:
                    requests.append(_blocked_solver_request(method_id, status, snapshot, enqueued_ns,
                        (not_attempted[method_id],)))
                continue
            try:
                evidence[evidence_key] = dict(status.to_mapping())
            except Exception:
                evidence[evidence_key] = {"instance_id": status.instance_id}
            if not status.ready:
                not_attempted[evidence_key] = "; ".join(status.reasons) or "not ready"
                if solver_aware:
                    requests.append(_blocked_solver_request(method_id, status, snapshot, enqueued_ns,
                        (not_attempted[evidence_key],)))
                continue
            try:
                attempt = self.actions._build_measurement_attempt(
                    pair, method_status=status, frozen_inputs=frozen, use_cache=False
                )
                attempt_payload = attempt.canonical_payload()
            except (
                AttributeError,
                KeyError,
                RuntimeError,
                TypeError,
                ValueError,
            ) as exc:
                not_attempted[evidence_key] = f"frozen method input error: {exc}"
                if solver_aware:
                    requests.append(_blocked_solver_request(method_id, status, snapshot, enqueued_ns,
                        (not_attempted[evidence_key],)))
                continue
            uses_live_gnss = (
                method_id == PIXHAWK_RTK_LIVE
                or "live_gnss" in dict(status.component_sources).values()
            )
            reused_inputs = snapshot.reused_inputs if uses_live_gnss else ()
            requests.append(
                MethodEvaluationRequest(
                    **_solver_request_fields(method_id, status, snapshot, solver_aware),
                    measurement_id=snapshot.measurement_id,
                    pair_id=snapshot.pair_id,
                    pair_sequence=snapshot.pair_sequence,
                    snapshot_sha256=snapshot_sha256,
                    request_generation=snapshot.pair_sequence,
                    method_id=method_id,
                    method_instance_id=status.instance_id,
                    snapshot_payload=snapshot_payload,
                    attempt_payload=attempt_payload,
                    reused_inputs=reused_inputs,
                    enqueued_monotonic_ns=enqueued_ns,
                )
            )
        if solver_aware and isinstance(geometry_inputs, FrozenGeometryInputs):
            _selected_solver_evidence(geometry_inputs, status_rows, evidence)
        return (tuple(requests), not_attempted, evidence, snapshot)

    def _method_evaluation_requests_for_pair(
        self, pair: object
    ) -> tuple[MethodEvaluationRequest, ...]:
        return self._plan_method_evaluations(pair)[0]


@dataclass(frozen=True)
class MethodEvaluationPlan:
    """Owned fanout plan; detached exports cannot rewrite method evidence."""

    requests: tuple[MethodEvaluationRequest, ...]
    not_attempted: Mapping[str, object]
    evidence: Mapping[str, object]
    snapshot: FrozenMeasurementPairSnapshot

    def __post_init__(self) -> None:
        object.__setattr__(self, "requests", tuple(self.requests))
        object.__setattr__(self, "not_attempted", freeze_json(self.not_attempted))
        object.__setattr__(self, "evidence", freeze_json(self.evidence))

    def legacy_values(self) -> tuple:
        return (
            self.requests,
            thaw_json(self.not_attempted),
            thaw_json(self.evidence),
            self.snapshot,
        )


def plan_frozen_pair(
    frozen: FrozenPairInputs, *, enqueued_monotonic_ns: int
) -> MethodEvaluationPlan:
    """Pure canonical fanout; all readiness/config/pose evidence was captured.

    There are no port reads here. A missing method/calibration is a recorded
    not-attempted reason, and source payload/hash ownership stays immutable.
    """
    context = frozen.geometry_inputs
    if context is None:
        raise ValueError("pair has no frozen geometry inputs")
    snapshot = frozen.snapshot
    status_rows, solver_aware = _status_plan(context.statuses)
    requests: list[MethodEvaluationRequest] = []
    not_attempted: dict[str, str] = {}
    evidence: dict[str, object] = {}
    for method_id, status in status_rows:
        evidence_key = _status_evidence_key(method_id, status, solver_aware)
        if status is None:
            not_attempted[method_id] = MEASUREMENT_METHOD_MISSING_INSTANCE_REASONS[
                method_id
            ]
            if solver_aware:
                requests.append(_blocked_solver_request(method_id, status, snapshot, enqueued_monotonic_ns,
                    (not_attempted[method_id],)))
            continue
        evidence[evidence_key] = status.to_mapping()
        if not status.ready:
            not_attempted[evidence_key] = "; ".join(status.reasons) or "not ready"
            if solver_aware:
                requests.append(_blocked_solver_request(method_id, status, snapshot, enqueued_monotonic_ns,
                    (not_attempted[evidence_key],)))
            continue
        try:
            attempt = resolve_measurement_attempt(frozen, status, context)
        except (AttributeError, KeyError, RuntimeError, TypeError, ValueError) as exc:
            not_attempted[evidence_key] = f"frozen method input error: {exc}"
            if solver_aware:
                requests.append(_blocked_solver_request(method_id, status, snapshot, enqueued_monotonic_ns,
                    (not_attempted[evidence_key],)))
            continue
        live_gnss = (
            method_id == PIXHAWK_RTK_LIVE
            or "live_gnss" in dict(status.component_sources).values()
        )
        requests.append(
            MethodEvaluationRequest(
                **_solver_request_fields(method_id, status, snapshot, solver_aware),
                measurement_id=snapshot.measurement_id,
                pair_id=snapshot.pair_id,
                pair_sequence=snapshot.pair_sequence,
                snapshot_sha256=snapshot.canonical_sha256(),
                request_generation=snapshot.pair_sequence,
                method_id=method_id,
                method_instance_id=status.instance_id,
                snapshot_payload=snapshot.canonical_payload(),
                attempt_payload=attempt.canonical_payload(),
                reused_inputs=snapshot.reused_inputs if live_gnss else (),
                enqueued_monotonic_ns=enqueued_monotonic_ns,
            )
        )
    if solver_aware:
        _selected_solver_evidence(context, status_rows, evidence)
    return MethodEvaluationPlan(tuple(requests), not_attempted, evidence, snapshot)
