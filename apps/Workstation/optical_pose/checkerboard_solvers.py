"""Fixed-intrinsic stereo solvers from explicit board-metre/native-pixel evidence.

Board coordinates are an independent calibration-object frame, never NED:
[x_board, y_board, z_board] metres. The existing grid producer assigns x to
increasing inner-corner column, y to increasing row and z=0 on the board;
the right-handed board normal defines positive z. The first corner is origin.
OpenCV per-view poses map board -> optical RDF. The measured stereo contract is
X_right_RDF = R_right_from_left * X_left_RDF + t_right_from_left_m.
Only the supplied left NED pose anchors this relative result in the world.
"""
from __future__ import annotations

import math
import time
import uuid
from typing import Mapping

from Workstation.workstation_core.optical_pose import CameraPoseNed, OpticalPoseCandidate, PoseDofMask
from .geometry_values import _mask_observability, _payload_sha256
from .policy import _ALL_DOF


def _proper_rotation_mean(rotations):
    import numpy as np
    u, _s, vt = np.linalg.svd(np.sum(rotations, axis=0))
    correction = np.eye(3)
    correction[-1, -1] = np.linalg.det(u @ vt)
    return u @ correction @ vt


def _rotation_distance(first, second):
    import numpy as np
    return math.acos(float(np.clip((np.trace(first @ second.T) - 1.) / 2., -1., 1.)))


