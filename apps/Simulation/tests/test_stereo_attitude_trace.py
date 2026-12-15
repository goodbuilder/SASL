"""Actual Gazebo pose, solver start and estimate remain distinct in saved views."""
from __future__ import annotations

import copy
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from campaigns.stereo_v1_1 import analyze_campaign as analysis
from campaigns.stereo_v1_1.analysis_workbooks import export_analysis_workbooks
from campaigns.stereo_v1_1.calibration_solver import solve_calibration
from campaigns.stereo_v1_1.camera_frame_contract import R_CAMERA_LINK_FLU_FROM_OPTICAL_RDF
from campaigns.stereo_v1_1.gt_alignment import GroundTruthSeries
from test_stereo_v1_1_calibration_solver import INTRINSICS, _fixture
from test_stereo_v1_1_gps_yaw90_analysis import _read_sheet


SIM_ROOT = Path(__file__).resolve().parents[1]


def _known_rotation(heading_deg, elevation_deg=20.0, roll_deg=0.0):
    """Independent ENU right/down/forward basis, followed by optical roll."""
    h, e, r = map(math.radians, (heading_deg, elevation_deg, roll_deg))
    right = np.array([math.cos(h), -math.sin(h), 0.0])
    down = np.array([math.sin(h)*math.sin(e), math.cos(h)*math.sin(e), -math.cos(e)])
    forward = np.array([math.sin(h)*math.cos(e), math.cos(h)*math.cos(e), math.sin(e)])
    return np.column_stack((right*math.cos(r)+down*math.sin(r),
                            -right*math.sin(r)+down*math.cos(r), forward))


def _recorded_truth(tmp_path, sensor):
    camera_payloads = {}
    for side, heading in (("left", 0.5), ("right", -0.5)):
        # Raw Gazebo orientation is link FLU, not the optical RDF basis.
        link_rotation = _known_rotation(heading) @ R_CAMERA_LINK_FLU_FROM_OPTICAL_RDF.T
        camera_payloads[side] = {
            "observed_optical_position_world_enu_m": sensor["cameras"][side]["optical_center_rtk_position_world_enu_m"],
            "observed_optical_orientation_world_from_entity_xyzw": Rotation.from_matrix(link_rotation).as_quat().tolist(),
        }
    path = tmp_path / "camera_truth.json"
    path.write_text(json.dumps({"camera_payloads": camera_payloads}))
    return analysis._camera_truth(tmp_path), hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.mark.parametrize("heading,elevation,roll", [(0.5, 20, 0), (-0.5, 20, 0), (17, 30, 90)])
def test_recorded_optical_basis_has_explicit_heading_roll_and_pitch_correction(heading, elevation, roll):
    angles = analysis._attitude_fields_from_rotation(_known_rotation(heading, elevation, roll))
    assert angles == pytest.approx({"roll_optical_deg": roll,
                                   "pitch_correction_deg": elevation-20,
                                   "yaw_heading_deg": heading}, abs=1e-10)


def test_vertical_axis_is_unavailable_and_invalid_rotation_is_rejected():
    assert analysis._attitude_fields_from_rotation(np.eye(3)) is None
    for matrix in (np.zeros((3, 3)), np.diag([1, 1, -1]), np.full((3, 3), np.nan)):
        with pytest.raises(ValueError, match="proper optical"):
            analysis._attitude_fields_from_rotation(matrix)


