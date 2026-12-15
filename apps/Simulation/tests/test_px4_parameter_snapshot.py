"""Native-command and MAVLink fakes only: no processes, sockets, flight or writes."""
from __future__ import annotations

import json
import struct
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from pymavlink.dialects.v20 import common as mavlink

SIM_ROOT = Path(__file__).resolve().parents[1]
if str(SIM_ROOT) not in sys.path:
    sys.path.insert(0, str(SIM_ROOT))
from campaigns.stereo_v1_1 import px4_parameter_snapshot as snapshot

NAMES = ["MPC_Z_VEL_MAX_DN", "TEST_INT", "UNUSED_FLOAT"]
NATIVE = (b"Symbols: x = used, + = saved, * = unsaved\n"
          b"x + MPC_Z_VEL_MAX_DN [0,0] : 2.0000\n"
          b"  * TEST_INT [-1,1] : 2139095041\n"
          b"    UNUSED_FLOAT [-1,2] : 0.1235\n"
          b"\n 3 parameters total, 1 used.\n")


def packet(name="TEST_INT", bits=None, kind=6, *, version=2, system=1, component=1, index=65535, count=1, signed=False):
    bits = bytes.fromhex("0100807f") if bits is None else bits
    payload = bits + struct.pack("<HH", count, index) + name.encode().ljust(16, b"\x00") + bytes([kind])
    if version == 2:
        header = bytes([0xfd, len(payload), int(signed), 0, 7, system, component, 22, 0, 0])
    else:
        header = bytes([0xfe, len(payload), 7, system, component, 22])
    # Independent library CRC oracle; production's CRC implementation is not used.
    crc = mavlink.x25crc(header[1:] + payload)
    crc.accumulate(bytes([mavlink.MAVLink_param_value_message.crc_extra]))
    return header + payload + struct.pack("<H", crc.crc) + (b"\x00" * 13 if signed else b"")


def response(name, system, component, bits=None, kind=None):
    if kind is None:
        kind = 6 if name == "TEST_INT" else 9
    if bits is None:
        bits = (bytes.fromhex("0100807f") if kind == 6 else struct.pack("<f", 2.0 if name == NAMES[0] else .123456789))
    raw = packet(name, bits, kind, system=system, component=component)
    return SimpleNamespace(get_msgbuf=lambda: raw, get_payload=lambda: (_ for _ in ()).throw(AssertionError("do not use get_payload")),
                           param_value=123456.0)  # Deliberately wrong decoded float.