def solve_checkerboard_candidate(*, profile, priors, root: Mapping, solver_id: str) -> OpticalPoseCandidate:
    """Solve fixed-K,D stereo calibration or aggregate per-view board PnP.

    ``root`` owns per-view ``object_points_board_m``, ``image_points_left_px``
    and ``image_points_right_px`` arrays with identical point order. At least
    three board views are required for stereoCalibrate; per-view
    PnP variants permit one or more views. IPPE requires coplanar board points
    and rejects unresolved multiple-root ambiguity. Prior relative pose can
    resolve close reprojection alternatives only with an explicit margin and
    a recorded warning; it is not calibration truth.
    """
    import cv2
    import numpy as np

    allowed = {"stereo_fixed_intrinsics", "pnp_iterative", "pnp_sqpnp", "pnp_ippe"}
    if solver_id not in allowed:
        raise ValueError(f"unsupported Checkerboard solver_id: {solver_id}")
    if not isinstance(root, Mapping):
        raise ValueError("Checkerboard evidence must be an object")
    if str(root.get("object_frame", "board")) != "board":
        raise ValueError("Checkerboard object_frame must be board, not NED/camera")
    objects_raw = root.get("object_points_board_m")
    left_raw, right_raw = root.get("image_points_left_px"), root.get("image_points_right_px")
    if not all(isinstance(value, (tuple, list)) and len(value) for value in (objects_raw, left_raw, right_raw)):
        raise ValueError("Checkerboard requires nonempty per-view board and left/right pixel arrays")
    if len(objects_raw) != len(left_raw) or len(objects_raw) != len(right_raw):
        raise ValueError("Checkerboard per-view array counts differ")
    objects, lefts, rights = [], [], []
    for index, (obj, left, right) in enumerate(zip(objects_raw, left_raw, right_raw)):
        obj, left, right = np.asarray(obj, dtype=float), np.asarray(left, dtype=float), np.asarray(right, dtype=float)
        if obj.ndim != 2 or obj.shape[1] != 3 or len(obj) < 4:
            raise ValueError(f"view {index}: at least four board xyz metre points required")
        if left.shape != (len(obj), 2) or right.shape != left.shape:
            raise ValueError(f"view {index}: board/left/right correspondence counts differ")
        if not all(np.all(np.isfinite(value)) for value in (obj, left, right)):
            raise ValueError(f"view {index}: non-finite Checkerboard input")
        if np.linalg.matrix_rank(obj - np.mean(obj, axis=0), tol=1e-9) < 2:
            raise ValueError(f"view {index}: board points are collinear/degenerate")
        if solver_id == "pnp_ippe" and np.linalg.matrix_rank(obj - np.mean(obj, axis=0), tol=1e-8) != 2:
            raise ValueError("IPPE requires coplanar board points")
        for side, pixels in (("left", left), ("right", right)):
            camera = getattr(profile, side)
            if (np.any(pixels[:, 0] < 0.) or np.any(pixels[:, 0] > camera.width_px - 1)
                    or np.any(pixels[:, 1] < 0.) or np.any(pixels[:, 1] > camera.height_px - 1)):
                raise ValueError(f"view {index}: {side} native pixels outside image bounds")
        objects.append(obj)
        lefts.append(left)
        rights.append(right)
    cameras = (profile.left, profile.right)
    matrices = [np.asarray(camera.camera_matrix, dtype=float) for camera in cameras]
    distortions = [np.asarray(camera.distortion_coefficients, dtype=float) for camera in cameras]
    warnings = ["Left absolute NED pose remains the supplied anchor; only stereo relative R,t is measured",
                "object points are board-frame metres; native image points are u-right/v-down pixels",
                "K,D are fixed operating intrinsics; no intrinsic recalibration is performed"]
    per_view_errors = []
    if solver_id == "stereo_fixed_intrinsics":
        if len(objects) < 3:
            raise ValueError("stereo_fixed_intrinsics requires at least three board views")
        if (profile.left.width_px, profile.left.height_px) != (profile.right.width_px, profile.right.height_px):
            raise ValueError("stereo_fixed_intrinsics requires equal native image sizes")
        output = cv2.stereoCalibrate(
            [value.astype(np.float32) for value in objects],
            [value.astype(np.float32) for value in lefts],
            [value.astype(np.float32) for value in rights],
            matrices[0].copy(), distortions[0].copy(), matrices[1].copy(), distortions[1].copy(),
            (profile.left.width_px, profile.left.height_px),
            flags=cv2.CALIB_FIX_INTRINSIC,
            criteria=(cv2.TERM_CRITERIA_COUNT + cv2.TERM_CRITERIA_EPS, 100, 1e-10),
        )
        rms, relative_rotation, relative_translation = float(output[0]), output[5], output[6].reshape(3)
        if not math.isfinite(rms):
            raise ValueError("stereo calibration returned non-finite reprojection error")
        # Validate depths independently with the returned rig and per-view left
        # pose. No positive-depth assertion is inferred from solver success.
        for obj, pixels in zip(objects, lefts):
            ok, rvec, tvec = cv2.solvePnP(obj, pixels, matrices[0], distortions[0], flags=cv2.SOLVEPNP_ITERATIVE)
            if not ok:
                raise ValueError("stereo calibration left board pose validation failed")
            left_rotation, _ = cv2.Rodrigues(rvec)
            left_xyz = (left_rotation @ obj.T).T + tvec.reshape(3)
            right_xyz = (relative_rotation @ left_xyz.T).T + relative_translation
            if np.any(left_xyz[:, 2] <= 1e-8) or np.any(right_xyz[:, 2] <= 1e-8):
                raise ValueError("stereo calibration violates positive optical depth")
        per_view_errors.append(rms)
    else:
        flag = {"pnp_iterative": cv2.SOLVEPNP_ITERATIVE, "pnp_sqpnp": cv2.SOLVEPNP_SQPNP,
                "pnp_ippe": cv2.SOLVEPNP_IPPE}[solver_id]
        left_anchor = np.asarray(priors[0].rotation_ned_from_camera_rdf, dtype=float)
        right_anchor = np.asarray(priors[1].rotation_ned_from_camera_rdf, dtype=float)
        prior_rotation = right_anchor.T @ left_anchor
        prior_translation = right_anchor.T @ (np.asarray(priors[0].center_ned_m) - np.asarray(priors[1].center_ned_m))
        relative_rotations, relative_translations = [], []
        for obj, left_pixels, right_pixels in zip(objects, lefts, rights):
            roots = []
            for side, pixels in enumerate((left_pixels, right_pixels)):
                result = cv2.solvePnPGeneric(obj, pixels, matrices[side], distortions[side], flags=flag)
                side_roots = []
                if result[0]:
                    for rvec, tvec in zip(result[1], result[2]):
                        rotation, _ = cv2.Rodrigues(rvec)
                        translation = np.asarray(tvec).reshape(3)
                        xyz = (rotation @ obj.T).T + translation
                        if np.any(xyz[:, 2] <= 1e-8):
                            continue
                        projected, _ = cv2.projectPoints(obj, rvec, tvec, matrices[side], distortions[side])
                        error = float(np.sqrt(np.mean(np.sum((projected.reshape(-1, 2) - pixels) ** 2, axis=1))))
                        if math.isfinite(error):
                            side_roots.append((rotation, translation, error))
                if not side_roots:
                    raise ValueError("Checkerboard PnP has no finite positive-depth solution")
                roots.append(side_roots)
            alternatives = []
            for lrot, lt, lerr in roots[0]:
                for rrot, rt, rerr in roots[1]:
                    rotation = rrot @ lrot.T
                    translation = rt - rotation @ lt
                    error = math.hypot(lerr, rerr)
                    prior_distance = _rotation_distance(rotation, prior_rotation) + float(np.linalg.norm(translation - prior_translation)) / max(float(np.linalg.norm(prior_translation)), .1)
                    alternatives.append((error, prior_distance, rotation, translation))
            alternatives.sort(key=lambda value: (value[0], value[1]))
            best = alternatives[0]
            close = [value for value in alternatives if value[0] <= best[0] + max(1e-3, .05 * best[0])]
            # Distinct board roots can induce the same stereo rig; do not call
            # numerically identical R,t an ambiguity.
            distinct = []
            for value in close:
                if not any(_rotation_distance(value[2], row[2]) < 1e-6 and np.linalg.norm(value[3] - row[3]) < 1e-6 for row in distinct):
                    distinct.append(value)
            if len(distinct) > 1:
                distinct.sort(key=lambda value: value[1])
                if distinct[1][1] - distinct[0][1] < .01:
                    raise ValueError("Checkerboard multiple-root ambiguity unresolved by reprojection/prior")
                best = distinct[0]
                warnings.append("PnP multiple-root ambiguity resolved using prior relative pose; prior is not calibration truth")
            per_view_errors.append(best[0] / math.sqrt(2.))
            relative_rotations.append(best[2])
            relative_translations.append(best[3])
        relative_rotation = _proper_rotation_mean(relative_rotations)
        # All t vectors share right optical RDF coordinates. Equal-view mean
        # is explicit; robust outlier handling is not silently claimed here.
        relative_translation = np.mean(relative_translations, axis=0)
        warnings.append("per-view relative rotations use proper chordal SO(3) mean; translations use equal-view arithmetic mean")
    if not np.all(np.isfinite(relative_rotation)) or not np.all(np.isfinite(relative_translation)):
        raise ValueError("Checkerboard result is non-finite")
    if not np.allclose(relative_rotation.T @ relative_rotation, np.eye(3), atol=1e-7) or np.linalg.det(relative_rotation) < .999999:
        raise ValueError("Checkerboard result is not a proper rotation")
    if np.linalg.norm(relative_translation) <= 1e-8:
        raise ValueError("Checkerboard result has zero stereo baseline")
    left = priors[0]
    # Invert right<-left and anchor in NED: R_NED_right=R_NED_left Rrel^T,
    # Cright_NED=Cleft_NED - R_NED_right * t_right_from_left_RDF_m.
    right_rotation_ned = np.asarray(left.rotation_ned_from_camera_rdf) @ relative_rotation.T
    right_center_ned = np.asarray(left.center_ned_m) - right_rotation_ned @ relative_translation
    right = CameraPoseNed(tuple(tuple(float(v) for v in row) for row in right_rotation_ned), tuple(float(v) for v in right_center_ned))
    empty = PoseDofMask.from_names(())
    return OpticalPoseCandidate(
        candidate_id=f"checkerboard-{uuid.uuid4().hex}", method="checkerboard-stereo-solver",
        left_pose_ned=left, right_pose_ned=right, optimized_dofs=_ALL_DOF,
        observability=_mask_observability(_ALL_DOF),
        observability_by_side=(("left", _mask_observability(empty)), ("right", _mask_observability(_ALL_DOF))),
        input_hashes=(("operating_intrinsics_profile_sha256", profile.profile_sha256),
                      ("checkerboard_observation_sha256", _payload_sha256(dict(root))),
                      ("checkerboard_solver_id", solver_id)),
        quality_metrics=(("board_view_count", float(len(objects))),
                         ("reprojection_rmse_px", math.sqrt(sum(value * value for value in per_view_errors) / len(per_view_errors))),
                         ("baseline_m", float(np.linalg.norm(relative_translation)))),
        warnings=tuple(dict.fromkeys(warnings)), created_utc_ns=time.time_ns(),
    )
