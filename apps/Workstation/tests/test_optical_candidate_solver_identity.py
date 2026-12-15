"""Identity metadata preserves legacy mappings and independent solver previews."""
from dataclasses import FrozenInstanceError, replace
import hashlib

import pytest

from Workstation.optical_pose.candidates import OpticalCandidateRegistry, candidate_mapping_with_prior
from Workstation.workstation_core.optical_pose import CameraPoseNed, OpticalPoseCandidate, PoseDofMask, POSE_DOF_NAMES
from Workstation.workstation_core.run_evidence import canonical_json_bytes


IDENTITY = ("solver_id", "solver_config_id", "solver_run_id", "observation_set_id", "batch_id")


def fixture_candidate():
    left = CameraPoseNed.from_virtual_frd_rpy_deg(
        center_ned_m=(3., 7., -2.), roll_deg=2., pitch_deg=-4., yaw_deg=21.,
    )
    right = CameraPoseNed.from_virtual_frd_rpy_deg(
        center_ned_m=(4., 12., -1.), roll_deg=3., pitch_deg=-2., yaw_deg=23.,
    )
    mask = PoseDofMask.from_names(POSE_DOF_NAMES)
    candidate = OpticalPoseCandidate(
        candidate_id="legacy", method="terrain-pnp-ensemble", left_pose_ned=left,
        right_pose_ned=right, optimized_dofs=mask,
        observability=tuple((name, True) for name in mask.selected_names), created_utc_ns=10,
    )
    return candidate, (left, right)


def test_legacy_mapping_omits_empty_solver_metadata_and_hash_remains_canonical():
    candidate, priors = fixture_candidate()
    registry = OpticalCandidateRegistry()
    mapping = registry.register(candidate, priors)
    assert not any(name in mapping for name in IDENTITY)
    latest = registry.latest_poses()[0]
    assert not any(name in latest for name in IDENTITY)
    assert latest["candidate_profile_hash"] == hashlib.sha256(canonical_json_bytes(mapping)).hexdigest()
    tagged = replace(candidate, **{name: name + "-value" for name in IDENTITY})
    tagged_mapping = candidate_mapping_with_prior(tagged, priors)
    assert {k: v for k, v in tagged_mapping.items() if k not in IDENTITY} == mapping
    for name in IDENTITY:
        assert tagged_mapping[name] == name + "-value"


def test_registry_keeps_solver_and_config_variants_and_replaces_only_latest_run():
    base, priors = fixture_candidate()
    registry = OpticalCandidateRegistry()
    candidates = (
        base,
        replace(base, candidate_id="sqp-old", solver_id="SQPNP", solver_config_id="raw", solver_run_id="r1", created_utc_ns=20),
        replace(base, candidate_id="epnp", solver_id="EPNP", solver_config_id="raw", solver_run_id="r2", created_utc_ns=21),
        replace(base, candidate_id="sqp-lm", solver_id="SQPNP", solver_config_id="lm", solver_run_id="r3", created_utc_ns=22),
        replace(base, candidate_id="sqp-new", solver_id="SQPNP", solver_config_id="raw", solver_run_id="r4", observation_set_id="obs", batch_id="batch", created_utc_ns=30),
    )
    for candidate in candidates:
        registry.register(candidate, priors)
    rows = {row["candidate_id"]: row for row in registry.latest_poses()}
    assert set(rows) == {"legacy", "epnp", "sqp-lm", "sqp-new"}
    newest = rows["sqp-new"]
    assert newest["solver_run_id"] == "r4"
    assert newest["observation_set_id"] == "obs"
    assert newest["batch_id"] == "batch"
    assert newest["left_pose_ned"].center_ned_m == (3., 7., -2.)
    assert newest["right_pose_ned"].center_ned_m == (4., 12., -1.)
    expected_mapping = candidate_mapping_with_prior(candidates[-1], priors)
    assert newest["candidate_profile_hash"] == hashlib.sha256(canonical_json_bytes(expected_mapping)).hexdigest()


def test_solver_metadata_is_immutable_text_and_missing_timestamps_are_supported():
    base, priors = fixture_candidate()
    tagged = replace(base, solver_id=" SQPNP ", created_utc_ns=None)
    assert tagged.solver_id == "SQPNP"
    with pytest.raises(FrozenInstanceError):
        tagged.solver_id = "EPNP"
    with pytest.raises(TypeError, match="solver_run_id"):
        replace(base, solver_run_id={"run": "r1"})
    registry = OpticalCandidateRegistry()
    registry.register(tagged, priors)
    registry.register(replace(tagged, candidate_id="new", created_utc_ns=1), priors)
    assert registry.latest_poses()[0]["candidate_id"] == "new"
