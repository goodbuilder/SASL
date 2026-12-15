"""Replay a copied target parameter store in isolated PX4, without flight.

This is a native firmware/MAVLink check, not a live Gazebo campaign run and
not proof of the parameter value during a historical flight.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import tempfile

SIM_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_ROOT))
sys.path.insert(0, str(SIM_ROOT/"scripts"))
from pymavlink import mavutil
from px4_auto_mission import wait_heartbeat
from campaigns.stereo_v1_1.descent_limit_readback import read_descent_parameter, compare_descent_limit


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unused_port():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--px4-root", type=Path, required=True)
    parser.add_argument("--parameters", type=Path, required=True)
    parser.add_argument("--reference-json", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--instance", type=int, default=70)
    args = parser.parse_args()
    build = args.px4_root.resolve()/"build/px4_sitl_default"
    binary = build/"bin/px4"
    source = args.parameters.resolve()
    if args.instance < 3 or not binary.is_file() or not source.is_file():
        raise ValueError("existing PX4 binary/parameter store and a separate instance >=3 are required")
    version = subprocess.run(["git", "-C", str(args.px4_root), "describe", "--tags", "--exact-match", "HEAD"],
                             text=True, capture_output=True, check=True).stdout.strip()
    if version != "v1.17.0":
        raise ValueError("native replay requires the campaign-pinned PX4 v1.17.0")
    out = args.output_dir.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source_hash = digest(source)
    work = Path(tempfile.mkdtemp(prefix="sasl-px4-readonly-"))
    shutil.copyfile(source, work/"parameters.bson")
    local_port, remote_port = unused_port(), unused_port()
    while remote_port == local_port:
        remote_port = unused_port()
    master = mavutil.mavlink_connection(f"udpin:127.0.0.1:{remote_port}", source_system=255)
    startup = work/"readback.rc"
    startup.write_text("\n".join([
        "#!/bin/sh", ". px4-alias.sh", "param select parameters.bson", "param import parameters.bson",
        "echo CONSOLE_MPC_Z_VEL_MAX_DN", "param show -q MPC_Z_VEL_MAX_DN",
        "echo CONSOLE_SYS_AUTOSTART", "param show -q SYS_AUTOSTART",
        # SITL's lockstep clock otherwise stays at zero. SIH supplies clock and
        # sensors; Commander supplies disarmed status for MAVLink HEARTBEAT.
        # No flight controller/actuator, mode or arm command is started.
        "simulator_sih start",
        "commander start",
        f"mavlink start -u {local_port} -o {remote_port} -t 127.0.0.1 -m onboard -r 20000",
        "mavlink boot_complete", ""]))
    manifest = {
        "verification_scope": "PINNED_PX4_STORED_TARGET_PARAMETER_REPLAY_NO_FLIGHT",
        "px4_version": version, "px4_binary_sha256": digest(binary),
        "source_parameters_sha256": source_hash,
        "source_parameters_historical_path": str(source),
        "isolated_working_directory": str(work), "isolated_instance": args.instance,
        "reference_sha256": digest(args.reference_json),
        "arm_or_mode_commands_sent": False, "parameter_write_commands_sent": False,
        "verification_script_sha256": digest(Path(__file__)),
        "clock_driver": "internal SIH clock/sensors with disarmed Commander; no flight controller modules",
    }
    process = None
    console = (out/"px4_console.log").open("w")
    try:
        env = os.environ.copy()
        env["PATH"] = str(build/"bin")+os.pathsep+env.get("PATH", "")
        process = subprocess.Popen([str(binary), "-d", "-i", str(args.instance), "-w", str(work),
                                    "-s", str(startup), str(build)], stdout=console, stderr=subprocess.STDOUT,
                                   env=env, start_new_session=True)
        wait_heartbeat(master, 8)
        events = []
        readback = read_descent_parameter(master, emit=lambda name, **data: events.append({"event": name, **data}))
        report = compare_descent_limit(json.loads(args.reference_json.read_text())["samples"], readback)
        report["verification_scope"] = manifest["verification_scope"]
        report["reference_file_sha256"] = manifest["reference_sha256"]
        (out/"descent_limit_readback.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+"\n")
        (out/"mavlink_readback_events.json").write_text(json.dumps(events, ensure_ascii=False, indent=2, allow_nan=False)+"\n")
        manifest["status"] = "PASS" if readback["status"] == "READ" else "UNVERIFIED"
        print(json.dumps(report, ensure_ascii=False))
    except BaseException as exc:
        manifest.update(status="FAILED", failure_reason=f"{type(exc).__name__}: {exc}")
        print(manifest["failure_reason"])
    finally:
        master.close()
        if process is not None and process.poll() is None:
            os.killpg(process.pid, signal.SIGINT)
            try:
                process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
        console.close()
        manifest["source_parameters_modified"] = digest(source) != source_hash
        manifest["owned_process_exit_code"] = None if process is None else process.returncode
        (out/"verification_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n")
    return 0 if manifest["status"] == "PASS" and not manifest["source_parameters_modified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
