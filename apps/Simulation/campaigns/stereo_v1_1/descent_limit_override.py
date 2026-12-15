"""Explicitly requested PX4 descent-limit update with independent readback.

Default campaign execution remains read-only. This operation is selected by a
development-run option and never changes trajectory, gains or another parameter.
"""
from __future__ import annotations

import math
import struct
import time

from pymavlink import mavutil
from campaigns.stereo_v1_1.descent_limit_readback import PARAMETER_NAME, read_descent_parameter


def validated_descent_limit(value):
    if isinstance(value, bool):
        raise ValueError("requested descent limit must be a numeric velocity")
    value = float(value)
    # Pinned PX4 v1.17.0 multicopter_position_control_limits_params.c metadata.
    if not math.isfinite(value) or not 0.5 <= value <= 4.0:
        raise ValueError("requested descent limit must be 0.5–4.0 m/s for PX4 v1.17.0")
    return struct.unpack("<f", struct.pack("<f", value))[0]


def _await_set_echo(master, expected, target, timeout_s, check_stop):
    """Consume the matching SET echo before issuing an independent read."""
    deadline = time.monotonic()+timeout_s
    while time.monotonic() < deadline:
        check_stop()
        msg = master.recv_match(type="PARAM_VALUE", blocking=True,
                               timeout=min(.1, max(0, deadline-time.monotonic())))
        check_stop()
        if time.monotonic() >= deadline:
            break
        if msg is None or (int(msg.get_srcSystem()), int(msg.get_srcComponent())) != target:
            continue
        name = msg.param_id
        if isinstance(name, bytes):
            name = name.decode("ascii", errors="replace")
        if (not isinstance(name, str) or name.rstrip("\x00") != PARAMETER_NAME
                or int(msg.param_type) != mavutil.mavlink.MAV_PARAM_TYPE_REAL32):
            continue
        value = float(msg.param_value)
        if math.isfinite(value) and value == expected:
            return {"status": "EXPECTED_SET_ECHO", "value_mps": value,
                    "received_host_monotonic_ns": time.monotonic_ns()}
    return {"status": "SET_ECHO_UNVERIFIED", "value_mps": None}


def apply_descent_limit(master, requested_mps, initial_readback, *, emit=None,
                        check_stop=None, attempts=3, timeout_s=2.0):
    expected = validated_descent_limit(requested_mps)
    if (isinstance(attempts, bool) or not isinstance(attempts, int) or attempts < 1
            or not math.isfinite(timeout_s) or timeout_s <= 0):
        raise ValueError("parameter update attempt count must be a positive integer")
    emit = emit or (lambda *args, **kwargs: None)
    check_stop = check_stop or (lambda: None)
    target = (int(master.target_system), int(master.target_component))
    report = {"schema_version": "stereo_development_descent_limit_override_v1",
              "parameter_name": PARAMETER_NAME, "requested_limit_mps": float(requested_mps),
              "wire_real32_limit_mps": expected, "initial_readback": initial_readback,
              "confirmed_readback": None, "confirmation_status": "UNVERIFIED",
              "parameter_write_performed": False, "attempts": [], "failure_reason": None}
    try:
        check_stop()
        if (initial_readback.get("status") != "READ"
                or (initial_readback.get("target_system"), initial_readback.get("target_component")) != target
                or not all(0 < item <= 255 for item in target)):
            report["failure_reason"] = "identified target's initial parameter value must be read before writing"
            return report
        if initial_readback["value_mps"] == expected:
            report.update(confirmation_status="ALREADY_SET", confirmed_readback=initial_readback)
            return report
        for number in range(1, attempts+1):
            check_stop()
            attempt = {"attempt": number, "request_host_monotonic_ns": time.monotonic_ns(),
                       "target_system": target[0], "target_component": target[1]}
            report["attempts"].append(attempt)
            # A send failure may still have delivered a datagram: retain attempted write evidence.
            report["parameter_write_performed"] = True
            master.mav.param_set_send(target[0], target[1], PARAMETER_NAME.encode("ascii"),
                                      expected, mavutil.mavlink.MAV_PARAM_TYPE_REAL32)
            emit("development_descent_limit_requested", requested_limit_mps=expected, **attempt)
            attempt["set_echo"] = _await_set_echo(master, expected, target, timeout_s, check_stop)
            if attempt["set_echo"]["status"] != "EXPECTED_SET_ECHO":
                continue
            # An echoed PARAM_VALUE alone is not confirmation. Request the value again.
            observed = read_descent_parameter(master, emit=emit, check_stop=check_stop,
                                              attempts=1, timeout_s=timeout_s)
            attempt["readback"] = observed
            report["confirmed_readback"] = observed
            if observed["status"] == "CANCELLED":
                report.update(confirmation_status="CANCELLED", failure_reason="update readback interrupted")
                return report
            if observed["status"] == "READ" and observed["value_mps"] == expected:
                report["confirmation_status"] = "CONFIRMED"
                return report
        report["failure_reason"] = "requested REAL32 value was not confirmed by explicit readback"
    except KeyboardInterrupt:
        report.update(confirmation_status="CANCELLED", failure_reason="update interrupted")
    except (OSError, RuntimeError, ValueError, TypeError, AttributeError) as exc:
        report.update(confirmation_status="UNVERIFIED", failure_reason=f"{type(exc).__name__}: {exc}")
    finally:
        emit("development_descent_limit_application_finished", **report)
    return report
