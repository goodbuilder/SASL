"""Pure estimators over an explicit stationary, mounted camera-pose window.

Inputs are optical-center NED [North, East, Down] metres and rotations
R_NED<-camera_optical_RDF (RDF=[Right, Down, Forward]). Mount conversion,
GPS-to-local conversion and time association belong to the producer. This
module never reads telemetry, assumes a body mount, or uses ground truth.

Root example (matrix/center values are explicit producer data)::

    {"schema": SENSOR_WINDOW_SCHEMA, "position_frame": "local_ned",
     "position_unit": "m", "position_axis_order": ["north", "east", "down"],
     "orientation_frame": SENSOR_ORIENTATION_FRAME,
     "camera_axis_order": ["right", "down", "forward"],
     "origin_id": "capture-origin", "timestamp_basis": "host_monotonic_ns",
     "stationary": True, "samples": [
       {"sample_id": "sample-1", "timestamp_ns": 1000000000,
        "left": {"rotation_ned_from_camera_rdf": R_left, "center_ned_m": C_left},
        "right": {"rotation_ned_from_camera_rdf": R_right, "center_ned_m": C_right}}]}

Means need at least three samples. Baseline-yaw additionally requires root
``yaw90_contract=SENSOR_YAW90_CONTRACT``, ``yaw90_offset_deg`` +/-90 and each
row's ``baseline_ned_m=C_right-C_left``. A batch producer attaches the admitted
``operating_intrinsics_profile_sha256`` and ``prior_pose_sha256``; the latter
hashes {left: _pose_mapping(priors[0]), right: _pose_mapping(priors[1])}. The
caller must establish that the declared origin and admitted priors agree;
numeric poses do not carry a geodetic origin identity themselves.
"""
from __future__ import annotations

import math
import time
import uuid
from collections.abc import Mapping

from Workstation.workstation_core.optical_pose import (
    CameraPoseNed, OpticalPoseCandidate, pose_parameters_from_camera_pose,
)
from Workstation.workstation_core.measurement_methods import (
    PIXHAWK_RTK_LIVE, PIXHAWK_RP_GPS_BASELINE_YAW,
)
from .geometry_values import _mask_observability, _payload_sha256, _pose_mapping
from .policy import _ALL_DOF

SENSOR_WINDOW_SCHEMA = "workstation-camera-pose-window-v1"
SENSOR_ORIENTATION_FRAME = "ned_from_camera_optical_rdf"
SENSOR_YAW90_CONTRACT = "virtual_camera_forward_yaw=atan2(east,north)+yaw90_offset_deg"
SENSOR_SOLVERS = {
    PIXHAWK_RTK_LIVE: ("raw_latest", "so3_mean", "robust_so3_mean"),
    PIXHAWK_RP_GPS_BASELINE_YAW: (
        "raw_latest", "baseline_vector_mean", "robust_baseline_vector_mean",
    ),
}


def _number(value, name):
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)


def _threshold(root, name, default):
    value = _number(root.get(name, default), name)
    if value <= 0:
        raise ValueError(f"{name} must be positive")
    return value


def _read_window(root, minimum):
    if not isinstance(root, Mapping) or root.get("schema") != SENSOR_WINDOW_SCHEMA:
        raise ValueError(f"sensor window requires schema={SENSOR_WINDOW_SCHEMA}")
    declarations = {
        "position_frame": "local_ned", "position_unit": "m",
        "orientation_frame": SENSOR_ORIENTATION_FRAME,
    }
    for key, expected in declarations.items():
        if root.get(key) != expected:
            raise ValueError(f"sensor window requires {key}={expected}")
    if tuple(root.get("position_axis_order", ())) != ("north", "east", "down"):
        raise ValueError("position_axis_order must be north,east,down")
    if tuple(root.get("camera_axis_order", ())) != ("right", "down", "forward"):
        raise ValueError("camera_axis_order must be right,down,forward")
    if root.get("timestamp_basis") not in {"host_monotonic_ns", "unix_utc_ns"}:
        raise ValueError("timestamp_basis must be host_monotonic_ns or unix_utc_ns")
    origin = root.get("origin_id")
    if not isinstance(origin, str) or not origin.strip() or origin != origin.strip():
        raise ValueError("sensor window requires a non-empty trimmed origin_id")
    rows = root.get("samples")
    if not isinstance(rows, (tuple, list)) or len(rows) < minimum:
        raise ValueError(f"sensor window requires at least {minimum} paired samples")
    parsed = []
    seen = set()
    previous = -1
    for index, row in enumerate(rows):
        if not isinstance(row, Mapping):
            raise ValueError(f"samples[{index}] must be a mapping")
        if row.get("origin_id", origin) != origin:
            raise ValueError("all camera samples must use the declared local NED origin")
        sample_id = row.get("sample_id")
        if not isinstance(sample_id, str) or not sample_id.strip() or sample_id != sample_id.strip() or sample_id in seen:
            raise ValueError("sample_id must be non-empty, trimmed and unique")
        stamp = row.get("timestamp_ns")
        if isinstance(stamp, bool) or not isinstance(stamp, int) or stamp < 0 or stamp <= previous:
            raise ValueError("timestamp_ns must be a non-negative strictly increasing integer")
        previous = stamp
        seen.add(sample_id)
        poses = []
        for side in ("left", "right"):
            values = row.get(side)
            if not isinstance(values, Mapping):
                raise ValueError(f"samples[{index}].{side} requires a mounted camera pose")
            try:
                pose = CameraPoseNed(values["rotation_ned_from_camera_rdf"], values["center_ned_m"])
            except KeyError as exc:
                raise ValueError(f"samples[{index}].{side} requires optical RDF->NED rotation and NED center") from exc
            poses.append(pose)
        parsed.append((sample_id, stamp, poses[0], poses[1], row))
    return tuple(parsed)