@pytest.fixture
def harness(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(snapshot.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(snapshot.time, "monotonic_ns", lambda: round(clock[0] * 1e9))
    commands, requests = [], []
    connections = {}
    queues = {}
    for role, system in [("target", 1), ("left", 2), ("right", 3)]:
        queue = []
        queues[role] = queue
        def send(sysid, compid, name, index, *, queue=queue):
            assert index == -1
            requests.append((sysid, compid, name.decode()))
            queue.append((clock[0] + .001, response(name.decode(), sysid, compid)))
        def recv(*, type, blocking, timeout=0, queue=queue):
            assert type == "PARAM_VALUE"
            end = clock[0] + timeout if blocking else clock[0]
            queue.sort(key=lambda item: item[0])
            if queue and queue[0][0] <= end:
                when, msg = queue.pop(0)
                clock[0] = max(clock[0], when)
                return msg
            clock[0] = end
            return None
        def forbidden_write(*args):
            raise AssertionError("snapshot must not send parameter writes")
        connections[role] = SimpleNamespace(target_system=system, target_component=1,
            mav=SimpleNamespace(param_request_read_send=send, param_set_send=forbidden_write), recv_match=recv)
    def native(argv, *, timeout_s, check_stop):
        check_stop()
        commands.append(argv)
        return {"status": "COMPLETE", "returncode": 0, "stdout": NATIVE, "stderr": b""}
    return SimpleNamespace(clock=clock, commands=commands, requests=requests, connections=connections, queues=queues,
                           native=native, instances={"target": 0, "left": 1, "right": 2})


def collect(harness, path, phase="pre", **kwargs):
    return snapshot.snapshot_all_three(phase=phase, native_param_binary=Path("repo/build/bin/px4-param"),
        connections=harness.connections, instances=harness.instances, output_path=path,
        native_runner=kwargs.pop("native_runner", harness.native), **kwargs)


def test_native_all_names_include_unused_and_never_trust_rounded_values():
    result = snapshot.parse_native_names(NATIVE)
    assert result["names"] == NAMES and result["total_count"] == 3 and result["used_count"] == 1
    assert "0.1235" not in json.dumps(result)
    with pytest.raises(ValueError, match="footer"):
        snapshot.parse_native_names(NATIVE.replace(b"3 parameters total, 1 used.", b"1/3 parameters used."))
    with pytest.raises(ValueError, match="incomplete or duplicated"):
        snapshot.parse_native_names(NATIVE.replace(b"UNUSED_FLOAT", b"TEST_INT"))
    with pytest.raises(ValueError, match="incomplete or duplicated"):
        snapshot.parse_native_names(NATIVE.replace(b"    UNUSED_FLOAT [-1,2] : 0.1235\n", b""))


@pytest.mark.parametrize("value", [-2147483648, -1, 0, 2147483647, 2139095041])
@pytest.mark.parametrize("version", [1, 2])
def test_int32_byte_union_uses_original_wire_even_for_nan_float_patterns(value, version):
    bits = struct.pack("<i", value)
    # Actual in-memory pymavlink decoding may produce NaN as param_value.
    decoded_message = mavlink.MAVLink(None).parse_char(packet(bits=bits, version=version))
    result = snapshot.decode_param_value(decoded_message)
    assert result["value"] == value and result["type_name"] == "INT32"
    assert result["raw_value_hex"] == bits.hex() and result["param_index"] == 65535
    assert result["param_count"] == 1 and result["status"] == "READ"
    json.dumps(result, allow_nan=False)


def test_float_precision_signed_v2_and_nonfinite_raw_evidence():
    bits = struct.pack("<f", .123456789)
    raw = packet("UNUSED_FLOAT", bits, 9, signed=True)
    result = snapshot.decode_param_value(SimpleNamespace(get_msgbuf=lambda: raw))
    assert result["value"] == struct.unpack("<f", bits)[0] and result["value"] != .1235
    assert result["signature_present"] and result["raw_payload_hex"] == raw[10:35].hex()
    raw = packet("UNUSED_FLOAT", bytes.fromhex("0100807f"), 9)
    result = snapshot.decode_param_value(SimpleNamespace(get_msgbuf=lambda: raw))
    assert result["value"] is None and result["nonfinite_value"] == "NaN" and result["status"] == "READ"
    assert result["raw_value_hex"] == "0100807f"
    json.dumps(result, allow_nan=False)


def test_crc_and_missing_raw_packet_cannot_fall_back_to_decoded_float():
    raw = bytearray(packet())
    raw[10] ^= 1
    with pytest.raises(ValueError, match="CRC"):
        snapshot.decode_param_value(SimpleNamespace(get_msgbuf=lambda: raw, param_value=2.0))
    with pytest.raises((AttributeError, TypeError, ValueError)):
        snapshot.decode_param_value(SimpleNamespace(param_value=2.0, param_type=9, param_id=NAMES[0]))


def test_three_complete_snapshots_and_exact_pre_post_files(harness, tmp_path):
    pre_path, post_path = tmp_path / "px4_parameters_pre.json", tmp_path / "px4_parameters_post.json"
    pre = collect(harness, pre_path)
    post = collect(harness, post_path, "post")
    assert pre["status"] == post["status"] == "COMPLETE"
    assert not pre["parameter_write_performed"] and not pre["atomic"]
    assert len(harness.requests) == 18
    assert harness.commands[:3] == [["repo/build/bin/px4-param", "--instance", str(i), "show", "-a"] for i in range(3)]
    saved = json.loads(pre_path.read_text())
    for role, system in [("target", 1), ("left", 2), ("right", 3)]:
        item = saved["instances"][role]
        assert item["status"] == "COMPLETE" and item["read_count"] == 3 and item["target_system"] == system
        assert set(item["parameters"]) == set(item["native_listing"]["names"])
        assert item["parameters"][NAMES[0]]["value"] == 2.0
        assert item["parameters"]["TEST_INT"]["value"] == 2139095041
        assert item["parameters"]["UNUSED_FLOAT"]["value"] != .1235
        assert all(v["param_count"] == 1 for v in item["parameters"].values())  # Used count != 3 is valid.
        assert {n: v["raw_value_hex"] for n, v in item["parameters"].items()} == {
            n: v["raw_value_hex"] for n, v in post["instances"][role]["parameters"].items()}
    old = pre_path.read_bytes()
    with pytest.raises(ValueError, match="already exists"):
        collect(harness, pre_path)
    assert pre_path.read_bytes() == old and len(harness.requests) == 18


def test_stale_wrong_sender_and_wrong_name_are_ignored(harness, tmp_path):
    harness.queues["target"].append((0, response(NAMES[0], 1, 1, struct.pack("<f", 99), 9)))
    original = harness.connections["target"].mav.param_request_read_send
    def send(system, component, name, index):
        original(system, component, name, index)
        if name.decode() == NAMES[0]:
            harness.queues["target"].extend([
                (harness.clock[0] + .0001, response(NAMES[0], 8, 1)),
                (harness.clock[0] + .0002, response("WRONG_NAME", 1, 1, struct.pack("<f", 1), 9))])
    harness.connections["target"].mav.param_request_read_send = send
    result = collect(harness, tmp_path / "px4_parameters_pre.json")
    row = result["instances"]["target"]["parameters"][NAMES[0]]
    assert result["status"] == "COMPLETE" and row["value"] == 2
    assert row["discarded_buffered_responses"] == 1
    assert row["ignored_responses"] == {"wrong_source": 1, "wrong_parameter": 1}


def test_timeout_and_cancel_save_partial_json_and_stop_further_requests(harness, tmp_path):
    harness.connections["target"].mav.param_request_read_send = lambda *args: None
    result = collect(harness, tmp_path / "px4_parameters_pre.json", timeout_s=.12, read_timeout_s=.1, attempts=2)
    assert result["status"] == "PARTIAL" and harness.clock[0] <= .12 + 1e-10
    assert result["instances"]["target"]["parameters"][NAMES[0]]["status"] == "TIMEOUT"
    assert result["instances"]["left"]["status"] == "NOT_STARTED"
    def cancel():
        if harness.clock[0] >= .13:
            raise KeyboardInterrupt()
    result = collect(harness, tmp_path / "px4_parameters_post.json", "post", check_stop=cancel)
    assert result["status"] == "CANCELLED"
    assert json.loads((tmp_path / "px4_parameters_post.json").read_text())["instances"]["left"]["status"] == "NOT_STARTED"


def test_native_failure_and_unsupported_type_are_preserved(harness, tmp_path):
    def native(argv, **kwargs):
        if argv[2] == "1":
            return {"status": "TIMEOUT", "returncode": -9, "stdout": b"partial native output", "stderr": b"timeout"}
        return harness.native(argv, **kwargs)
    original = harness.connections["target"].mav.param_request_read_send
    def send(system, component, name, index):
        original(system, component, name, index)
        if name.decode() == "TEST_INT":
            harness.queues["target"][-1] = (harness.clock[0] + .001, response("TEST_INT", 1, 1, struct.pack("<I", 1), 5))
    harness.connections["target"].mav.param_request_read_send = send
    result = collect(harness, tmp_path / "px4_parameters_pre.json", native_runner=native)
    assert result["status"] == "PARTIAL"
    assert result["instances"]["left"]["native_listing"]["stdout"] == "partial native output"
    assert result["instances"]["target"]["parameters"]["TEST_INT"]["status"] == "UNSUPPORTED_TYPE"
    assert result["instances"]["right"]["status"] == "COMPLETE"


def test_native_process_adapter_cancellation_kills_owned_fake_process(monkeypatch):
    clock, calls = [0.0], []
    monkeypatch.setattr(snapshot.time, "monotonic", lambda: clock[0])
    class FakeProcess:
        returncode = None
        def communicate(self, timeout):
            if self.returncode is not None:
                return b"partial output", b""
            clock[0] += timeout
            raise subprocess.TimeoutExpired("fake", timeout)
        def poll(self):
            return self.returncode
        def kill(self):
            calls.append("kill")
            self.returncode = -9
    monkeypatch.setattr(snapshot.subprocess, "Popen", lambda *args, **kwargs: FakeProcess())
    def stop():
        if clock[0] >= .1:
            raise KeyboardInterrupt()
    result = snapshot.run_native_listing(["px4-param", "--instance", "0", "show", "-a"], timeout_s=1, check_stop=stop)
    assert result["status"] == "CANCELLED" and result["stdout"] == b"partial output" and calls == ["kill"]


def test_wrong_phase_or_resolved_binary_are_rejected_before_any_activity(harness, tmp_path):
    with pytest.raises(ValueError, match="filename and phase"):
        collect(harness, tmp_path / "px4_parameters_post.json")
    with pytest.raises(ValueError, match="symlink name"):
        snapshot.snapshot_all_three(phase="pre", native_param_binary=Path("bin/px4"), connections=harness.connections,
            instances=harness.instances, output_path=tmp_path / "px4_parameters_pre.json", native_runner=harness.native)
    assert not harness.commands and not harness.requests


def test_snapshot_freezes_target_ids_and_marks_bad_native_census_failed(harness, tmp_path):
    original = harness.connections["target"].mav.param_request_read_send
    def send(system, component, name, index):
        original(system, component, name, index)
        harness.connections["target"].target_system = 99
    harness.connections["target"].mav.param_request_read_send = send
    def native(argv, **kwargs):
        result = harness.native(argv, **kwargs)
        if argv[2] == "2":
            result["stdout"] = NATIVE.replace(b"3 parameters total, 1 used.", b"3/3 parameters used.")
        return result
    report = collect(harness, tmp_path / "px4_parameters_pre.json", native_runner=native)
    assert report["instances"]["target"]["status"] == "COMPLETE"
    assert [r[0] for r in harness.requests[:3]] == [1, 1, 1]
    assert report["instances"]["right"]["native_listing"]["status"] == "FAILED"
    assert report["status"] == "PARTIAL"
