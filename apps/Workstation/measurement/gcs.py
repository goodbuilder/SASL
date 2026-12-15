"""One-way tol-monitor reports from immutable live stereo inputs.

Only source_point_left_rdf_m is georeferenced by the existing evaluator (left
optical RDF -> NED -> WGS84). Never send baseline-centre FRD or a GNSS reference
as the observed target. EGM96 orthometric height H = ellipsoid h - undulation N.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, replace
from ipaddress import IPv4Address
import json
from queue import Empty, Full, Queue
import socket
from threading import Event, Lock, Thread
import time

from Workstation.measurement.planning import plan_frozen_pair
from Workstation.workstation_core.geoid import Egm96Geoid, finite_number, geographic_degrees
from Workstation.workstation_core.measurement_methods import MEASUREMENT_METHOD_IDS, latest_status_by_solver
from Workstation.workstation_core.method_evaluation import evaluate_method_request


class Unavailable(ValueError):
    """A live measurement is not currently reportable."""


@dataclass(frozen=True)
class Destination:
    ip: str
    port: int
    method: str
    solver: str = ""
    config: str = ""

    def __post_init__(self):
        IPv4Address(self.ip)
        if type(self.port) is not int or not 1 <= self.port <= 65535:
            raise ValueError("Invalid UDP port")
        if self.method not in MEASUREMENT_METHOD_IDS:
            raise ValueError("Select a GCS Method")


def evaluate_target(frozen, destination):
    context = frozen.geometry_inputs
    rows = [s for s in latest_status_by_solver(context.statuses if context else ())
            if s.method_id == destination.method]
    if destination.solver or destination.config:
        rows = [s for s in rows if (s.solver_id or "legacy_unspecified", s.solver_config_id) ==
                (destination.solver, destination.config)]
    if len(rows) > 1:
        raise Unavailable("Select a Solver for this Method")
    if not rows or not rows[0].ready:
        raise Unavailable("Selected Method or Solver is unavailable")
    # Preview and recording use the identical frozen inputs. Never switch the
    # operator's selection or wait for unrelated methods to finish.
    selected = replace(frozen, geometry_inputs=replace(context, statuses=tuple(rows)))
    plan = plan_frozen_pair(selected, enqueued_monotonic_ns=time.monotonic_ns())
    request = next((r for r in plan.requests if r.method_id == destination.method), None)
    if request is None:
        raise Unavailable("Selected geometry is unavailable")
    outcome = evaluate_method_request(request)
    if outcome.status not in ("VALID", "ESTIMATED"):
        raise Unavailable(", ".join(outcome.reasons) or outcome.status)
    return outcome


def encode_report(outcome, geoid):
    result = outcome.result
    left = outcome.attempt_payload["left_detection"]
    right = outcome.attempt_payload["right_detection"]
    target = left.get("class_name")
    if not isinstance(target, str) or not target.strip() or left["class_id"] != right["class_id"]:
        raise Unavailable("No matched YOLO class")
    scores = (left["confidence"], right["confidence"])
    if any(type(s) not in (float, int) or not 0 <= s <= 1 for s in scores):
        raise Unavailable("Invalid YOLO confidence")
    lat, lon, h = (result.get(k) for k in (
        "target_latitude_deg", "target_longitude_deg", "target_altitude_ellipsoid_m"))
    if any(type(v) not in (float, int) for v in (lat, lon, h)):
        raise Unavailable("Target WGS84 coordinates unavailable")
    lat, lon = geographic_degrees(lat, lon)
    altitude = finite_number(h - geoid.undulation_m(lat, lon))
    return encode_position(lat, lon, altitude, min(scores), target)


def encode_position(lat, lon, altitude, score, target):
    """Shared live/test wire format. Altitude is already MSL metres."""
    if any(type(v) not in (int, float) for v in (lat, lon, altitude, score)):
        raise ValueError("Expected numeric GCS coordinates and confidence")
    lat, lon = geographic_degrees(lat, lon)
    if not 0 <= score <= 1 or not isinstance(target, str) or not target.strip():
        raise ValueError("Invalid confidence or target")
    report = dict(detected_lat=lat, detected_lon=lon, detected_alt=finite_number(altitude),
                  score=score, target=target, status="detected",
                  timestamp=time.time_ns() // 1_000_000)
    data = json.dumps(report, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")
    if len(data) > 1200:
        raise ValueError("GCS datagram exceeds 1200 bytes")
    return report, data


class GcsTransmitter:
    """One bounded worker per active destination. No ACK, subscription or retry."""

    def __init__(self, destination, *, geoid_factory=Egm96Geoid):
        self.destination = destination
        self._geoid_factory = geoid_factory
        self._jobs = Queue(maxsize=16)
        self._events = Queue(maxsize=256)
        self._stop = Event()
        self._lock = Lock()
        self._sent = deque(maxlen=4096)
        self._last = None
        self._count = self._errors = self._dropped = 0
        self._state = "Waiting for live measurements"
        self._thread = Thread(target=self._run, name="GCS-UDP", daemon=True)
        self._thread.start()

    def submit(self, frozen, recording):
        if self._stop.is_set():
            return
        try:
            self._jobs.put_nowait((frozen, recording))
        except Full:
            with self._lock:
                self._dropped += 1
                self._state = "TX queue full"

    def stop(self):
        with self._lock:
            self._stop.set()
        self._thread.join(timeout=0.5)

    def snapshot(self):
        with self._lock:
            now = time.monotonic()
            while self._sent and self._sent[0] < now - 1:
                self._sent.popleft()
            state = self._state
            if self._stop.is_set():
                state = "Stopped"
            elif state == "Sending" and not self._sent:
                state = "Waiting for live measurements"
            return dict(state=state, rate=0 if self._stop.is_set() else len(self._sent), count=self._count, errors=self._errors,
                        dropped=self._dropped, last=self._last)

    def drain_events(self):
        for _ in range(self._events.maxsize):
            try:
                yield self._events.get_nowait()
            except Empty:
                return

    def _run(self):
        sock = geoid = None
        dest = self.destination
        try:
            while not self._stop.is_set():
                try:
                    frozen, recording = self._jobs.get(timeout=0.1)
                except Empty:
                    continue
                try:
                    outcome = evaluate_target(frozen, dest)
                    if geoid is None:
                        geoid = self._geoid_factory()
                    if sock is None:
                        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                        sock.setblocking(False)
                    report, data = encode_report(outcome, geoid)
                    with self._lock:
                        if self._stop.is_set():
                            return
                        if sock.sendto(data, (dest.ip, dest.port)) != len(data):
                            raise OSError("Incomplete UDP datagram")
                        self._count += 1
                        self._last = report
                        self._state = "Sending"
                        self._sent.append(time.monotonic())
                        if recording:
                            try:
                                self._events.put_nowait(dict(
                                    measurement_id=outcome.measurement_id, pair_id=outcome.pair_id,
                                    method_id=outcome.method_id, solver_id=outcome.solver_id,
                                    solver_config_id=outcome.solver_config_id,
                                    detection_midpoint_monotonic_s=frozen.detection_midpoint_s,
                                    destination=[dest.ip, dest.port], packet=report))
                            except Full:
                                self._errors += 1
                                self._state = "TX history queue full"
                except Exception as exc:
                    with self._lock:
                        self._state = str(exc) or type(exc).__name__
                        if not isinstance(exc, Unavailable):
                            self._errors += 1
        finally:
            if sock is not None:
                sock.close()
