"""Independent retained-profile identity and current K,D availability checks."""
from dataclasses import replace
import pytest

from Workstation.tests.test_rt_comparison_projection import candidate, profile, project


def _profiles(rows):
    # Historical values remain visible even when their current use is blocked.
    return [row for row in rows if row.get('value_source') == 'PROFILE']


def test_equal_numeric_rt_different_solver_provenance_is_not_deduplicated():
    first = profile()
    second = replace(first, profile_id='epnp-profile', metadata={
        **first.metadata, 'solver_id': 'EPNP', 'solver_config_id': 'epnp-config',
        'solver_run_id': 'epnp-run', 'candidate_id': 'epnp-pose'})
    assert first.content_sha256 == second.content_sha256  # R,t-only hash.
    rows = _profiles(project(profiles=[{'profile': first}, {'profile': second}]))
    assert len(rows) == 2
    assert len({row['row_id'] for row in rows}) == 2
    assert {row['profile_id'] for row in rows} == {'applied', 'epnp-profile'}
    assert {row['solver_id'] for row in rows} == {'SQPNP', 'EPNP'}
    assert rows[0]['translation_right_from_left_rdf_m'] == rows[1]['translation_right_from_left_rdf_m']


def test_duplicate_same_profile_resource_merges_active_alias_without_path_identity():
    first = profile()
    same = replace(first, source_intrinsics_path='historical/other-location.json')
    rows = _profiles(project(profiles=[
        {'profile': first, 'active': False, 'source_label': 'stored'},
        {'profile': same, 'active': True, 'source_label': 'active alias'},
    ]))
    assert len(rows) == 1
    assert rows[0]['active'] is True
    assert rows[0]['profile_id'] == first.profile_id


def test_equal_rt_different_kd_provenance_preserves_both_profiles_and_blocks_mismatch():
    first = profile()
    other = replace(first, profile_id='other-kd', metadata={
        **first.metadata, 'operating_intrinsics_profile_sha256': 'b' * 64})
    rows = _profiles(project(profiles=[{'profile': first}, {'profile': other}]))
    assert len(rows) == 2
    by_id = {row['profile_id']: row for row in rows}
    assert by_id['applied']['intrinsics_compatible'] is True
    assert by_id['other-kd']['intrinsics_compatible'] is False
    assert by_id['other-kd']['state'] == 'BLOCKED'
    assert by_id['other-kd']['rotation_right_from_left_rdf'] is not None


def test_profile_same_hash_is_blocked_by_current_raster_gate_with_values_retained():
    rows = _profiles(project(profiles=[{'profile': profile()}], geometry_allowed=False,
                             intrinsics_reasons=('native raster differs from exact K,D',)))
    row = rows[0]
    assert row['state'] == 'BLOCKED'
    assert row['intrinsics_compatible'] is False
    assert 'native raster differs' in row['reason']
    assert row['translation_right_from_left_rdf_m'] is not None
    assert row['relative_rpy_deg'] is not None


def test_undocumented_legacy_profile_does_not_claim_known_kd_compatibility():
    undocumented = replace(profile(), metadata={})
    row = _profiles(project(profiles=[{'profile': undocumented}]))[0]
    assert row['state'] == 'PROFILE'
    assert row['intrinsics_compatible'] is None
    assert row['rotation_right_from_left_rdf'] is not None


def test_candidate_compatibility_is_named_for_intrinsics_not_general_apply_readiness():
    row = project((candidate(partial=True),))[0]
    assert row['intrinsics_compatible'] is True
    assert 'applicable' not in row
    assert row['prior_dofs_by_side']['left']  # Partial pose is not an Apply claim.


def test_actual_controller_selected_profile_fallback_and_explicit_active_none(tmp_path):
    from Workstation.controllers.optical_pose_controller import OpticalPoseController
    from Workstation.tests.test_optical_pose_controller_integration import _panel

    panel = _panel(tmp_path)
    assert not hasattr(panel, 'active_extrinsics_profile')
    selected = panel.selected_extrinsics_profile
    owner = OpticalPoseController(panel)
    rows = _profiles(owner.workstation_optical_pose_rt_comparison()['rows'])
    selected_row = next(row for row in rows if row['profile_id'] == selected.profile_id)
    assert selected_row['active'] is True
    # Presence of the explicit field remains authoritative, matching the
    # existing geometry producer contract; None does not revive a fallback.
    panel.active_extrinsics_profile = None
    rows = _profiles(owner.workstation_optical_pose_rt_comparison()['rows'])
    selected_row = next(row for row in rows if row['profile_id'] == selected.profile_id)
    assert selected_row['active'] is False


@pytest.mark.parametrize('method', ['checkerboard_external_only', 'checkerboard-1x'])
def test_existing_checkerboard_profile_stays_in_checkerboard_method(method):
    from dataclasses import replace
    from Workstation.tests.test_rt_comparison_projection import profile
    from Workstation.optical_pose.rt_comparison import build_optical_rt_rows
    old=replace(profile(),method=method)
    rows=build_optical_rt_rows(catalog=(),candidates=(),evidence={},profiles=[{'profile':old}])
    assert len(rows)==1
    assert rows[0]['method_id']=='checkerboard_stereo'