@pytest.mark.parametrize("method", ["A_rtk_independent", "B_rtk_joint", "C_no_drone_rtk_joint"])
@pytest.mark.parametrize("variant", ["RPY_IMU", "YAW_ONLY"])
def test_g1_zero_start_real_solver_and_saved_json_csv_xlsx_keep_three_stages(tmp_path, method, variant):
    sensor, _, pairs, rtk = _fixture()
    for camera in sensor["cameras"].values():
        camera["camera_imu_roll_pitch_mean_optical_rad"] = [0.0, 0.0]
        camera["camera_imu_roll_pitch_covariance_optical_rad2"] = np.diag([math.radians(0.02)**2]*2).tolist()
    actual, source_hash = _recorded_truth(tmp_path, sensor)
    truth_rows = []
    for index, (pair, observation) in enumerate(zip(pairs, rtk)):
        pair.update(simulation_epoch=0, timestamp_ns=index*20_000_000)
        point = np.asarray(observation["position_world_enu_m"])
        for side, heading in (("left", 0.5), ("right", -0.5)):
            camera = sensor["cameras"][side]
            optical = _known_rotation(heading).T @ (point-camera["optical_center_rtk_position_world_enu_m"])
            pair[f"{side}_uv_px"] = [INTRINSICS["fx_px"]*optical[0]/optical[2]+640,
                                     INTRINSICS["fy_px"]*optical[1]/optical[2]+360]
        truth_rows.append(dict(simulation_epoch=0, source_timestamp_ns=pair["timestamp_ns"],
            position_world_enu_m=point.tolist(), orientation_world_from_reference_xyzw=[0, 0, 0, 1]))
    spec = json.loads((SIM_ROOT/"campaigns/stereo_v1_1/protocol/03_experiment_spec.json").read_text(encoding="utf-8-sig"))
    trial = analysis._make_trial_config("G1", "G1_PRIMARY_ZERO", {"left": 99, "right": -99},
        spec, 0, "G1-P0-R01", "G1-V0-R01", "all_data")
    assert trial["initial_yaw_rad"] == {"left": 0.0, "right": 0.0}
    solver_trial = {key: value for key, value in trial.items() if key != "schema_version"}
    inputs_before = copy.deepcopy((sensor, solver_trial, pairs, rtk))
    result = solve_calibration(method=method, attitude_variant=variant, sensor_observations=sensor,
        trial_config=solver_trial, image_pairs=pairs, intrinsics=INTRINSICS,
        drone_rtk_observations=None if method.startswith("C_") else rtk)
    assert (sensor, solver_trial, pairs, rtk) == inputs_before
    assert "attitude_trace" not in result  # The truth-isolated solver never receives/joins truth.
    assert result["initial_phi_theta_psi_rad"] == {"left": [0, 0, 0], "right": [0, 0, 0]}
    result["rig_group"] = "G1"
    summary = dict(nominal_science_pair_count=len(pairs), both_detected_science_pair_count=len(pairs))
    evaluated = analysis._evaluation_record(result, "G1-V0-R01", "all_data", summary,
        pairs, actual, GroundTruthSeries(truth_rows), spec)
    assert evaluated["attitude_trace"]["evaluation_only"] is True
    for side, heading in (("left", 0.5), ("right", -0.5)):
        trace = evaluated["attitude_trace"]["per_camera"][side]
        assert trace["actual"]["yaw_heading_deg"] == pytest.approx(heading, abs=1e-10)
        assert trace["initial"]["yaw_heading_deg"] == 0
        assert trace["initial_kind"] == "SOLVER_START"
        assert trace["initial_error"]["yaw_heading_deg"] == pytest.approx(-heading, abs=1e-10)
        fitted = math.degrees(result["estimated_phi_theta_psi_rad"][side][2])
        assert trace["estimated"]["yaw_heading_deg"] == fitted
        assert trace["actual_camera_truth_sha256"] == source_hash
        if not method.startswith("C_"):
            assert fitted == pytest.approx(heading, abs=1e-3)  # Exact synthetic image/position fixture only.
    # The evaluator must not overwrite the fit or introduce truth into its input/result.
    assert "attitude_trace" not in result
    relative = Path("derived/G1-P0-R01/a01/trial_000/G1_PRIMARY_ZERO/all_data")
    directory = tmp_path/relative
    directory.mkdir(parents=True)
    analysis._write_immutable(directory/"trial_config.json", trial)
    analysis._write_immutable(directory/"calibration_results.json", {"results": [result]})
    analysis._write_immutable(directory/"evaluation_results.json", {"results": [evaluated]})
    reopened = json.loads((directory/"evaluation_results.json").read_text())["results"][0]
    assert reopened["attitude_trace"] == evaluated["attitude_trace"]
    payload = dict(calibration_run_id="G1-P0-R01", evaluation_run_id="G1-V0-R01", trial_index=0,
        yaw_case="G1_PRIMARY_ZERO", data_scope="all_data", case_directory=relative.as_posix(),
        results=[reopened], calibration_results=[result])
    csv_rows = list(analysis._iter_metric_rows([payload], "evaluation"))
    csv_path = tmp_path/"evaluation_metrics.csv"
    analysis._write_csv_immutable(csv_path, list(csv_rows[0]), csv_rows)
    with csv_path.open() as handle:
        row = next(csv.DictReader(handle))
    assert float(row["left_actual_yaw_heading_deg"]) == pytest.approx(0.5)
    assert float(row["left_initial_yaw_heading_deg"]) == 0
    assert float(row["left_estimated_yaw_heading_deg"]) == pytest.approx(
        math.degrees(result["estimated_phi_theta_psi_rad"]["left"][2]))
    assert row["left_initial_kind"] == "SOLVER_START"
    with pytest.raises(RuntimeError, match="frozen"):
        export_analysis_workbooks(tmp_path, [payload])
    (tmp_path/"analysis_freeze.json").write_text("{}")
    artifacts = export_analysis_workbooks(tmp_path, [payload])
    row = _read_sheet(tmp_path/artifacts["existing_yaw"]["path"], 1)[0]
    for stage, expected in (("actual", 0.5), ("initial", 0),
                            ("estimated", math.degrees(result["estimated_phi_theta_psi_rad"]["left"][2]))):
        assert float(row[f"attitude_trace.per_camera.left.{stage}.yaw_heading_deg"]) == pytest.approx(expected)
    assert row["attitude_trace.per_camera.left.actual_camera_truth_sha256"] == source_hash


