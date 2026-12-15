"""Read PX4's descent limit and compare it to scheduled ENU velocities.

Only PARAM_REQUEST_READ is sent. This diagnostic neither changes parameters
nor adds a flight-admission gate. A successful read is not a tracking guarantee.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys
import time

from pymavlink import mavutil


PARAMETER_NAME = "MPC_Z_VEL_MAX_DN"


def reference_descent_requirement(samples):
    """Peak downward component: local NED Down = -world ENU Up, in m/s."""
    if not samples:
        raise ValueError("descent comparison requires reference samples")
    velocities = []
    previous = None
    for row in samples:
        stamp = float(row["t_science_s"])
        velocity = row["velocity_world_enu_mps"]
        if (not math.isfinite(stamp) or stamp < 0 or (previous is not None and stamp <= previous)
                or len(velocity) != 3 or any(isinstance(v, bool) or not math.isfinite(float(v)) for v in velocity)):
            raise ValueError("reference time/ENU velocity must be finite and ordered")
        previous = stamp
        velocities.append([stamp, *(float(v) for v in velocity)])
    peak = max(velocities, key=lambda row: max(0.0, -row[3]))
    return {
        "required_peak_down_mps": max(0.0, -peak[3]),
        "peak_reference_time_s": peak[0], "reference_sample_count": len(samples),
        "reference_velocity_sha256": hashlib.sha256(json.dumps(velocities, separators=(",", ":"), allow_nan=False).encode()).hexdigest(),
        "coordinate_contract": "world ENU velocity [east,north,up] m/s; positive local NED descent = -up",
        "scope": "scheduled science reference only; excludes entry/landing and feedback corrections",
    }


def read_descent_parameter(master, *, emit=None, check_stop=None, attempts=3, timeout_s=2.0):
    """Verify sender, exact parameter ID, REAL32 type and finite positive value."""
    emit = emit or (lambda *args, **kwargs: None)
    check_stop = check_stop or (lambda: None)
    if (isinstance(attempts, bool) or not isinstance(attempts, int) or attempts < 1
            or not math.isfinite(timeout_s) or timeout_s <= 0):
        raise ValueError("invalid parameter-read attempt count or timeout")
    target = (int(master.target_system), int(master.target_component))
    if not all(0 < value <= 255 for value in target):
        raise ValueError("identified PX4 system and component are required")
    report = {
        "parameter_name": PARAMETER_NAME, "target_system": target[0], "target_component": target[1],
        "expected_mav_param_type": mavutil.mavlink.MAV_PARAM_TYPE_REAL32,
        "status": "TIMEOUT", "value_mps": None, "attempt_count": 0,
        "request_host_monotonic_ns": None, "response_host_monotonic_ns": None,
        "response_source_system": None, "response_source_component": None,
        "response_mav_param_type": None, "discarded_buffered_responses": 0,
        "ignored_responses": {}, "failure_reason": None, "parameter_write_performed": False,
    }
    ignored = Counter()
    try:
        # A queued PARAM_VALUE from before this read is not fresh readback.
        drain_deadline = time.monotonic()+0.2
        while True:
            check_stop()
            if time.monotonic() >= drain_deadline or report["discarded_buffered_responses"] >= 1000:
                report.update(status="UNVERIFIED_BUFFER_NOT_DRAINED", failure_reason="PARAM_VALUE queue did not drain")
                return report
            msg = master.recv_match(type="PARAM_VALUE", blocking=False)
            if msg is None:
                break
            report["discarded_buffered_responses"] += 1
        for attempt in range(1, attempts+1):
            check_stop()
            report["attempt_count"] = attempt
            report["request_host_monotonic_ns"] = time.monotonic_ns()
            master.mav.param_request_read_send(target[0], target[1], PARAMETER_NAME.encode("ascii"), -1)
            emit("descent_limit_read_requested", attempt=attempt, target_system=target[0],
                 target_component=target[1], parameter_name=PARAMETER_NAME,
                 host_monotonic_ns=report["request_host_monotonic_ns"])
            deadline = time.monotonic()+timeout_s
            while time.monotonic() < deadline:
                check_stop()
                msg = master.recv_match(type="PARAM_VALUE", blocking=True,
                    timeout=min(0.1, max(0.0, deadline-time.monotonic())))
                check_stop()
                if time.monotonic() >= deadline:
                    if msg is not None:
                        ignored["after_deadline"] += 1
                    break
                if msg is None:
                    continue
                source = (int(msg.get_srcSystem()), int(msg.get_srcComponent()))
                if source != target:
                    ignored["wrong_source"] += 1
                    continue
                param_id = msg.param_id
                if isinstance(param_id, bytes):
                    try:
                        param_id = param_id.decode("ascii")
                    except UnicodeDecodeError:
                        ignored["invalid_parameter_id"] += 1
                        continue
                if not isinstance(param_id, str) or param_id.rstrip("\x00") != PARAMETER_NAME:
                    ignored["wrong_parameter"] += 1
                    continue
                report.update(response_host_monotonic_ns=time.monotonic_ns(),
                    response_source_system=source[0], response_source_component=source[1],
                    response_mav_param_type=int(msg.param_type))
                if report["response_mav_param_type"] != mavutil.mavlink.MAV_PARAM_TYPE_REAL32:
                    report.update(status="INVALID_TYPE", failure_reason="descent limit response is not REAL32")
                    return report
                value = float(msg.param_value)
                if not math.isfinite(value) or value <= 0:
                    report.update(status="INVALID_VALUE", failure_reason="descent limit must be finite and positive")
                    return report
                report.update(status="READ", value_mps=value)
                return report
        report["failure_reason"] = "target parameter response not received before bounded timeout"
    except KeyboardInterrupt:
        report.update(status="CANCELLED", failure_reason="parameter read interrupted")
    except (OSError, RuntimeError, ValueError, TypeError, AttributeError) as exc:
        report.update(status="IO_ERROR", failure_reason=f"{type(exc).__name__}: {exc}")
    finally:
        report["ignored_responses"] = dict(ignored)
        emit("descent_limit_read_finished", **report)
    return report


def compare_descent_limit(samples, readback):
    required = reference_descent_requirement(samples)
    value = readback.get("value_mps")
    verified = (readback.get("status") == "READ" and isinstance(value, (int, float))
                and not isinstance(value, bool) and math.isfinite(value) and value > 0)
    margin = value-required["required_peak_down_mps"] if verified else None
    return {
        "schema_version": "stereo_descent_limit_readback_v1", "readback": readback,
        **required, "limit_margin_mps": margin,
        "comparison_status": ("UNVERIFIED" if not verified else
                              "LIMIT_BELOW_REFERENCE" if margin < 0 else "REFERENCE_WITHIN_LIMIT"),
        "policy": "diagnostic only; no parameter write, reference change or automatic flight-admission decision",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--connect", default="udpin:127.0.0.1:14540")
    parser.add_argument("--reference-json", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--heartbeat-timeout-s", type=float, default=30.0)
    args = parser.parse_args()
    if args.report.exists():
        raise FileExistsError("readback report already exists")
    samples = json.loads(args.reference_json.read_text())["samples"]
    reference_descent_requirement(samples)  # Validate before opening the transport.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"scripts"))
    from px4_auto_mission import wait_heartbeat
    master = None
    try:
        master = mavutil.mavlink_connection(args.connect)
        wait_heartbeat(master, args.heartbeat_timeout_s)
        readback = read_descent_parameter(master)
    except (KeyboardInterrupt, OSError, RuntimeError, ValueError) as exc:
        readback = {
            "parameter_name": PARAMETER_NAME,
            "status": "CANCELLED" if isinstance(exc, KeyboardInterrupt) else "TARGET_UNAVAILABLE",
            "value_mps": None, "parameter_write_performed": False,
            "failure_reason": f"{type(exc).__name__}: {exc}",
        }
    finally:
        if master is not None:
            master.close()
    report = compare_descent_limit(samples, readback)
    report["reference_file_sha256"] = hashlib.sha256(args.reference_json.read_bytes()).hexdigest()
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(report, ensure_ascii=False, allow_nan=False))
    return 0 if readback["status"] == "READ" else 130 if readback["status"] == "CANCELLED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
