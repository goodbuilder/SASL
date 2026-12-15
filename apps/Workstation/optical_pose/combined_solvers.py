"""Compose or equally fuse explicitly admitted same-origin pose candidates.

Centers are local world NED [North, East, Down] metres. Rotations map optical
RDF to NED. The adapter must admit candidates sharing the same explicit
prior poses (and thus the same declared local origin); this module performs
no file, controller, live-state or UI access. Equal weights are descriptive,
not covariance estimates, and do not imply independent evidence.
"""
from __future__ import annotations

import time
import uuid
from collections.abc import Mapping, Sequence

from Workstation.workstation_core.optical_pose import (
    CameraPoseNed, OpticalPoseCandidate, PoseDofMask, apply_selected_dofs,
    pose_parameters_from_camera_pose,
)
from .candidates import _candidate_mapping
from .geometry_values import _mask_observability, _payload_sha256

_ROTATION = frozenset(("roll_deg", "pitch_deg", "yaw_deg"))
_TRANSLATION = ("north_m", "east_m", "down_m")
COMBINED_SOLVERS = ("explicit_dof_selection", "so3_equal_weight")


def _selected_source_dofs(candidate, candidate_dofs):
    override = candidate_dofs.get(candidate.candidate_id)
    if override is None:
        selected = candidate.optimized_dofs.selected_names
    else:
        if isinstance(override, str) or not isinstance(override, (tuple, list)):
            raise ValueError(f"candidate_dofs[{candidate.candidate_id}] must be a DOF list")
        selected = tuple(str(name) for name in override)
        if len(set(selected)) != len(selected):
            raise ValueError(f"candidate_dofs[{candidate.candidate_id}] contains duplicate DOF")
        unknown = set(selected) - set(candidate.optimized_dofs.selected_names)
        if unknown:
            raise ValueError(f"candidate_dofs[{candidate.candidate_id}] selects DOF this candidate did not optimize: " + ", ".join(sorted(unknown)))
    side_observable = {side: dict(values) for side, values in candidate.observability_by_side}
    unavailable = [name for name in selected if not all(side_observable[side].get(name, False) for side in ("left", "right"))]
    if unavailable:
        raise ValueError(f"candidate {candidate.candidate_id} axes are not observable on both sides: " + ", ".join(unavailable))
    return tuple(selected)


def _mean_rotation(rotations):
    """Equal chordal mean on SO(3); never average Euler angles."""
    import numpy as np
    matrix = np.mean(np.asarray(rotations, dtype=float), axis=0)
    u, singular, vt = np.linalg.svd(matrix)
    determinant = float(np.linalg.det(u @ vt))
    # The closest proper rotation is nonunique for rank < 2, or a tied
    # smallest singular value in the reflection case. Do not choose a branch.
    if singular[1] <= 1.e-10 or (determinant < 0. and abs(singular[1] - singular[2]) <= 1.e-10):
        raise ValueError("SO(3) source rotations have an ambiguous equal-weight mean")
    rotation = u @ np.diag((1., 1., determinant)) @ vt
    return tuple(tuple(float(value) for value in row) for row in rotation)


