"""One calibration detection consumer over existing camera lifecycle ports.

No camera/Qt/recording owner is imported. A passive consumer never changes an
already-running detector. An active consumer restores only its own mode request;
later operator intent or Measurement/recording takeover cancels that permission.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, Mapping


@dataclass(frozen=True)
class CalibrationDetectionPorts:
    read_state: Callable[[], Mapping]
    start_detection: Callable[[], bool]
    restore_preview: Callable[[], bool]
    stop_owned_streams: Callable[[], bool]


class CalibrationDetectionConsumer:
    def __init__(self, ports: CalibrationDetectionPorts):
        self.ports = ports
        self._lease: dict | None = None
        self._last_release = ""

    @property
    def owns_detection_start(self) -> bool:
        return bool(self._lease and not self._lease["passive"] and self._lease["restore_allowed"])

    def external_intent(self, action: str) -> None:
        if self._lease is not None:
            self._lease["restore_allowed"] = False
            self._lease["invalidated_by"] = str(action)

    def snapshot(self) -> dict:
        state = dict(self.ports.read_state())
        lease = self._lease
        if lease is None:
            return {"state": "IDLE", "active": False, "owner_token": "", "last_release": self._last_release}
        live = bool(state.get("camera_connected") and state.get("detection_enabled")
                    and state.get("both_detection_streams"))
        phase = ("STARTING" if state.get("pending_start") else "CLOCK_TRANSITION" if state.get("stus_active")
                 else "LIVE" if live else "INPUT_UNAVAILABLE")
        return {"state": phase, "active": True, "owner_token": lease["token"],
                "passive": lease["passive"], "prior_mode": lease["prior_mode"],
                "restore_allowed": lease["restore_allowed"], "invalidated_by": lease.get("invalidated_by", ""),
                "run_state": str(state.get("run_state", "IDLE")),
                "measurement_started": False, "recording_started": False}

    def acquire(self, owner_token: str) -> dict:
        if not isinstance(owner_token, str) or not owner_token.strip() or owner_token != owner_token.strip():
            raise ValueError("a nonempty calibration owner token is required")
        if self._lease is not None:
            if self._lease["token"] != owner_token:
                raise RuntimeError("another calibration detection consumer is active")
            return self.snapshot()
        state = dict(self.ports.read_state())
        run = str(state.get("run_state", "IDLE")).upper()
        if state.get("shutdown"):
            raise RuntimeError("camera lifecycle is shutting down")
        if run in {"QUEUED", "STARTING", "STOPPING"}:
            raise RuntimeError("Measurement is transitioning; wait before calibration")
        if state.get("pending_start") or state.get("stus_active") or state.get("busy_reason"):
            raise RuntimeError(str(state.get("busy_reason") or "camera start, reconfiguration or STUS is active"))
        live_detection = bool(state.get("camera_connected") and state.get("detection_enabled")
                              and state.get("both_detection_streams"))
        if run == "RUNNING" and not live_detection:
            raise RuntimeError("running Measurement does not have a stable detector to observe")
        if state.get("manual_recording") or (state.get("recording_active") and run != "RUNNING"):
            raise RuntimeError("recording owns the camera mode; calibration cannot replace it")
        if state.get("partial_streams") and not live_detection:
            raise RuntimeError("left/right camera mode is partial; reconnect both before calibration")
        prior = "detection" if live_detection else "preview" if state.get("camera_connected") else "disconnected"
        self._lease = {"token": owner_token, "passive": live_detection,
                       "prior_mode": prior, "restore_allowed": True}
        if not live_detection:
            try:
                accepted = self.ports.start_detection()
            except BaseException:
                self._lease = None
                raise
            if not accepted:
                self._lease = None
                raise RuntimeError("calibration detection start was rejected")
        return self.snapshot()

    def release(self, owner_token: str) -> dict:
        if self._lease is None:
            return self.snapshot()
        if owner_token != self._lease["token"]:
            raise RuntimeError("calibration detection owner token mismatch")
        lease = self._lease
        current = dict(self.ports.read_state())
        self._lease = None
        run = str(current.get("run_state", "IDLE")).upper()
        # Never undo another consumer's active mode or an explicit later action.
        protected = bool(lease["passive"] or not lease["restore_allowed"] or current.get("shutdown")
                         or run in {"QUEUED", "STARTING", "RUNNING", "STOPPING"}
                         or current.get("recording_active") or current.get("manual_recording")
                         or current.get("stus_active") or current.get("busy_reason"))
        if protected:
            self._last_release = "left_current_camera_mode_unchanged"
        elif lease["prior_mode"] == "preview":
            self._last_release = "preview_restore_requested" if self.ports.restore_preview() else "preview_restore_rejected"
        else:
            self._last_release = "owned_camera_stop_complete" if self.ports.stop_owned_streams() else "owned_camera_stop_pending"
        return self.snapshot()
