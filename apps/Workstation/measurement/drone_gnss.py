"""Method-specific Drone GNSS profile adapter; no widgets or mutable owners.

Stored camera orientations map optical RDF -> one declared world NED frame.
Stereo geometry maps left RDF -> right RDF in metres. Runtime never reads a
Drone GT track, changes global K,D, or relabels a saved lag as synchronization.
"""
from __future__ import annotations

import json
from collections.abc import Mapping

from Workstation.workstation_core.calibration import (
    CameraIntrinsics, CheckerboardConfig, StereoExtrinsics, StereoIntrinsicsResult,
)
from Workstation.workstation_core.measurement_methods import (
    DRONE_GNSS_CALIBRATED, MeasurementMethodStatus, MEASUREMENT_POSE_DOFS,
)
from Workstation.workstation_core.optical_pose import CameraPoseNed

SCHEMA = "drone-gnss-calibration-v1"
SOLVER = "fixed_center_joint"


def detached_profile(value: object) -> dict | None:
    """Use the profile owner's single validator; never retain its mutable mapping."""
    if value is None:
        return None
    from Workstation.workstation_core.drone_gnss_calibration import validate_profile
    def plain(v):
        if isinstance(v, Mapping):
            return {str(k): plain(item) for k, item in v.items()}
        if isinstance(v, (tuple, list)):
            return [plain(item) for item in v]
        return v
    row = validate_profile(plain(value))
    for name in ("solver_config_id", "solver_run_id", "observation_set_id"):
        if not isinstance(row.get(name), str) or not row[name] or row[name] != row[name].strip():
            raise ValueError(f"Drone GNSS calibration {name} is required")
    return row


def camera_pose(profile: Mapping, side: str) -> CameraPoseNed:
    c = profile["cameras"][side]
    return CameraPoseNed(tuple(tuple(float(v) for v in r) for r in c["rotation_ned_from_camera_rdf"]),
                         tuple(float(v) for v in c["center_ned_m"]))


def profile_intrinsics(profile: Mapping, *, validate: bool = True) -> StereoIntrinsicsResult:
    p = detached_profile(profile) if validate else profile
    def camera(side):
        c = p["cameras"][side]
        return CameraIntrinsics(c["width_px"], c["height_px"],
            [[float(v) for v in r] for r in c["camera_matrix"]],
            [float(v) for v in c["distortion_coefficients"]], 0.0, 0)
    st = p["stereo"]
    return StereoIntrinsicsResult(camera("left"), camera("right"), CheckerboardConfig(0, 0, 0.0),
        StereoExtrinsics([[float(v) for v in r] for r in st["rotation_left_to_right"]],
                         [float(v) for v in st["translation_left_to_right_m"]], 0.0, 0),
        calibration_quality={"state": "ESTIMATED", "method_id": DRONE_GNSS_CALIBRATED,
                             "profile_id": p["profile_id"], "profile_sha256": p["profile_sha256"]})


def applicability(profile: Mapping, evidence: Mapping | None) -> tuple[tuple[str, ...], tuple[str, ...]]:
    reasons = []; warnings = ["Drone GNSS calibration is ESTIMATED", "saved timing offsets are session estimates; not applied to live pair timestamps"]
    evidence = evidence if isinstance(evidence, Mapping) else {}
    for side in ("left", "right"):
        c = profile["cameras"][side]
        actual = evidence.get(side)
        actual = actual if isinstance(actual, Mapping) else {}
        for declared, seen in (("width_px", "frame_width_px"), ("height_px", "frame_height_px")):
            value = actual.get(seen, actual.get(declared))
            if value is None:
                reasons.append(f"{side}: native frame resolution unknown")
            elif int(value) != c[declared]:
                reasons.append(f"{side}: calibrated native frame resolution mismatch")
        expected_serial = str(c.get("camera_serial") or "")
        actual_serial = str(actual.get("camera_serial") or "")
        if expected_serial and actual_serial and expected_serial != actual_serial:
            reasons.append(f"{side}: calibrated camera serial mismatch")
        elif not expected_serial or not actual_serial:
            warnings.append(f"{side}: calibrated camera identity not fully verified")
        expected_zoom = c.get("zoom_index"); actual_zoom = actual.get("zoom_index")
        if expected_zoom is not None and actual_zoom is not None and expected_zoom != actual_zoom:
            reasons.append(f"{side}: calibrated zoom mismatch")
        elif expected_zoom is None or actual_zoom is None:
            warnings.append(f"{side}: calibrated zoom not fully verified")
    return tuple(reasons), tuple(warnings)