def test_unexecuted_fit_keeps_requested_yaw_and_never_invents_an_estimate(tmp_path):
    sensor, trial, _, _ = _fixture()
    actual, _ = _recorded_truth(tmp_path, sensor)
    trial["initial_yaw_rad"] = {"left": 0, "right": None}
    result = analysis._not_run_result("B_rtk_joint", "RPY_IMU", 0, "missing input", trial)
    trace = analysis._attitude_trace(result, actual)
    left, right = trace["per_camera"]["left"], trace["per_camera"]["right"]
    assert left["initial"]["yaw_heading_deg"] == 0
    assert left["initial"]["roll_optical_deg"] is None
    assert left["initial_kind"] == "REQUESTED_NOT_EXECUTED"
    assert left["estimated"] is None and left["estimated_error"] is None
    assert right["initial"] is None and right["estimated"] is None
    csv_values = analysis._attitude_trace_csv_values({"attitude_trace": trace})
    assert csv_values["left_initial_kind"] == "REQUESTED_NOT_EXECUTED"
    assert csv_values["left_estimated_yaw_heading_deg"] is None


def test_controls_and_legacy_initial_matrix_are_not_mislabelled_as_new_fits(tmp_path):
    sensor, _, _, _ = _fixture()
    actual, _ = _recorded_truth(tmp_path, sensor)
    initial = {side: _known_rotation(0).tolist() for side in ("left", "right")}
    oracle = analysis._attitude_trace({"method": "ORACLE_true_camera_pose",
        "estimated_R_WC": initial}, actual)
    assert oracle["record_kind"] == "ORACLE_REFERENCE"
    assert oracle["per_camera"]["left"]["initial"] is None
    assert oracle["per_camera"]["left"]["estimated"] is None
    m0 = analysis._attitude_trace({"method": "M0_sensor_only", "estimated_R_WC": initial}, actual)
    assert m0["per_camera"]["left"]["initial"]["yaw_heading_deg"] == 0
    assert m0["per_camera"]["left"]["estimated"] is None
    legacy = analysis._attitude_trace({"method": "A_rtk_independent", "initial_R_WC": initial}, actual)
    assert legacy["per_camera"]["left"]["initial_kind"] == "RECORDED_INITIAL_ROTATION"
    assert legacy["per_camera"]["left"]["estimated"] is None


def test_heading_error_wraps_without_changing_recorded_or_start_angles():
    actual = {side: {"rotation": _known_rotation(179)} for side in ("left", "right")}
    result = {"method": "A_rtk_independent", "initial_phi_theta_psi_rad": {
        side: [0, 0, math.radians(-179)] for side in ("left", "right")}}
    trace = analysis._attitude_trace(result, actual)["per_camera"]["left"]
    assert trace["actual"]["yaw_heading_deg"] == pytest.approx(179)
    assert trace["initial"]["yaw_heading_deg"] == pytest.approx(-179)
    assert trace["initial_error"]["yaw_heading_deg"] == pytest.approx(2)