def solve_combined_candidate(
    *, candidates: Sequence[OpticalPoseCandidate],
    priors: tuple[CameraPoseNed, CameraPoseNed],
    candidate_dofs: Mapping[str, Sequence[str]] | None = None,
    solver_id: str = "explicit_dof_selection",
) -> OpticalPoseCandidate:
    """Return selected observable DOFs, preserving all unselected prior DOFs.

    ``explicit_dof_selection`` composes nonoverlapping DOFs as before.
    ``so3_equal_weight`` fuses full observable rotations on SO(3) and
    independently averages each selected NED center component in metres.
    Source candidates must be explicitly selected and admitted by the caller
    against the same prior/origin; no automatic candidate mixing occurs.
    """
    candidates = tuple(candidates)
    if len(candidates) < 2 or len({candidate.candidate_id for candidate in candidates}) != len(candidates):
        raise ValueError("combined pose requires at least two explicitly selected compatible candidate IDs")
    if solver_id not in COMBINED_SOLVERS:
        raise ValueError(f"unknown Combined solver: {solver_id}")
    if len(priors) != 2 or not all(isinstance(pose, CameraPoseNed) for pose in priors):
        raise TypeError("combined prior must contain left/right CameraPoseNed")
    candidate_dofs = candidate_dofs or {}
    unknown_ids = set(candidate_dofs) - {candidate.candidate_id for candidate in candidates}
    if unknown_ids:
        raise ValueError("candidate_dofs contains unselected candidate IDs: " + ", ".join(sorted(unknown_ids)))
    selections = [(candidate, _selected_source_dofs(candidate, candidate_dofs)) for candidate in candidates]
    profiles = {dict(candidate.input_hashes).get("operating_intrinsics_profile_sha256", "") for candidate in candidates} - {""}
    if len(profiles) > 1:
        raise ValueError("combined candidates were solved with different operating K,D profiles")
    used = set()
    if solver_id == "explicit_dof_selection":
        parameters = [pose_parameters_from_camera_pose(prior) for prior in priors]
        for candidate, selected in selections:
            overlap = used.intersection(selected)
            if overlap:
                raise ValueError("combined candidates optimize overlapping DOF: " + ", ".join(sorted(overlap)))
            used.update(selected)
            mask = PoseDofMask.from_names(selected)
            for side, pose in enumerate((candidate.left_pose_ned, candidate.right_pose_ned)):
                parameters[side] = apply_selected_dofs(parameters[side], pose_parameters_from_camera_pose(pose), mask)
        left, right = (parameters[side].to_camera_pose_ned() for side in (0, 1))
        warning = "independent-axis composition; source candidates and shared prior retained"
    else:
        for candidate, selected in selections:
            if set(selected).intersection(_ROTATION) and not _ROTATION.issubset(selected):
                raise ValueError(f"SO(3) source {candidate.candidate_id} must select a full observable rotation")
            used.update(selected)
        poses = []
        for side, prior in zip(("left", "right"), priors):
            rotation_sources = [getattr(candidate, side + "_pose_ned").rotation_ned_from_camera_rdf for candidate, selected in selections if _ROTATION.issubset(selected)]
            rotation = _mean_rotation(rotation_sources) if rotation_sources else prior.rotation_ned_from_camera_rdf
            center = list(prior.center_ned_m)
            for index, dof in enumerate(_TRANSLATION):
                values = [getattr(candidate, side + "_pose_ned").center_ned_m[index] for candidate, selected in selections if dof in selected]
                if values:
                    center[index] = sum(values) / len(values)
            poses.append(CameraPoseNed(rotation, tuple(center)))
        left, right = poses
        warning = "equal-weight SO(3)/NED fusion; shared-source correlations are not covariance-modeled"
    mask = PoseDofMask.from_names(used)
    hashes = [(f"source_candidate_{index}", _payload_sha256(_candidate_mapping(candidate))) for index, candidate in enumerate(candidates)]
    hashes.append(("source_dof_selection_sha256", _payload_sha256({candidate.candidate_id: list(selected) for candidate, selected in selections})))
    if profiles:
        hashes.append(("operating_intrinsics_profile_sha256", next(iter(profiles))))
    return OpticalPoseCandidate(
        candidate_id=f"combined-{uuid.uuid4().hex}", method="combined-independent-axis-evidence",
        left_pose_ned=left, right_pose_ned=right, optimized_dofs=mask,
        observability=_mask_observability(mask),
        source_observation_ids=tuple(candidate.candidate_id for candidate in candidates),
        input_hashes=tuple(hashes),
        quality_metrics=tuple((f"source_{index}_{key}", value) for index, candidate in enumerate(candidates) for key, value in candidate.quality_metrics),
        warnings=(warning,), created_utc_ns=time.time_ns(), solver_id=solver_id,
    )