def profile_status(profile: object, evidence: Mapping | None) -> MeasurementMethodStatus:
    if profile is None:
        return MeasurementMethodStatus(DRONE_GNSS_CALIBRATED, "drone-gnss:missing", False,
            reasons=("Drone GNSS calibration profile not loaded",))
    try:
        p = detached_profile(profile)
        reasons, warnings = applicability(p, evidence)
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        return MeasurementMethodStatus(DRONE_GNSS_CALIBRATED, "drone-gnss:invalid", False,
            reasons=(f"Drone GNSS calibration profile invalid: {exc}",))
    return MeasurementMethodStatus(method_id=DRONE_GNSS_CALIBRATED,
        instance_id=f"drone-gnss:{p['profile_sha256']}", ready=not reasons,
        reasons=reasons, profile_id=p["profile_id"], geometry_sha256=p["profile_sha256"],
        observed_dofs=MEASUREMENT_POSE_DOFS,
        component_sources=tuple((f"{side}.{dof}", f"profile:{p['profile_id']}")
                                for side in ("left", "right") for dof in MEASUREMENT_POSE_DOFS),
        warnings=warnings, solver_id=SOLVER, solver_config_id=p["solver_config_id"],
        solver_run_id=p["solver_run_id"], observation_set_id=p["observation_set_id"],
        pose_solution_id=p["profile_id"])


def pose_evidence(profile: Mapping) -> dict:
    p = detached_profile(profile)
    return {"schema": "measurement-optical-pose-evidence-v1",
        "profile_id": p["profile_id"], "profile_sha256": p["profile_sha256"],
        "solver_id": SOLVER, "solver_config_id": p["solver_config_id"],
        "target_origin_model": "drone_gnss_calibration_local_ned",
        "left_role": "gnss_fixed_calibrated_camera", "right_role": "gnss_fixed_calibrated_camera",
        "left_pose": dict(p["cameras"]["left"]), "right_pose": dict(p["cameras"]["right"]),
        "R_right_from_left_rdf": p["stereo"]["rotation_left_to_right"],
        "t_right_from_left_rdf_m": p["stereo"]["translation_left_to_right_m"],
        "timing": {**dict(p["timing"]), "runtime_offsets_applied": False, "runtime_state": "RECHECK_REQUIRED"},
        "translation_source": "calibration_fixed_gnss_antenna_proxy"}


def selected_profile(*, frozen_declared: bool, frozen_inputs: Mapping | None, live_reader):
    """A declared frozen run may never fall back to a newer active file."""
    if frozen_declared:
        rows = frozen_inputs if isinstance(frozen_inputs, Mapping) else {}
        row = rows.get(DRONE_GNSS_CALIBRATED)
        if not isinstance(row, Mapping) or row.get('kind') == 'missing_draft':
            return None
        if row.get('kind') != 'drone_gnss_calibration_bundle' or not isinstance(row.get('profile'), Mapping):
            raise ValueError(str(row.get('profile_error') or 'frozen Drone GNSS profile is invalid'))
        return detached_profile(row['profile'])
    return detached_profile(live_reader())


def detection_evidence(left, right) -> dict:
    """Keep source native raster and camera identity, without changing clocks."""
    def value(sample, name, default=None):
        return sample.get(name, default) if isinstance(sample, Mapping) else getattr(sample, name, default)
    result = {}
    for side, sample in (('left', left), ('right', right)):
        meta = value(sample, 'timestamp_metadata_items', ())
        meta = dict(meta) if isinstance(meta, (Mapping, tuple, list)) else {}
        width = meta.get('native_width', value(sample, 'width_px'))
        height = meta.get('native_height', value(sample, 'height_px'))
        result[side] = {'frame_width_px': width, 'frame_height_px': height,
                        'camera_serial': meta.get('camera_serial') or meta.get('device_serial') or '',
                        'zoom_index': meta.get('capture_zoom_index', meta.get('zoom_index'))}
    return result
