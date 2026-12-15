from __future__ import annotations

import copy
import json

import pytest

from campaigns.stereo_v1_1 import diagnose_altitude_tracking as diagnostic


def _fixture():
    origin = [0, 0, 5]
    frame = dict(status="PASS", simulation_epoch=0, observed_origin_world_enu_m=origin,
                 origin_xy_reset_counter=0, origin_z_reset_counter=0)
    events = [dict(event="science_start", simulation_timestamp_ns=10_000_000),
              dict(event="science_end", simulation_timestamp_ns=30_000_000)]
    gt = [dict(simulation_epoch=0, source_timestamp_ns=t, position_world_enu_m=[0, 0, u],
               orientation_world_from_reference_xyzw=[0, 0, 0, 1],
               position_frame="gazebo_world_enu", position_axis_order="east,north,up")
          for t, u in [(0, 100), (20_000_000, 98), (40_000_000, 96)]]
    reference = dict(science_duration_s=0.02, samples=[
        dict(t_science_s=t, position_world_enu_m=[0, 0, u],
             velocity_world_enu_mps=[0, 0, -100], acceleration_world_enu_mps2=[0, 0, 0],
             heading_deg_clockwise_from_north=180)
        for t, u in [(0, 98), (0.02, 96)]])
    states, px4 = [], []
    for index, (t, planned, down) in enumerate([(10_000_000, 98, -94.1), (30_000_000, 96, -92.1)]):
        stamp = 1_700_000_000_000_000 + index*20_000  # Deliberately a different clock domain.
        states.append(dict(phase="science", simulation_epoch=0, simulation_timestamp_ns=t,
            px4_xy_reset_counter=0, px4_z_reset_counter=0, origin_world_enu_m=origin,
            reference_position_world_enu_m=[0, 0, planned], px4_local_position_ned_m=[0, 0, down],
            setpoint_position_local_ned_m=[0, 0, 5-planned], setpoint_velocity_local_ned_mps=[0, 0, 100],
            px4_local_velocity_ned_mps=[0, 0, 100], px4_timestamp_us=stamp, gt_timestamp_ns=t-10_000_000))
        px4.append(dict(simulation_epoch=0, px4_timestamp_us=stamp, latest_clock_timestamp_ns=t-4_000_000,
            position_local_ned_m=[0, 0, down], axis_contract="px4_local_ned:north,east,down"))
    return [states, gt, px4, reference, frame, events, dict(ramp_up_s=0, ramp_down_s=0)]


def test_three_heights_signs_gt_interpolation_and_distinct_px4_clock():
    args = _fixture()
    before = copy.deepcopy(args)
    output, stats = diagnostic.compare_samples(*args)
    assert args == before
    assert output[0]["gt_up_m"] == 99
    assert output[0]["px4_up_m"] == pytest.approx(99.1)
    assert stats["gt_minus_plan_m"]["rmse_m"] == 1
    assert stats["px4_minus_plan_m"]["rmse_m"] == pytest.approx(1.1)
    assert stats["px4_minus_gt_m"]["rmse_m"] == pytest.approx(0.1)
    assert stats["max_setpoint_roundtrip_error_m"] == 0
    assert stats["px4_clock_proxy_age_ms_range"] == [4, 4]
    assert stats["gt_cruise_endpoint_down_mps"] == 100


@pytest.mark.parametrize("failure", ["reset", "origin", "epoch", "reference", "duplicate_time", "midpoint", "axis"])
def test_incompatible_coordinate_or_time_contracts_fail_closed(failure):
    args = _fixture()
    states, gt, px4 = args[:3]
    if failure == "reset": states[1]["px4_z_reset_counter"] = 1
    elif failure == "origin": states[1]["origin_world_enu_m"] = [0, 0, 6]
    elif failure == "epoch": states[1]["simulation_epoch"] = 1
    elif failure == "reference": states[1]["reference_position_world_enu_m"] = [0, 0, 0]
    elif failure == "duplicate_time": states[1]["simulation_timestamp_ns"] = states[0]["simulation_timestamp_ns"]
    elif failure == "midpoint": gt[0]["reference_definition"] = "project_defined_vehicle_reference_at_visual_height_midpoint_v1"
    elif failure == "axis": px4[0]["axis_contract"] = "enu"
    with pytest.raises(ValueError): diagnostic.compare_samples(*args)


def test_missing_gt_and_raw_px4_identity_are_reported_without_zero_filling():
    args = _fixture()
    args[1].pop(1)  # 40 ms GT bracket is not accepted by the existing contract.
    args[2] = []
    output, stats = diagnostic.compare_samples(*args)
    assert stats["gt_minus_plan_m"]["count"] == 0
    assert stats["gt_minus_plan_m"]["rmse_m"] is None
    assert stats["px4_minus_plan_m"]["count"] == 2
    assert stats["px4_raw_match_count"] == 0
    assert output[0]["px4_clock_proxy_age_ms"] is None
    assert output[0]["gt_up_m"] is None


def test_bad_freeze_stops_before_source_performance_is_opened(tmp_path, monkeypatch):
    analysis = tmp_path/"analysis_versions/test"
    analysis.mkdir(parents=True)
    (analysis/"analysis_freeze.json").write_text("{}")
    (tmp_path/"analysis_latest.json").write_text(json.dumps({
        "analysis_summary": "analysis_versions/test/analysis_summary.json",
        "analysis_freeze_sha256": "0"*64}))
    monkeypatch.setattr(diagnostic, "rows", lambda _: pytest.fail("performance opened before freeze check"))
    with pytest.raises(ValueError, match="freeze hash"):
        diagnostic.verify_frozen_source(tmp_path)


def test_source_tamper_and_output_overlap_are_rejected(tmp_path):
    root = tmp_path/"input"
    attempt = root/"runs/a01"
    attempt.mkdir(parents=True)
    for name in diagnostic.INPUT_FILES: (attempt/name).write_text("{}")
    (attempt/"checksums.sha256").write_text("\n".join(
        f"{diagnostic.sha(attempt/name)}  {name}" for name in diagnostic.INPUT_FILES))
    manifest = {"source_attempt_checksums_sha256": {"G0-P0-R01/a01": diagnostic.sha(attempt/"checksums.sha256")}}
    slot = dict(run_id="G0-P0-R01", attempts=[dict(attempt_id="a01", recording_path="runs/a01")])
    diagnostic.verify_attempt(root, slot, manifest)
    (attempt/"flight_state.jsonl").write_text("tampered")
    with pytest.raises(ValueError, match="input hash"):
        diagnostic.verify_attempt(root, slot, manifest)
    with pytest.raises(ValueError, match="separate"):
        diagnostic.diagnose(root, root/"new_diagnostic")
