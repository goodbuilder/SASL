"""Read complete native PX4 parameter registries through MAVLink, without writes.

Caller owns three already identified PX4 connections and guarantees exclusive
receive access during pre-bag/post-bag lifecycle intervals. Connections are not
opened or closed here. Native `px4-param --instance N show -a` supplies NAMES
only: its four-decimal float text is never the value source. Each name is read
with PARAM_REQUEST_READ (PX4 uses param_find_no_notification for these requests).

PARAM_VALUE's original frame/payload bytes are retained. INT32 is decoded from
its little-endian byte union, never by converting the decoded float. This is a
PX4 bytewise protocol contract, not a generic MAVLink C-cast implementation.
Snapshots are sequential, not atomic. Pre/post comparisons should use parameter
type plus raw_value_hex. `param_count` is PX4's USED count and is not the native
all-parameter census; unused parameters may have param_index == 65535.

Only snapshot_all_three writes JSON, exclusively to a new pre/post output file.
Native command/read failures and cancellation retain partial evidence. No
flight, mode, arming, PARAM_SET or simulator start operation is implemented.
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
import os
import re
import struct
import subprocess
import time
from collections import Counter
from pathlib import Path

ROLES = ("target", "left", "right")
PARAM_VALUE_ID = 22
PARAM_VALUE_CRC_EXTRA = 220
NAME = re.compile(r"[A-Z][A-Z0-9_]{0,15}\Z")
NATIVE_ROW = re.compile(r"^\s*(?:x\s+)?(?:[+*]\s+)?([A-Z][A-Z0-9_]{0,15})\s+\[\s*(-?\d+),\s*(\d+)\s*\]\s*:")
NATIVE_TOTAL = re.compile(r"\b(\d+)\s+parameters total,\s*(\d+)\s+used\.")
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def parse_native_names(stdout):
    """Reject a used-only, duplicate, truncated or incomplete native registry."""
    text = stdout.decode("utf-8") if isinstance(stdout, bytes) else stdout
    text = ANSI.sub("", text)
    names, indices = [], []
    for line in text.splitlines():
        match = NATIVE_ROW.match(line)
        if match:
            names.append(match[1])
            indices.append(int(match[3]))
    totals = NATIVE_TOTAL.findall(text)
    _require(len(totals) == 1, "native show -a total-count footer missing or duplicated")
    total, used = map(int, totals[0])
    _require(0 < total <= 10000 and 0 <= used <= total, "native parameter census outside supported range")
    _require(len(names) == len(set(names)) == total and set(indices) == set(range(total)),
             "native all-parameter names/indices are incomplete or duplicated")
    return {"names": names, "name_count": len(names), "total_count": total, "used_count": used,
            "value_source": "names only; native printed values are not used"}


def _crc_x25(data):
    crc = 0xffff
    for byte in data:
        value = byte ^ (crc & 0xff)
        value ^= (value << 4) & 0xff
        crc = ((crc >> 8) ^ (value << 8) ^ (value << 3) ^ (value >> 4)) & 0xffff
    return crc


def decode_param_value(message):
    """Read the actual V1/V2 packet, avoiding get_payload()/float repacking.

    Some pymavlink versions expose a V2 get_payload() slice starting at the V1
    offset. The packet header is the authoritative payload boundary here.
    """
    raw = bytes(message.get_msgbuf())
    _require(len(raw) >= 8, "missing/short MAVLink frame")
    length = raw[1]
    if raw[0] == 0xfe:
        header, signature = 6, 0
        system, component, message_id = raw[3], raw[4], raw[5]
        version = 1
    elif raw[0] == 0xfd:
        _require(len(raw) >= 12 and raw[2] & ~1 == 0, "invalid MAVLink2 header/flags")
        header, signature = 10, 13 if raw[2] & 1 else 0
        system, component = raw[5], raw[6]
        message_id = int.from_bytes(raw[7:10], "little")
        version = 2
    else:
        raise ValueError("unsupported MAVLink frame marker")
    _require(len(raw) == header + length + 2 + signature, "MAVLink wire length mismatch")
    _require(message_id == PARAM_VALUE_ID and length == 25, "not a complete PARAM_VALUE payload")
    received_crc = int.from_bytes(raw[header + length:header + length + 2], "little")
    _require(_crc_x25(raw[1:header + length] + bytes([PARAM_VALUE_CRC_EXTRA])) == received_crc,
             "PARAM_VALUE CRC mismatch")
    payload = raw[header:header + length]
    name_bytes = payload[8:24]
    name = name_bytes.split(b"\x00", 1)[0].decode("ascii")
    _require(NAME.fullmatch(name) and name_bytes == name.encode("ascii").ljust(16, b"\x00"), "invalid raw parameter name")
    count, index = struct.unpack("<HH", payload[4:8])
    kind = payload[24]
    value, nonfinite = None, None
    if kind == 6:
        value, type_name, status = struct.unpack("<i", payload[:4])[0], "INT32", "READ"
    elif kind == 9:
        number = struct.unpack("<f", payload[:4])[0]
        type_name, status = "REAL32", "READ"
        if math.isfinite(number):
            value = number
        else:
            nonfinite = "NaN" if math.isnan(number) else "+Infinity" if number > 0 else "-Infinity"
    else:
        type_name, status = f"UNSUPPORTED_{kind}", "UNSUPPORTED_TYPE"
    return {"parameter_name": name, "status": status, "value": value, "nonfinite_value": nonfinite,
            "mav_param_type": kind, "type_name": type_name, "value_encoding": "PX4_BYTEWISE_PARAM_VALUE",
            "raw_value_hex": payload[:4].hex(), "raw_payload_hex": payload.hex(), "raw_packet_hex": raw.hex(),
            "mavlink_version": version, "wire_crc_valid": True, "signature_present": bool(signature),
            "response_source_system": system, "response_source_component": component,
            "param_count": count, "param_index": index}


def run_native_listing(argv, *, timeout_s, check_stop):
    """Run only the native listing client; owned process is killed on cancellation."""
    deadline = time.monotonic() + timeout_s
    process = None
    result = {"status": "FAILED", "returncode": None, "stdout": b"", "stderr": b"", "failure_reason": None}
    try:
        check_stop()
        process = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        while True:
            check_stop()
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                result.update(status="TIMEOUT", failure_reason="native listing deadline exceeded")
                break
            try:
                stdout, stderr = process.communicate(timeout=min(.1, remaining))
                check_stop()
                result.update(status="COMPLETE" if process.returncode == 0 else "FAILED",
                              returncode=process.returncode, stdout=stdout, stderr=stderr)
                if process.returncode:
                    result["failure_reason"] = "native listing returned nonzero"
                return result
            except subprocess.TimeoutExpired:
                continue
    except KeyboardInterrupt:
        result.update(status="CANCELLED", failure_reason="native listing cancelled")
    except (OSError, RuntimeError) as exc:
        result["failure_reason"] = f"{type(exc).__name__}: {exc}"
    finally:
        if process is not None:
            if process.poll() is None:
                try:
                    process.kill()
                except ProcessLookupError:
                    pass
            try:
                stdout, stderr = process.communicate(timeout=1.0)
                result.update(stdout=stdout, stderr=stderr, returncode=process.returncode)
            except subprocess.TimeoutExpired as exc:
                result.update(stdout=exc.output or b"", stderr=exc.stderr or b"",
                              failure_reason="native process did not exit after kill")
    return result


def read_parameter(master, name, *, deadline, attempts, timeout_s, check_stop, target=None):
    """Fresh, by-name read from one caller-identified PX4; no parameter writes."""
    _require(isinstance(name, str) and NAME.fullmatch(name), "invalid parameter name")
    system, component = target if target is not None else (int(master.target_system), int(master.target_component))
    report = {"parameter_name": name, "status": "NOT_REQUESTED", "attempt_count": 0,
              "request_host_monotonic_ns": None, "response_host_monotonic_ns": None,
              "discarded_buffered_responses": 0, "ignored_responses": {}, "failure_reason": None}
    ignored = Counter()
    try:
        drain_deadline = min(deadline, time.monotonic() + .2)
        while True:
            check_stop()
            if time.monotonic() >= drain_deadline or report["discarded_buffered_responses"] >= 1000:
                report.update(status="BUFFER_NOT_DRAINED", failure_reason="fresh response queue could not be established")
                return report
            if master.recv_match(type="PARAM_VALUE", blocking=False) is None:
                break
            report["discarded_buffered_responses"] += 1
        for attempt in range(1, attempts + 1):
            check_stop()
            if time.monotonic() >= deadline:
                break
            report.update(status="TIMEOUT", attempt_count=attempt, request_host_monotonic_ns=time.monotonic_ns())
            master.mav.param_request_read_send(system, component, name.encode("ascii"), -1)
            read_deadline = min(deadline, time.monotonic() + timeout_s)
            while time.monotonic() < read_deadline:
                check_stop()
                message = master.recv_match(type="PARAM_VALUE", blocking=True,
                                           timeout=min(.1, max(0.0, read_deadline - time.monotonic())))
                check_stop()
                if time.monotonic() >= read_deadline:
                    ignored["after_deadline"] += int(message is not None)
                    break
                if message is None:
                    continue
                try:
                    decoded = decode_param_value(message)
                except (ValueError, TypeError, AttributeError, UnicodeError) as exc:
                    ignored["invalid_raw_frame"] += 1
                    report["last_rejected_frame_reason"] = str(exc)
                    continue
                if (decoded["response_source_system"], decoded["response_source_component"]) != (system, component):
                    ignored["wrong_source"] += 1
                    continue
                if decoded["parameter_name"] != name:
                    ignored["wrong_parameter"] += 1
                    continue
                report.update(decoded, response_host_monotonic_ns=time.monotonic_ns())
                return report
        report["failure_reason"] = "parameter response not received within bounded snapshot/read budget"
    except KeyboardInterrupt:
        report.update(status="CANCELLED", failure_reason="parameter read cancelled")
    except (OSError, RuntimeError, ValueError, TypeError, AttributeError) as exc:
        report.update(status="IO_ERROR", failure_reason=f"{type(exc).__name__}: {exc}")
    finally:
        report["ignored_responses"] = dict(ignored)
    return report


def snapshot_all_three(*, phase, native_param_binary, connections, instances, output_path,
                       timeout_s=180.0, read_timeout_s=.5, attempts=2, native_timeout_s=10.0,
                       check_stop=None, native_runner=None):
    """Save px4_parameters_pre/post.json; COMPLETE requires all names on all roles.

    `native_runner(argv, timeout_s=..., check_stop=...)` is an injectable command
    adapter returning status/returncode/stdout(bytes)/stderr(bytes). Tests must
    inject it. Borrowed MAVLink connections must honor bounded recv timeouts;
    no other consumer may read those connections until this call returns.
    Cancellation returns a saved CANCELLED report; caller must stop admission.
    """
    _require(phase in ("pre", "post"), "phase must be pre or post")
    _require(set(connections) == set(instances) == set(ROLES), "exactly target/left/right are required")
    _require(all(isinstance(i, int) and not isinstance(i, bool) and i >= 0 for i in instances.values())
             and len(set(instances.values())) == 3, "native PX4 instance numbers must be distinct nonnegative integers")
    _require(isinstance(attempts, int) and not isinstance(attempts, bool) and attempts >= 1, "invalid read attempt count")
    _require(all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0
                 for v in (timeout_s, read_timeout_s, native_timeout_s)), "timeouts must be positive finite seconds")
    path = Path(output_path)
    _require(not path.exists() and not path.is_symlink(), "snapshot already exists; refusing overwrite")
    _require(path.parent.is_dir(), "snapshot parent directory must already exist")
    _require(path.name == f"px4_parameters_{phase}.json", "snapshot filename and phase disagree")
    binary = Path(native_param_binary)  # Keep the px4-param symlink name; resolving it changes command dispatch.
    _require(binary.name == "px4-param", "native executable must retain the px4-param symlink name")
    check_stop = check_stop or (lambda: None)
    native_runner = native_runner or run_native_listing
    started = time.monotonic()
    deadline = started + float(timeout_s)
    report = {"schema_version": "px4_parameter_snapshot_v1", "phase": phase, "scope": "all_three",
              "status": "FAILED", "parameter_write_performed": False, "atomic": False,
              "identity_binding": "caller maps native instance to identified PX4 endpoint; each response sender is verified",
              "value_authority": "CRC-checked PARAM_VALUE wire payload; never native printed values or cached PARAM list",
              "started_host_monotonic_ns": time.monotonic_ns(), "finished_host_monotonic_ns": None,
              "timeout_s": timeout_s, "read_timeout_s": read_timeout_s, "read_attempts": attempts,
              "native_timeout_s": native_timeout_s, "instances": {}}
    for role in ROLES:
        master = connections[role]
        system, component = int(master.target_system), int(master.target_component)
        _require(0 < system <= 255 and 0 < component <= 255, "caller must identify each PX4 system/component first")
        report["instances"][role] = {"instance": instances[role], "target_system": system, "target_component": component,
                                     "status": "NOT_STARTED", "native_listing": None, "parameters": {}, "failure_reason": None}
    cancelled = False
    for role in ROLES:
        entry = report["instances"][role]
        try:
            check_stop()
            if time.monotonic() >= deadline:
                entry["failure_reason"] = "snapshot total deadline exhausted before this instance"
                continue
            argv = [str(binary), "--instance", str(instances[role]), "show", "-a"]
            native = native_runner(argv, timeout_s=min(float(native_timeout_s), deadline-time.monotonic()), check_stop=check_stop)
            stdout, stderr = native.get("stdout", b""), native.get("stderr", b"")
            _require(isinstance(stdout, bytes) and isinstance(stderr, bytes), "native adapter must return original bytes")
            listing = {"status": native["status"], "argv": argv, "returncode": native.get("returncode"),
                       "stdout": stdout.decode("utf-8", errors="replace"), "stderr": stderr.decode("utf-8", errors="replace"),
                       "stdout_base64": base64.b64encode(stdout).decode("ascii"),
                       "stdout_sha256": hashlib.sha256(stdout).hexdigest(), "stderr_sha256": hashlib.sha256(stderr).hexdigest(),
                       "failure_reason": native.get("failure_reason")}
            entry["native_listing"] = listing
            if native["status"] == "CANCELLED":
                raise KeyboardInterrupt("native enumeration cancelled")
            if native["status"] != "COMPLETE" or native.get("returncode") != 0:
                entry.update(status="FAILED", failure_reason="native all-parameter enumeration failed")
                continue
            try:
                listing.update(parse_native_names(stdout))
            except (ValueError, UnicodeError) as exc:
                listing.update(status="FAILED", failure_reason=f"invalid complete native census: {exc}")
                raise
            entry["parameters"] = {n: {"parameter_name": n, "status": "NOT_REQUESTED"} for n in listing["names"]}
            for name in listing["names"]:
                check_stop()
                if time.monotonic() >= deadline:
                    break
                value = read_parameter(connections[role], name, deadline=deadline, attempts=attempts,
                                       timeout_s=float(read_timeout_s), check_stop=check_stop,
                                       target=(entry["target_system"], entry["target_component"]))
                entry["parameters"][name] = value
                if value["status"] == "CANCELLED":
                    raise KeyboardInterrupt("MAVLink parameter read cancelled")
            entry["read_count"] = sum(v["status"] == "READ" for v in entry["parameters"].values())
            entry["status"] = "COMPLETE" if entry["read_count"] == listing["name_count"] else "PARTIAL"
            if entry["status"] == "PARTIAL":
                entry["failure_reason"] = "not every native parameter name has a verified MAVLink value"
        except KeyboardInterrupt:
            entry.update(status="CANCELLED", failure_reason="snapshot cancelled")
            cancelled = True
            break
        except (OSError, RuntimeError, ValueError, TypeError, KeyError, AttributeError) as exc:
            entry.update(status="FAILED", failure_reason=f"{type(exc).__name__}: {exc}")
    for entry in report["instances"].values():
        entry["read_count"] = sum(v["status"] == "READ" for v in entry["parameters"].values())
    statuses = [v["status"] for v in report["instances"].values()]
    report["status"] = ("CANCELLED" if cancelled else "COMPLETE" if all(s == "COMPLETE" for s in statuses)
                        else "PARTIAL" if any(s in ("COMPLETE", "PARTIAL") for s in statuses) else "FAILED")
    report["finished_host_monotonic_ns"] = time.monotonic_ns()
    report["elapsed_s"] = time.monotonic() - started
    encoded = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with path.open("x", encoding="utf-8") as stream:
        stream.write(encoded)
        stream.flush()
        os.fsync(stream.fileno())
    return report
