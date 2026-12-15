#!/usr/bin/env python3
"""Follow one v1.1 time-reference flight through PX4 SITL offboard control.

This is a campaign component, not a 39-run launcher or a completed capture.
It requires a separately running Gazebo/PX4/ROS stack and an attempt directory.
The caller must start lossless raw recording before invoking this controller.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import signal
import sys
import threading
import time
from collections import deque
from pathlib import Path

from pymavlink import mavutil


SIM_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SIM_ROOT))
sys.path.insert(0, str(SIM_ROOT / "scripts"))

from px4_auto_mission import (
    GcsHeartbeat, arm, now_ms, request_land, set_mode,
    wait_heartbeat, wait_landed,
)

from campaigns.stereo_v1_1.campaign_setpoints import (
    send_position_velocity_yaw, send_position_yaw,
)
from campaigns.stereo_v1_1.entry_liftoff import VerticalLiftoffGate
from campaigns.stereo_v1_1.descent_limit_readback import read_descent_parameter, compare_descent_limit
from campaigns.stereo_v1_1.descent_limit_override import apply_descent_limit, validated_descent_limit
from campaigns.stereo_v1_1.collection_contract import load_collection_contract, validate_collection_contract
from campaigns.stereo_v1_1.offboard_arming import arm_with_offboard_stream
from campaigns.stereo_v1_1.flight_gates import (
    OriginObservation, SettleSample, fit_observed_origin, science_start_ready,
)
from campaigns.stereo_v1_1.timing_diagnostics import BufferedTimingDiagnostics, timed_stage
from campaigns.stereo_v1_1.science_dispatch import ScienceDispatcher
from campaigns.stereo_v1_1.simulation_stepper import (
    SimulationStepper, check_step_barrier, wait_clock_evidence, PauseAdmissionRecovery,
)
from campaigns.stereo_v1_1.setpoint_cadence import summarize_setpoint_cadence
from campaigns.stereo_v1_1.ros_observation_bridge import RosObservationBridge
from campaigns.stereo_v1_1.runtime_observation import FlightSnapshot, ObservationCache
from campaigns.stereo_v1_1.trajectory_contract import (
    LocalNed, LocalNedVelocity, WorldEnu, PreparedReference,
    heading_clockwise_from_north_to_px4_yaw_rad, interpolate_reference,
    world_position_to_px4_local_ned, world_velocity_to_px4_local_ned,
)


STOP_REQUESTED = threading.Event()


def _stop_signal(_signum, _frame):
    STOP_REQUESTED.set()


def _check_stop():
    if STOP_REQUESTED.is_set():
        raise KeyboardInterrupt("flight controller was interrupted")


def _heading_error_deg(actual_rad: float, target_rad: float) -> float:
    delta = math.atan2(math.sin(actual_rad - target_rad), math.cos(actual_rad - target_rad))
    return abs(math.degrees(delta))


def _quaternion_yaw_deg_xyzw(values) -> float:
    x, y, z, w = (float(value) for value in values)
    return math.degrees(math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)))


def _angle_error_deg(actual_deg: float, expected_deg: float) -> float:
    delta = math.radians(actual_deg - expected_deg)
    return abs(math.degrees(math.atan2(math.sin(delta), math.cos(delta))))


def bounded_approach_target(actual: LocalNed, goal: LocalNed, max_lead_m: float = 5.0) -> LocalNed:
    """Keep the PX4 position setpoint within max_lead_m of current local pose."""
    if not math.isfinite(max_lead_m) or max_lead_m <= 0:
        raise ValueError("max_lead_m must be positive and finite")
    delta = tuple(goal_value - actual_value for goal_value, actual_value in zip(goal.as_xyz(), actual.as_xyz()))
    distance = math.sqrt(sum(value * value for value in delta))
    if distance <= max_lead_m:
        return goal
    scale = max_lead_m / distance
    return LocalNed(*(actual.as_xyz()[axis] + scale * delta[axis] for axis in range(3)))


class AttemptLog:
    def __init__(self, attempt_dir: Path, run_id: str, attempt_id: str) -> None:
        self.run_id = run_id
        self.attempt_id = attempt_id
        self.events = (attempt_dir / "events.jsonl").open("x", encoding="utf-8")
        self.states = (attempt_dir / "flight_state.jsonl").open("x", encoding="utf-8")
        self.result_path = attempt_dir / "controller_result.json"
        self.coordinate_check_path = attempt_dir / "coordinate_frame_check.json"
        self.send_timing = (attempt_dir / "science_setpoint_timing.jsonl").open("x", encoding="utf-8")
        self.send_rows = []
        self.required_hz = 50.0
        self.science_start_ns = None
        self.science_end_ns = None
        self.descent_readback_path = attempt_dir / "descent_limit_readback.json"
        self.descent_readback_summary = None
        self.descent_application_summary = None

    def event(self, name: str, snapshot: FlightSnapshot | None = None, **details) -> None:
        row = {
            "run_id": self.run_id, "attempt_id": self.attempt_id,
            "event": name, "utc_ns": time.time_ns(),
            "simulation_epoch": None if snapshot is None else snapshot.simulation_epoch,
            "simulation_timestamp_ns": None if snapshot is None else snapshot.simulation_time_ns,
            "details": details,
        }
        self.events.write(json.dumps(row, allow_nan=False, sort_keys=True) + "\n")
        self.events.flush()

    def state(
        self, phase: str, snapshot: FlightSnapshot,
        target_position: LocalNed | None,
        target_velocity: LocalNedVelocity | None,
        origin: WorldEnu | None,
        reference: dict | None = None,
    ) -> None:
        row = {
            "run_id": self.run_id, "attempt_id": self.attempt_id,
            "phase": phase, "simulation_epoch": snapshot.simulation_epoch,
            "simulation_timestamp_ns": snapshot.simulation_time_ns,
            "gt_timestamp_ns": snapshot.gt_stamp_ns,
            "gt_reference_position_world_enu_m": snapshot.gt_world_enu_m.as_xyz(),
            "px4_local_position_ned_m": snapshot.px4_local_ned_m.as_xyz(),
            "px4_local_velocity_ned_mps": snapshot.px4_velocity_ned_mps.as_xyz(),
            "px4_heading_rad": snapshot.px4_heading_rad,
            "px4_timestamp_us": snapshot.px4_timestamp_us,
            "px4_xy_reset_counter": snapshot.xy_reset_counter,
            "px4_z_reset_counter": snapshot.z_reset_counter,
            "origin_world_enu_m": None if origin is None else origin.as_xyz(),
            "setpoint_position_local_ned_m": None if target_position is None else target_position.as_xyz(),
            "setpoint_velocity_local_ned_mps": None if target_velocity is None else target_velocity.as_xyz(),
            "reference_position_world_enu_m": None if reference is None else reference["position_world_enu_m"],
            "reference_velocity_world_enu_mps": None if reference is None else reference["velocity_world_enu_mps"],
        }
        self.states.write(json.dumps(row, allow_nan=False, sort_keys=True) + "\n")

    def science_send(self, snapshot: FlightSnapshot | None, *, reference_update=True,
                     clock_receive_monotonic_ns=None) -> None:
        row = {
            "host_monotonic_ns": time.monotonic_ns(),
            "simulation_timestamp_ns": None if snapshot is None else snapshot.simulation_time_ns,
            "simulation_epoch": None if snapshot is None else snapshot.simulation_epoch,
        }
        row["reference_update"] = reference_update
        row["clock_receive_monotonic_ns"] = clock_receive_monotonic_ns
        row["clock_receive_to_send_age_ns"] = (
            None if clock_receive_monotonic_ns is None else
            row["host_monotonic_ns"] - clock_receive_monotonic_ns)
        self.send_rows.append(row)
        self.send_timing.write(json.dumps(row, allow_nan=False) + "\n")

    def finish(self, status: str, **details) -> None:
        details["descent_limit_readback"] = self.descent_readback_summary
        details["descent_limit_application"] = self.descent_application_summary
        self.send_timing.flush()
        os.fsync(self.send_timing.fileno())
        self.send_timing.close()
        details["science_setpoint_cadence"] = summarize_setpoint_cadence(
            self.send_rows, self.required_hz, self.science_start_ns, self.science_end_ns)
        self.events.flush()
        self.states.flush()
        os.fsync(self.events.fileno())
        os.fsync(self.states.fileno())
        self.events.close()
        self.states.close()
        with self.result_path.open("x", encoding="utf-8") as handle:
            json.dump({
                "run_id": self.run_id, "attempt_id": self.attempt_id,
                "controller_status": status, "utc_ns": time.time_ns(), **details,
            }, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())

    def record_descent_limit(self, report: dict) -> None:
        payload = {"run_id": self.run_id, "attempt_id": self.attempt_id, **report}
        with self.descent_readback_path.open("x", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        self.descent_readback_summary = {
            "path": self.descent_readback_path.name,
            "sha256": hashlib.sha256(self.descent_readback_path.read_bytes()).hexdigest(),
            "readback_status": report["readback"]["status"],
            "comparison_status": report["comparison_status"],
            "required_peak_down_mps": report["required_peak_down_mps"],
            "observed_limit_mps": report["readback"]["value_mps"],
        }
        self.event("descent_limit_comparison", **self.descent_readback_summary)

    def coordinate_frame_check(self, **details) -> None:
        if self.coordinate_check_path.exists():
            raise FileExistsError("coordinate frame check was already written")
        with self.coordinate_check_path.open("x", encoding="utf-8") as handle:
            json.dump({"status": "PASS", "schema_version": "coordinate_frame_check_v1",
                       "method": "runtime origin fit plus independent world/local science-start gates",
                       **details}, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())

    def record_descent_application(self, report: dict) -> None:
        path = self.result_path.parent / "descent_limit_application.json"
        with path.open("x", encoding="utf-8") as handle:
            json.dump({"run_id": self.run_id, "attempt_id": self.attempt_id, **report},
                      handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        self.descent_application_summary = {
            "path": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "requested_limit_mps": report["requested_limit_mps"],
            "confirmation_status": report["confirmation_status"],
            "parameter_write_performed": report["parameter_write_performed"],
        }


def _snapshot(bridge: RosObservationBridge, cache: ObservationCache) -> FlightSnapshot | None:
    if bridge.last_error:
        raise RuntimeError(f"ROS observation failed: {bridge.last_error}")
    return cache.snapshot(time.monotonic_ns())


def _collect_origin(bridge, cache, log, frame_gate: dict | None = None,
                    vehicle: dict | None = None) -> tuple[WorldEnu, FlightSnapshot, dict]:
    frame_gate = frame_gate or {}
    vehicle = vehicle or {}
    timeout_s = float(frame_gate.get("origin_timeout_s", 30.0))
    min_samples = int(frame_gate.get("origin_min_samples", 20))
    max_speed = float(frame_gate.get("origin_max_speed_mps", 0.3))
    max_skew_ns = int(float(frame_gate.get("origin_max_receive_skew_s", 0.1)) * 1_000_000_000)
    max_residual = float(frame_gate.get("origin_max_residual_m", 0.5))
    deadline = time.monotonic() + timeout_s
    observations: list[OriginObservation] = []
    last_identity = None
    final = None
    while time.monotonic() < deadline:
        _check_stop()
        snap = _snapshot(bridge, cache)
        if snap is not None:
            identity = (snap.gt_receive_monotonic_ns, snap.px4_receive_monotonic_ns)
            if identity != last_identity and snap.speed_mps < max_speed:
                observations.append(OriginObservation(
                    snap.gt_world_enu_m, snap.px4_local_ned_m,
                    snap.gt_receive_monotonic_ns, snap.px4_receive_monotonic_ns,
                    snap.simulation_epoch, snap.xy_reset_counter, snap.z_reset_counter,
                ))
                last_identity, final = identity, snap
                # Keep only one reset generation. A fresh sampler will retry.
                if len(observations) >= min_samples:
                    try:
                        origin = fit_observed_origin(
                            observations[-min_samples:], min_samples=min_samples,
                            max_receive_skew_ns=max_skew_ns, max_residual_m=max_residual,
                        )
                    except ValueError:
                        observations.clear()
                    else:
                        log.event("px4_local_origin_observed", snap,
                                  origin_world_enu_m=origin.as_xyz(), sample_count=min_samples,
                                  max_receive_skew_s=max_skew_ns / 1_000_000_000,
                                  max_residual_m=max_residual)
                        requested = bool(vehicle.get("verify_spawn_yaw", 0))
                        if requested:
                            actual_yaw = _quaternion_yaw_deg_xyzw(
                                snap.gt_orientation_world_from_reference_xyzw
                            )
                            expected_yaw = float(vehicle["spawn_yaw_deg"])
                            yaw_error = _angle_error_deg(actual_yaw, expected_yaw)
                            spawn_check = {
                                "status": "PASS" if yaw_error <= 2.0 else "FAIL",
                                "requested": True,
                                "simulator_spawn_yaw_deg": expected_yaw,
                                "observed_world_enu_yaw_deg": actual_yaw,
                                "absolute_error_deg": yaw_error,
                                "tolerance_deg": 2.0,
                            }
                            log.event("vehicle_spawn_yaw_checked", snap, **spawn_check)
                            if spawn_check["status"] != "PASS":
                                raise RuntimeError(
                                    f"Gazebo spawn yaw differs from the observed world ENU yaw by {yaw_error:.3f} degrees"
                                )
                        else:
                            spawn_check = {"status": "NOT_REQUESTED", "requested": False}
                        return origin, snap, spawn_check
        time.sleep(0.05)
    raise RuntimeError(
        f"could not observe a stable PX4 local origin within {timeout_s:g} seconds"
    )


def _tick_sleep(next_wall_s: float) -> float:
    remaining = next_wall_s - time.monotonic()
    if remaining > 0:
        time.sleep(remaining)
    return next_wall_s


def _vertical_liftoff(master, bridge, cache, log, launch, origin, yaw,
                      boot_time, period, lead_m, entry_deadline):
    gate = VerticalLiftoffGate(launch)
    deadline = min(entry_deadline, time.monotonic() + 60.0)
    last_fresh_wall = time.monotonic()
    next_tick = time.monotonic()
    target = gate.target(launch.px4_local_ned_m, lead_m)
    log.event("vertical_liftoff_started", launch,
              launch_position_local_ned_m=launch.px4_local_ned_m.as_xyz(),
              launch_position_world_enu_m=launch.gt_world_enu_m.as_xyz(),
              target_rise_m=10.0, position_tolerance_m=0.5,
              horizontal_drift_limit_m=1.0, speed_limit_mps=1.0,
              stable_duration_s=1.0, maximum_sample_gap_s=0.2, timeout_s=60.0)
    while time.monotonic() < deadline:
        _check_stop()
        snap = _snapshot(bridge, cache)
        if snap is None:
            if time.monotonic() - last_fresh_wall > 1.0:
                raise RuntimeError("vertical liftoff telemetry became stale")
        else:
            last_fresh_wall = time.monotonic()
            ready = gate.observe(snap)
            target = gate.target(snap.px4_local_ned_m, lead_m)
            send_position_yaw(master, now_ms(boot_time), target, yaw)
            log.state("entry_vertical", snap, target, None, origin)
            if ready:
                log.event("vertical_liftoff_complete", snap,
                          measured_local_rise_m=launch.px4_local_ned_m.down_m-snap.px4_local_ned_m.down_m,
                          measured_world_rise_m=snap.gt_world_enu_m.up_m-launch.gt_world_enu_m.up_m)
                return snap, target
            next_tick = _tick_sleep(next_tick + period)
            continue
        send_position_yaw(master, now_ms(boot_time), target, yaw)
        next_tick = _tick_sleep(next_tick + period)
    raise RuntimeError("vertical liftoff did not reach verified launch clearance within entry timeout")


def _fly(args, samples, log: AttemptLog, run_config: dict | None = None) -> dict:
    run_config = run_config or {}
    collection_contract = validate_collection_contract(getattr(args, "collection_contract", None))
    if collection_contract is not None and getattr(args, "descent_limit_mps", None) is not None:
        raise ValueError("raw collection applies parameters before capture; controller readback is read-only")
    frame_gate = run_config.get("FrameGate", {})
    entry = run_config.get("Entry", {})
    motion = run_config.get("Motion", {})
    vehicle = run_config.get("Vehicle", {})
    args.setpoint_hz = float(motion.get("setpoint_hz", args.setpoint_hz))
    log.required_hz = args.setpoint_hz
    args.entry_timeout_s = float(entry.get("entry_timeout_s", args.entry_timeout_s))
    args.entry_lead_m = float(entry.get("entry_lead_m", args.entry_lead_m))
    args.land_timeout_s = float(entry.get("landing_timeout_s", args.land_timeout_s))
    prepared_reference = (PreparedReference(samples)
                          if getattr(args, "protocol_version", "1.1") == "1.2" else None)
    cache = ObservationCache()
    diagnostic_sink = getattr(log, "timing_diagnostics", None)
    bridge = (RosObservationBridge(cache, diagnostic_sink=diagnostic_sink)
              if diagnostic_sink is not None else RosObservationBridge(cache))
    def received_clock_evidence():
        if bridge.last_error:
            raise RuntimeError(f"simulation step control: observation failed: {bridge.last_error}")
        return cache.clock_observation(time.monotonic_ns())

    master = None
    heartbeat = None
    dispatcher = None
    stepper = None
    offboard_attempted = False
    science_started = False
    last_snapshot = None
    origin = None
    period = 1.0 / args.setpoint_hz
    boot_time = time.monotonic()
    try:
        master = mavutil.mavlink_connection(args.connect, autoreconnect=True)
        wait_heartbeat(master, args.heartbeat_timeout_s)
        heartbeat = GcsHeartbeat(master)
        heartbeat.start()
        # Observe before any mode/arm command. The comparison records an
        # infeasible reference explicitly without changing the scientific protocol.
        descent_readback = read_descent_parameter(master, emit=log.event, check_stop=_check_stop)
        application = None
        requested_limit = getattr(args, "descent_limit_mps", None)
        if requested_limit is not None and descent_readback["status"] != "CANCELLED":
            application = apply_descent_limit(master, requested_limit, descent_readback,
                                              emit=log.event, check_stop=_check_stop)
            log.record_descent_application(application)
            descent_readback = application["confirmed_readback"] or {
                "status": ("CANCELLED" if application["confirmation_status"] == "CANCELLED"
                           else "UNVERIFIED_AFTER_APPLICATION"),
                "value_mps": None, "failure_reason": application.get("failure_reason"),
                "parameter_write_performed": False,
            }
        comparison = compare_descent_limit(samples, descent_readback)
        if application is not None:
            comparison.update(requested_limit_mps=application["requested_limit_mps"],
                              parameter_write_performed=application["parameter_write_performed"],
                              application_status=application["confirmation_status"],
                              policy="explicit requested override; exact readback confirmation required before flight")
        if collection_contract is not None:
            expected = collection_contract["required_descent_limit_mps"]
            comparison.update(
                required_limit_mps=expected,
                required_limit_confirmed=(descent_readback.get("status") == "READ"
                                          and descent_readback.get("value_mps") == expected),
                policy="raw collection: independent exact readback required before mode or arm; no controller parameter write")
        log.record_descent_limit(comparison)
        if descent_readback["status"] == "CANCELLED":
            raise KeyboardInterrupt("descent-limit readback was cancelled")
        if application is not None:
            if application["confirmation_status"] == "CANCELLED":
                raise KeyboardInterrupt("descent-limit application was cancelled")
            if application["confirmation_status"] not in ("CONFIRMED", "ALREADY_SET"):
                raise RuntimeError("requested development descent limit was not confirmed; flight not started")
        if collection_contract is not None and not comparison["required_limit_confirmed"]:
            raise RuntimeError("required collection descent limit 2.0 m/s was not independently confirmed; flight not started")
        origin, last_snapshot, spawn_yaw_check = _collect_origin(
            bridge, cache, log, frame_gate, vehicle,
        )
        if args.preflight_only:
            log.event("controller_preflight_complete", last_snapshot,
                      origin_world_enu_m=origin.as_xyz())
            return {"controller_status": "preflight_complete",
                    "origin_world_enu_m": origin.as_xyz()}
        if getattr(args, "protocol_version", "1.1") == "1.2":
            # Warm transport discovery and validate imports before arming. The
            # world remains continuous until the verified science-start gate.
            stepper = SimulationStepper(args.world_name)
            baseline = cache.clock_observation(time.monotonic_ns())
            stepper.warmup_continuous()
            warmed = wait_clock_evidence(
                received_clock_evidence,
                last_snapshot.simulation_epoch,
                (last_snapshot.xy_reset_counter, last_snapshot.z_reset_counter),
                baseline_ns=baseline['source_timestamp_ns'], quiescent=False,
                check_stop=_check_stop)
            log.event("simulation_step_service_warmed", last_snapshot, clock_evidence=warmed)
        first = samples[0]
        start_world = WorldEnu.from_reference_xyz(first["position_world_enu_m"])
        goal = world_position_to_px4_local_ned(start_world, origin)
        yaw = heading_clockwise_from_north_to_px4_yaw_rad(first["heading_deg_clockwise_from_north"])
        hold_at = last_snapshot.px4_local_ned_m

        # PX4 requires streamed offboard setpoints before mode and arm.
        for phase in ("prestream", "mode_confirm"):
            end = time.monotonic() + 2.0
            while time.monotonic() < end:
                _check_stop()
                send_position_yaw(master, now_ms(boot_time), hold_at, yaw)
                time.sleep(period)
            if phase == "prestream":
                set_mode(master, "OFFBOARD")
                offboard_attempted = True
        if getattr(args, "protocol_version", "1.1") == "1.2":
            arm_with_offboard_stream(
                master, lambda: send_position_yaw(master, now_ms(boot_time), hold_at, yaw),
                lambda name, **details: log.event(name, last_snapshot, **details),
                _check_stop, hz=50.0)
        else:
            arm(master)
        log.event("entry_started", last_snapshot, target_position_world_enu_m=start_world.as_xyz())

        entry_deadline = time.monotonic() + args.entry_timeout_s
        if getattr(args, "protocol_version", "1.1") == "1.2":
            # Re-observe launch after arming/prestream; never use an old ground
            # snapshot as evidence of clearance or a new local-frame generation.
            launch = _snapshot(bridge, cache)
            if launch is None:
                raise RuntimeError("fresh launch telemetry unavailable for vertical liftoff")
            if (launch.simulation_epoch != last_snapshot.simulation_epoch or
                    (launch.xy_reset_counter, launch.z_reset_counter) !=
                    (last_snapshot.xy_reset_counter, last_snapshot.z_reset_counter)):
                raise RuntimeError("coordinate generation changed before vertical liftoff")
            last_snapshot, hold_at = _vertical_liftoff(
                master, bridge, cache, log, launch, origin, yaw,
                boot_time, period, args.entry_lead_m, entry_deadline)
        settle_deadline = None
        pause_recovery = PauseAdmissionRecovery()
        settle_duration_s = float(entry.get("science_start_stable_s", 5.0))
        stable_samples: deque[SettleSample] = deque(
            maxlen=max(500, int(args.setpoint_hz * (settle_duration_s + 5.0)))
        )
        last_reset = (last_snapshot.xy_reset_counter, last_snapshot.z_reset_counter)
        epoch = last_snapshot.simulation_epoch
        last_fresh_wall = time.monotonic()
        next_tick = time.monotonic()
        while time.monotonic() < entry_deadline:
            _check_stop()
            snap = _snapshot(bridge, cache)
            if snap is None:
                if time.monotonic() - last_fresh_wall > 1.0:
                    raise RuntimeError("entry telemetry became stale")
                send_position_yaw(master, now_ms(boot_time), hold_at, yaw)
                next_tick = _tick_sleep(next_tick + period)
                continue
            last_fresh_wall, last_snapshot = time.monotonic(), snap
            if snap.simulation_epoch != epoch:
                raise RuntimeError("simulation clock reset during entry")
            reset = (snap.xy_reset_counter, snap.z_reset_counter)
            if reset != last_reset:
                if pause_recovery.attempts:
                    raise RuntimeError("simulation step control: local frame reset during pause recovery")
                log.event("px4_local_reset_during_entry", snap, old=last_reset, new=reset)
                # Stop advancing and observe the new coordinate origin while hovering.
                hold_at = snap.px4_local_ned_m
                for _ in range(int(args.setpoint_hz * 2)):
                    _check_stop()
                    send_position_yaw(master, now_ms(boot_time), hold_at, yaw)
                    time.sleep(period)
                origin, last_snapshot, spawn_yaw_check = _collect_origin(
                    bridge, cache, log, frame_gate, vehicle,
                )
                goal = world_position_to_px4_local_ned(start_world, origin)
                last_reset = (last_snapshot.xy_reset_counter, last_snapshot.z_reset_counter)
                stable_samples.clear()
                continue
            actual = snap.px4_local_ned_m
            target = bounded_approach_target(actual, goal, args.entry_lead_m)
            send_position_yaw(master, now_ms(boot_time), target, yaw)
            hold_at = target
            error_m = math.dist(actual.as_xyz(), goal.as_xyz())
            world_error_m = math.dist(snap.gt_world_enu_m.as_xyz(), start_world.as_xyz())
            heading_error = _heading_error_deg(snap.px4_heading_rad, yaw)
            if not stable_samples or snap.simulation_time_ns > stable_samples[-1].simulation_time_ns:
                stable_samples.append(SettleSample(
                    snap.simulation_time_ns, snap.speed_mps, error_m, heading_error,
                    snap.simulation_epoch, snap.xy_reset_counter, snap.z_reset_counter,
                    world_error_m,
                ))
            log.state("entry", snap, target, None, origin)
            start_window_m = float(entry.get("science_start_window_m", 1.0))
            readiness_timeout_s = float(entry.get("science_start_readiness_timeout_s", 120.0))
            if error_m < start_window_m and settle_deadline is None:
                settle_deadline = time.monotonic() + readiness_timeout_s
                log.event("settle_window_entered", snap, position_error_m=error_m,
                          start_window_m=start_window_m,
                          readiness_timeout_s=readiness_timeout_s)
            if settle_deadline is not None and time.monotonic() > settle_deadline:
                raise RuntimeError(
                    f"science readiness not achieved within {readiness_timeout_s:g} seconds"
                )
            if science_start_ready(
                list(stable_samples),
                duration_ns=round(float(entry.get("science_start_stable_s", 5.0)) * 1_000_000_000),
                max_sample_gap_ns=round(float(entry.get("science_start_max_gap_s", 0.2)) * 1_000_000_000),
                max_speed_mps=float(entry.get("science_start_speed_mps", 0.3)),
                max_position_error_m=float(entry.get("science_start_position_error_m", 0.5)),
                max_heading_error_deg=float(entry.get("science_start_heading_error_deg", 3.0)),
            ):
                if getattr(args, "protocol_version", "1.1") == "1.2":
                    if args.setpoint_hz != 50.0:
                        raise RuntimeError("simulation step control: v1.2 requires 50 Hz reference")
                    pause_recovery.begin()
                    stepper.pause()
                    log.event("simulation_step_pause_requested", snap, physics_dt_ns=4_000_000,
                              max_physics_steps=5, pause_attempt=pause_recovery.attempts)
                    clock_evidence = wait_clock_evidence(
                        received_clock_evidence, epoch, last_reset,
                        baseline_ns=snap.simulation_time_ns, quiescent=True,
                        keepalive=lambda: send_position_yaw(master, now_ms(boot_time), hold_at, yaw),
                        check_stop=_check_stop,
                        timeout_s=max(0.0, min(2.0, entry_deadline-time.monotonic(),
                            (settle_deadline-time.monotonic()) if settle_deadline is not None else 2.0)))
                    admission_details = {}
                    observed = cache.snapshot(time.monotonic_ns(), diagnostic_details=admission_details)
                    log.event("simulation_step_pause_admission", observed or snap,
                              pause_attempt=pause_recovery.attempts,
                              clock_evidence=clock_evidence, snapshot_admission=admission_details)
                    if observed is None:
                        pause_recovery.recover(stepper, stable_samples)
                        log.event("simulation_step_pause_recovery", snap,
                                  pause_attempt=pause_recovery.attempts,
                                  original_stability_required_s=settle_duration_s)
                        last_fresh_wall = time.monotonic()
                        next_tick = time.monotonic()
                        continue
                    if (observed.simulation_epoch != epoch or
                            (observed.xy_reset_counter, observed.z_reset_counter) != last_reset):
                        raise RuntimeError("simulation step control: frame changed at paused admission")
                    snap = last_snapshot = observed
                    if (math.dist(snap.px4_local_ned_m.as_xyz(), goal.as_xyz()) > float(entry.get("science_start_position_error_m", 0.5))
                            or math.dist(snap.gt_world_enu_m.as_xyz(), start_world.as_xyz()) > float(entry.get("science_start_position_error_m", 0.5))
                            or snap.speed_mps > float(entry.get("science_start_speed_mps", 0.3))
                            or _heading_error_deg(snap.px4_heading_rad, yaw) > float(entry.get("science_start_heading_error_deg", 3.0))):
                        raise RuntimeError("simulation step control: paused science-start bounds failed")
                    log.event("simulation_step_pause_confirmed", snap)
                world_error_m = math.dist(snap.gt_world_enu_m.as_xyz(), start_world.as_xyz())
                log.coordinate_frame_check(
                    run_id=log.run_id,
                    attempt_id=log.attempt_id,
                    simulation_epoch=snap.simulation_epoch,
                    observed_origin_world_enu_m=origin.as_xyz(),
                    reference_start_world_enu_m=start_world.as_xyz(),
                    observed_vehicle_world_enu_m=snap.gt_world_enu_m.as_xyz(),
                    expected_px4_local_ned_m=goal.as_xyz(),
                    observed_px4_local_ned_m=snap.px4_local_ned_m.as_xyz(),
                    local_start_position_error_m=math.dist(snap.px4_local_ned_m.as_xyz(), goal.as_xyz()),
                    world_start_position_error_m=world_error_m,
                    speed_mps=snap.speed_mps,
                    heading_error_deg=_heading_error_deg(snap.px4_heading_rad, yaw),
                    origin_xy_reset_counter=snap.xy_reset_counter,
                    origin_z_reset_counter=snap.z_reset_counter,
                    origin_observations_required=int(frame_gate.get("origin_min_samples", 20)),
                    same_simulation_epoch_required=bool(frame_gate.get("origin_same_epoch", 1)),
                    stable_reset_counters_required=bool(frame_gate.get("origin_stable_reset", 1)),
                    verify_enu_ned_axes_requested=bool(frame_gate.get("verify_enu_ned_axes", 1)),
                    vehicle_spawn_yaw_check=spawn_yaw_check,
                )
                log.event("science_start", snap, origin_world_enu_m=origin.as_xyz(),
                          world_position_error_m=world_error_m,
                          local_position_error_m=math.dist(snap.px4_local_ned_m.as_xyz(), goal.as_xyz()))
                science_started = True
                break
            next_tick = _tick_sleep(next_tick + period)
        else:
            raise RuntimeError("entry trajectory did not reach the science start")

        science_start_ns = last_snapshot.simulation_time_ns
        log.science_start_ns = science_start_ns
        duration_s = float(samples[-1]["t_science_s"])
        last_science_position = goal
        last_science_velocity = LocalNedVelocity(0.0, 0.0, 0.0)

        def send_science_update(snap, elapsed, clock_received_ns):
            nonlocal last_science_position, last_science_velocity
            with timed_stage(diagnostic_sink, "prepare_reference_and_ned", snap.simulation_time_ns):
                reference = (prepared_reference.sample(elapsed) if prepared_reference is not None
                             else interpolate_reference(samples, elapsed))
                world = WorldEnu.from_reference_xyz(reference["position_world_enu_m"])
                local = world_position_to_px4_local_ned(world, origin)
                velocity = world_velocity_to_px4_local_ned(reference["velocity_world_enu_mps"])
            with timed_stage(diagnostic_sink, "mavlink_send", snap.simulation_time_ns):
                send_position_velocity_yaw(master, now_ms(boot_time), local, velocity, yaw)
            with timed_stage(diagnostic_sink, "post_send_logging", snap.simulation_time_ns):
                log.science_send(snap, clock_receive_monotonic_ns=(
                    clock_received_ns if dispatcher.last_update_ns is not None else None))
                last_science_position, last_science_velocity = local, velocity
                log.state("science", snap, local, velocity, origin, reference)

        def send_science_keepalive():
            send_position_velocity_yaw(master, now_ms(boot_time), last_science_position,
                                       last_science_velocity, yaw)
            log.science_send(None, reference_update=False)

        dispatcher = ScienceDispatcher(last_snapshot, duration_s, args.setpoint_hz,
                                       send_science_update, send_science_keepalive,
                                       time.monotonic_ns(),
                                       diagnostic_sink=diagnostic_sink)
        # Register and seed under the callback lock so startup cannot reorder a
        # newer clock event ahead of the initial observed science snapshot.
        bridge.set_clock_handler(dispatcher.on_clock, initial_snapshot=last_snapshot)
        try:
            next_tick = time.monotonic()
            if stepper is not None:
                science_end_target_ns = science_start_ns + round(duration_s * 1e9)
                observed_ns = science_start_ns
                while observed_ns < science_end_target_ns:
                    _check_stop()
                    progress = dispatcher.progress_snapshot()
                    if not check_step_barrier(progress, observed_ns, science_end_target_ns):
                        raise RuntimeError("simulation step control: previous reference was not dispatched")
                    steps, target_ns = stepper.next_target(observed_ns, science_end_target_ns)
                    requested_wall_ns = time.monotonic_ns()
                    stepper.step(steps)
                    deadline = time.monotonic() + 2.0
                    while True:
                        _check_stop()
                        if bridge.last_error:
                            raise RuntimeError(f"simulation step control: observer failed: {bridge.last_error}")
                        progress = dispatcher.progress_snapshot()
                        if check_step_barrier(progress, target_ns, science_end_target_ns):
                            break
                        if time.monotonic() >= deadline:
                            raise RuntimeError("simulation step control: observed clock/reference barrier timeout")
                        try:
                            dispatcher.watchdog(time.monotonic_ns())
                        except RuntimeError as exc:
                            raise RuntimeError(f"simulation step control: {exc}") from exc
                        time.sleep(min(period, 0.002))
                    observed_ns = target_ns
                    log.event("simulation_step_completed", progress["snapshot"],
                              requested_physics_steps=steps, requested_target_ns=target_ns,
                              request_monotonic_ns=requested_wall_ns,
                              barrier_monotonic_ns=time.monotonic_ns())
            else:
                while not dispatcher.finished:
                    _check_stop()
                    if bridge.last_error:
                        raise RuntimeError(f"ROS observation failed: {bridge.last_error}")
                    dispatcher.watchdog(time.monotonic_ns())
                    next_tick = _tick_sleep(next_tick + period)
            last_snapshot = dispatcher.last_snapshot
        finally:
            bridge.set_clock_handler(None)
            last_snapshot = dispatcher.last_snapshot
            # Preserve the actual observed prefix on abort for emergency events
            # and QC; successful runs replace this with the nominal science end.
            log.science_end_ns = last_snapshot.simulation_time_ns

        final_world = WorldEnu.from_reference_xyz(samples[-1]["position_world_enu_m"])
        final_local = world_position_to_px4_local_ned(final_world, origin)
        send_position_yaw(master, now_ms(boot_time), final_local, yaw)
        log.science_end_ns = science_start_ns + round(duration_s * 1e9)
        log.event("science_end", last_snapshot, duration_reference_s=duration_s)
        if stepper is not None:
            stepper.resume()
            log.event("simulation_step_continuous_resumed", last_snapshot)
        hold_start_ns = last_snapshot.simulation_time_ns
        next_tick = time.monotonic()
        last_fresh_wall = time.monotonic()
        while True:
            _check_stop()
            snap = _snapshot(bridge, cache)
            if snap is None:
                if time.monotonic() - last_fresh_wall > 1.0:
                    raise RuntimeError("post-science telemetry became stale")
                send_position_yaw(master, now_ms(boot_time), final_local, yaw)
                next_tick = _tick_sleep(next_tick + period)
                continue
            last_fresh_wall = time.monotonic()
            last_snapshot = snap
            if snap.simulation_epoch != epoch:
                raise RuntimeError("simulation clock reset during post-science hold")
            postscience_hold_s = float(entry.get("postscience_hold_s", 5.0))
            if snap.simulation_time_ns - hold_start_ns >= round(postscience_hold_s * 1_000_000_000):
                break
            send_position_yaw(master, now_ms(boot_time), final_local, yaw)
            log.state("postscience_hold", snap, final_local, None, origin)
            next_tick = _tick_sleep(next_tick + period)
        log.event("postscience_hold_end", last_snapshot)
        request_land(master)
        log.event("landing_requested", last_snapshot)
        wait_landed(master, args.land_timeout_s)
        # The legacy helper may consume an old ON_GROUND packet. Retain its
        # teardown behavior, but never present that receipt as physical truth.
        last_snapshot = _snapshot(bridge, cache) or last_snapshot
        log.event("landing_status_received", last_snapshot,
                  physical_landing_verified=False,
                  source="legacy_mavlink_extended_sys_state_unverified")
        print("Legacy ON_GROUND signal received; physical landing is unverified.", flush=True)
        return {"controller_status": "science_completed", "science_duration_reference_s": duration_s,
                "physical_landing_verified": False}
    except BaseException:
        if stepper is not None:
            try:
                stepper.resume()
                log.event("simulation_step_error_resume", last_snapshot)
            except Exception as resume_error:
                log.event("simulation_step_resume_failed", last_snapshot, reason=str(resume_error))
        if offboard_attempted and master is not None:
            try:
                request_land(master)
                log.event("emergency_landing_requested", last_snapshot,
                          science_started=science_started)
            except Exception as exc:
                log.event("emergency_landing_request_failed", last_snapshot, reason=str(exc))
        raise
    finally:
        bridge.set_clock_handler(None)
        if stepper is not None and stepper.paused:
            try:
                stepper.resume()
            except Exception as resume_error:
                log.event("simulation_step_resume_failed_final", last_snapshot, reason=str(resume_error))
        if heartbeat is not None:
            heartbeat.stop()
        if master is not None:
            master.close()
        bridge.close()
        if diagnostic_sink is not None:
            diagnostic_sink({"component": "diagnostic_producers", "action": "stopped",
                             "bridge_error_count": bridge.diagnostic_error_count,
                             "observer_shutdown_verified": bridge.diagnostic_shutdown_complete,
                             "dispatcher_error_count": (0 if dispatcher is None else
                                                        dispatcher.diagnostic_error_count)})


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol-version", choices=("1.1", "1.2"), default="1.1")
    parser.add_argument("--world-name", default="stereo_ground_drone")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--attempt-id", required=True)
    parser.add_argument("--reference-json", type=Path, required=True)
    parser.add_argument("--run-config-json", type=Path,
                        help="workbook parameters frozen for this attempt")
    parser.add_argument("--attempt-dir", type=Path, required=True)
    parser.add_argument("--collection-contract-json", type=Path,
                        help="Frozen raw collection contract; require independent descent-limit readback")
    parser.add_argument("--connect", default="udpin:0.0.0.0:14540")
    parser.add_argument("--timing-diagnostics", action="store_true",
                        help="Buffer callback/dispatch evidence until shutdown (development diagnosis)")
    parser.add_argument("--descent-limit-mps", type=validated_descent_limit,
                        help="Explicit development override for MPC_Z_VEL_MAX_DN; require readback before flight")
    parser.add_argument("--preflight-only", action="store_true",
                        help="Observe PX4/Gazebo origin and exit without mode, arm or flight commands")
    parser.add_argument("--setpoint-hz", type=float, default=20.0)
    parser.add_argument("--heartbeat-timeout-s", type=float, default=30.0)
    parser.add_argument("--entry-timeout-s", type=float, default=300.0)
    parser.add_argument("--entry-lead-m", type=float, default=5.0)
    parser.add_argument("--land-timeout-s", type=float, default=90.0)
    args = parser.parse_args()
    args.collection_contract = load_collection_contract(args.collection_contract_json)
    if args.collection_contract is not None and args.descent_limit_mps is not None:
        parser.error("raw collection controller is read-only; parameters are applied before capture")
    if args.setpoint_hz < 10 or args.setpoint_hz > 100:
        parser.error("--setpoint-hz must be between 10 and 100")
    if args.entry_timeout_s <= 0 or args.entry_lead_m <= 0 or args.land_timeout_s <= 0:
        parser.error("timeouts and entry lead must be positive")
    reference = json.loads(args.reference_json.read_text(encoding="utf-8"))
    run_config = json.loads(args.run_config_json.read_text(encoding="utf-8")) if args.run_config_json else None
    samples = reference["samples"]
    if not samples or samples[0]["t_science_s"] != 0:
        parser.error("reference must start at science time zero")
    if args.attempt_dir.exists() is False:
        parser.error("attempt directory must already exist")
    logger = AttemptLog(args.attempt_dir, args.run_id, args.attempt_id)
    logger.timing_diagnostics = BufferedTimingDiagnostics() if args.timing_diagnostics else None
    if logger.timing_diagnostics is not None:
        logger.timing_diagnostics.start_gc_tracking()
    signal.signal(signal.SIGINT, _stop_signal)
    signal.signal(signal.SIGTERM, _stop_signal)
    try:
        result = _fly(args, samples, logger, run_config)
    except BaseException as exc:
        if logger.timing_diagnostics is not None:
            logger.timing_diagnostics.persist(args.attempt_dir)
        logger.event("controller_failed", reason=f"{type(exc).__name__}: {exc}")
        logger.finish("failed", failure_type=type(exc).__name__, failure_reason=str(exc))
        raise
    if logger.timing_diagnostics is not None:
        logger.timing_diagnostics.persist(args.attempt_dir)
    logger.finish(result["controller_status"],
                  **{k: v for k, v in result.items() if k != "controller_status"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