def _mean_rotation(rotations):
    """Intrinsic SO(3) mean via tangent residuals in radians, without Euler averaging."""
    import numpy as np
    from scipy.spatial.transform import Rotation
    current = rotations[0]
    for _ in range(100):
        step = np.mean((current.inv() * rotations).as_rotvec(), axis=0)
        if float(np.linalg.norm(step)) < 1e-12:
            return current
        current = current * Rotation.from_rotvec(step)
    raise ValueError("SO(3) mean did not converge; window may cross an ambiguous rotation branch")


def _rotation_medoid(rotations):
    import numpy as np
    distances = np.asarray([(row.inv() * rotations).magnitude() for row in rotations])
    return rotations[int(np.argmin(np.sum(distances, axis=1)))]


def solve_sensor_pose_candidate(*, priors, root, method_id, solver_id):
    """Return one complete stereo pose from explicit, already-mounted samples.

    Means require a stationary declaration and >=3 paired samples. Robust
    variants gate geodesic rotation residuals (degrees), right-minus-left NED
    baseline and left optical-center distances (metres) about medoids; at
    least three and a strict majority must survive the joint gate. Baseline
    yaw uses only an explicit optical baseline plus an explicit +/-90 branch.
    """
    import numpy as np
    from scipy.spatial.transform import Rotation

    if method_id not in SENSOR_SOLVERS or solver_id not in SENSOR_SOLVERS[method_id]:
        raise ValueError(f"unsupported sensor method/solver: {method_id}/{solver_id}")
    if not isinstance(priors, (tuple, list)) or len(priors) != 2 or not all(isinstance(row, CameraPoseNed) for row in priors):
        raise TypeError("priors must contain left/right CameraPoseNed values; missing samples never use prior fallback")
    raw = solver_id == "raw_latest"
    rows = _read_window(root, 1 if raw else 3)
    input_hashes = [("sensor_window_sha256", _payload_sha256(root)),
                    ("sensor_origin_id_sha256", _payload_sha256({"origin_id": root["origin_id"]}))]
    for name in ("operating_intrinsics_profile_sha256", "prior_pose_sha256"):
        supplied = root.get(name)
        if supplied is None:
            continue
        if not isinstance(supplied, str) or len(supplied) != 64 or any(char not in "0123456789abcdef" for char in supplied):
            raise ValueError(f"{name} must be lowercase SHA-256 hex")
        if name == "prior_pose_sha256" and supplied != _payload_sha256({
                "left": _pose_mapping(priors[0]), "right": _pose_mapping(priors[1])}):
            raise ValueError("prior_pose_sha256 does not match the admitted left/right priors")
        input_hashes.append((name, supplied))
    if not raw and root.get("stationary") is not True:
        raise ValueError("mean sensor solvers require stationary=True for the camera rig")
    rotation_gate_deg = _threshold(root, "rotation_outlier_threshold_deg", 5.0)
    baseline_gate_m = _threshold(root, "baseline_outlier_threshold_m", 0.5)
    center_gate_m = _threshold(root, "center_outlier_threshold_m", 0.5)
    rotations = {
        side: Rotation.from_matrix(np.asarray([getattr(row[index], "rotation_ned_from_camera_rdf") for row in rows]))
        for side, index in (("left", 2), ("right", 3))
    }
    centers = {side: np.asarray([row[index].center_ned_m for row in rows])
               for side, index in (("left", 2), ("right", 3))}
    baselines = centers["right"] - centers["left"]
    baseline_yaw = method_id == PIXHAWK_RP_GPS_BASELINE_YAW
    offset = None
    if baseline_yaw:
        if root.get("yaw90_contract") != SENSOR_YAW90_CONTRACT:
            raise ValueError("baseline yaw requires explicit virtual-camera yaw90_contract")
        offset = _number(root.get("yaw90_offset_deg"), "yaw90_offset_deg")
        if offset not in (-90., 90.):
            raise ValueError("yaw90_offset_deg must be exactly -90 or +90; branch selection is producer-owned")
        for index, row in enumerate(rows):
            explicit = row[4].get("baseline_ned_m")
            if not isinstance(explicit, (tuple, list)) or len(explicit) != 3:
                raise ValueError("baseline yaw requires explicit optical right-minus-left baseline_ned_m")
            value = np.asarray([_number(item, "baseline_ned_m") for item in explicit])
            if not np.allclose(value, baselines[index], rtol=0, atol=1e-8):
                raise ValueError("optical baseline_ned_m disagrees with right-minus-left NED camera centers")
    keep = np.zeros(len(rows), dtype=bool) if raw else np.ones(len(rows), dtype=bool)
    if raw:
        keep[-1] = True
    elif solver_id.startswith("robust_"):
        for rotation in rotations.values():
            keep &= np.degrees((_rotation_medoid(rotation).inv() * rotation).magnitude()) <= rotation_gate_deg
        for values, threshold in ((baselines, baseline_gate_m), (centers["left"], center_gate_m)):
            medoid = values[int(np.argmin(np.sum(np.linalg.norm(values[:, None] - values[None, :], axis=2), axis=1)))]
            keep &= np.linalg.norm(values - medoid, axis=1) <= threshold
        if int(keep.sum()) < max(3, len(rows) // 2 + 1):
            raise ValueError("robust sensor window has insufficient joint inliers (>=3 and strict majority required)")
    left_center = np.mean(centers["left"][keep], axis=0)
    baseline = np.mean(baselines[keep], axis=0)
    if float(np.linalg.norm(baseline)) <= 1e-9:
        raise ValueError("optical camera baseline is zero after window estimation")
    output_centers = {"left": left_center, "right": left_center + baseline}
    outputs = {}
    quality = [("sample_count", float(len(rows))), ("inlier_count", float(keep.sum())),
               ("window_duration_s", (rows[-1][1] - rows[0][1]) / 1e9)]
    for side in ("left", "right"):
        mean = rotations[side][-1] if raw else _mean_rotation(rotations[side][keep])
        pose = rows[-1][2 if side == "left" else 3] if raw else CameraPoseNed(mean.as_matrix(), output_centers[side])
        if baseline_yaw:
            horizontal = math.hypot(float(baseline[0]), float(baseline[1]))
            if horizontal <= 1e-9:
                raise ValueError("baseline yaw is undefined for a vertical/zero horizontal optical baseline")
            parameters = pose_parameters_from_camera_pose(pose)
            yaw_deg = math.degrees(math.atan2(float(baseline[1]), float(baseline[0]))) + offset
            pose = CameraPoseNed.from_virtual_frd_rpy_deg(center_ned_m=output_centers[side],
                roll_deg=parameters.roll_deg, pitch_deg=parameters.pitch_deg, yaw_deg=yaw_deg)
        outputs[side] = pose
        output_rotation = Rotation.from_matrix(np.asarray(pose.rotation_ned_from_camera_rdf))
        residual_deg = np.degrees((output_rotation.inv() * rotations[side]).magnitude())
        quality.extend(((f"{side}_rotation_rms_deg", float(np.sqrt(np.mean(residual_deg[keep] ** 2)))),
                        (f"{side}_rotation_all_sample_rms_deg", float(np.sqrt(np.mean(residual_deg ** 2))))))
    quality.append(("baseline_inlier_rms_m", float(np.sqrt(np.mean(np.sum((baselines[keep] - baseline) ** 2, axis=1))))))
    config = {"method_id": method_id, "solver_id": solver_id,
              "rotation_outlier_threshold_deg": rotation_gate_deg,
              "baseline_outlier_threshold_m": baseline_gate_m, "center_outlier_threshold_m": center_gate_m,
              "yaw90_offset_deg": offset}
    run_id = f"sensor-run-{uuid.uuid4().hex}"
    return OpticalPoseCandidate(
        candidate_id=f"sensor-pose-{uuid.uuid4().hex}",
        method="sensor/baseline-yaw90" if baseline_yaw else "sensor/pixhawk-rtk",
        left_pose_ned=outputs["left"], right_pose_ned=outputs["right"],
        optimized_dofs=_ALL_DOF, observability=_mask_observability(_ALL_DOF),
        source_observation_ids=tuple(row[0] for row, used in zip(rows, keep) if used),
        input_hashes=tuple(input_hashes),
        quality_metrics=tuple(quality),
        warnings=(f"sensor window: {root['timestamp_basis']} [{rows[0][1]}, {rows[-1][1]}]; used {int(keep.sum())}/{len(rows)} paired samples",
                  f"local NED origin={root['origin_id']}; centers m; R_NED<-camera_optical_RDF; mount already applied by producer",
                  "stationary-window estimator; runtime sensor evidence, not ground truth",
                  "do not compare or combine different local origins; producer must bind origin_id to admitted prior_pose_sha256"),
        created_utc_ns=time.time_ns(), solver_id=solver_id,
        solver_config_id=_payload_sha256(config), solver_run_id=run_id,
        observation_set_id=_payload_sha256(root),
    )


__all__ = ["SENSOR_WINDOW_SCHEMA", "SENSOR_ORIENTATION_FRAME", "SENSOR_YAW90_CONTRACT",
           "SENSOR_SOLVERS", "solve_sensor_pose_candidate"]
