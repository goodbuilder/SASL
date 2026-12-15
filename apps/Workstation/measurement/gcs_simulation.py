"""Manual fixed/Drone Pixhawk test reports. No recording or live measurement input."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from ipaddress import IPv4Address
import socket
import time

from Workstation.measurement.gcs import Unavailable, encode_position
from Workstation.workstation_core.geoid import finite_number, geographic_degrees


@dataclass(frozen=True)
class TestReportSettings:
    ip: str
    port: int
    source: str
    latitude_deg: float
    longitude_deg: float
    altitude_msl_m: float
    score: float
    target: str
    rate_hz: int

    def __post_init__(self):
        IPv4Address(self.ip)
        if type(self.port) is not int or not 1 <= self.port <= 65535:
            raise ValueError("Invalid UDP port")
        if self.source not in ("fixed", "pixhawk"):
            raise ValueError("Choose a test source")
        if type(self.rate_hz) is not int or not 1 <= self.rate_hz <= 50:
            raise ValueError("Choose a test frequency between 1 and 50 Hz")
        encode_position(self.latitude_deg, self.longitude_deg, self.altitude_msl_m, self.score, self.target)


def drone_position(row):
    """Decoded GLOBAL_POSITION_INT in WGS84 degrees and MSL metres."""
    lat, lon = geographic_degrees(row["mavlink_global_latitude_deg"], row["mavlink_global_longitude_deg"])
    return lat, lon, finite_number(row["mavlink_global_altitude_m"])


class GcsTestSession:
    """Driven by a Qt timer. Only nonblocking sends to the operator's destination."""

    def __init__(self, settings):
        self.settings = settings
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setblocking(False)
        self.sent = deque(maxlen=100)
        self.count = self.errors = 0
        self.last = self.last_sample = None
        self.state = "Ready"

    def tick(self, drone_row=None):
        if self.sock is None:
            return
        s = self.settings
        try:
            if s.source == "fixed":
                position = s.latitude_deg, s.longitude_deg, s.altitude_msl_m
            else:
                if not drone_row:
                    raise Unavailable("Waiting for Drone GLOBAL_POSITION_INT")
                sample = finite_number(drone_row["sample_app_timestamp_s"])
                if not 0 <= time.monotonic() - sample <= 1.0:
                    raise Unavailable("Drone position expired")
                if self.last_sample is not None and sample <= self.last_sample:
                    return
                self.last_sample = sample
                position = drone_position(drone_row)
            report, data = encode_position(*position, s.score, s.target)
            if self.sock.sendto(data, (s.ip, s.port)) != len(data):
                raise OSError("Incomplete UDP datagram")
            self.last = report
            self.sent.append(time.monotonic())
            self.count += 1
            self.state = "Sent"
        except Unavailable as exc:
            self.state = str(exc)
        except (KeyError, TypeError, ValueError, OverflowError, OSError) as exc:
            self.errors += 1
            self.state = f"Error · {exc}"

    def snapshot(self):
        now = time.monotonic()
        while self.sent and self.sent[0] < now - 1:
            self.sent.popleft()
        return dict(state=f"TEST · {self.state}", rate=len(self.sent) if self.sock else 0,
                    count=self.count, errors=self.errors, dropped=0, last=self.last, history_errors=0)

    def stop(self):
        if self.sock is not None:
            self.sock.close()
            self.sock = None
            if self.state == "Sent":
                self.state = "Stopped"
