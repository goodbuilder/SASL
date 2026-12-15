"""Hand-computed reporting fixtures, without sensors, solvers or flight data."""
import math
from copy import deepcopy

import pytest
from campaigns.stereo_v1_1.paper_reanalysis_statistics import summarize_cases


def record(rep, trial, rmse, *, converged=True, valid=100, evaluable=None, yaw=(1.0, 3.0)):
    case = {"case_key": f"R{rep}/MC{trial}", "calibration_run_id": f"G0-P0-R{rep:02d}",
            "evaluation_run_id": f"G0-V0-R{rep:02d}", "imu_sigma_deg": 0.02,
            "method": "C_no_drone_rtk_joint", "attitude_variant": "RPY_IMU", "trial_index": trial}
    result = {"case": case, "calibration": {"convergence_status": "CONVERGED" if converged else "FAILED"},
              "evaluation": {"status": "EVALUATED" if valid else "NO_VALID_POSITION_ESTIMATES",
                             "metrics": {"position_3d_rmse_m": rmse,
                                         "valid_reconstruction_fraction": valid / 100,
                                         "valid_position_estimate_count": valid,
                                         "error_evaluable_pair_count": valid if evaluable is None else evaluable,
                                         "both_detected_pair_count": 100},
                             "attitude_trace": {"per_camera": {
                                 side: {"estimated_error": {"yaw_heading_deg": value}}
                                 for side, value in zip(("left", "right"), yaw)}}}}
    return result


def summarize(rows):
    return summarize_cases(rows, [row["case"] for row in rows])["groups"][0]


def test_finite_failure_distribution_and_correct_denominators():
    rows = [record(1, 0, 1), record(1, 5, 3), record(2, 0, 5, converged=False),
            record(2, 5, None, valid=0, yaw=(None, None))]
    group = summarize(rows)
    assert group["total_run_count"] == 4
    assert group["finite_rmse_run_count"] == 3
    assert group["zero_valid_reconstruction_run_count"] == 1
    assert group["rmse_m"]["mean"] == 3
    assert group["rmse_m"]["median"] == 3
    assert group["rmse_m"]["q95"] == pytest.approx(4.8)
    assert "rmse" not in group["rmse_m"]  # No ambiguous RMS-of-RMSE field.
    assert group["mean_valid_reconstruction_fraction_failure_inclusive"] == 0.75
    assert [row["mean_rmse_m"] for row in group["flight_means"]] == [2, 5]
    assert group["between_flight_mean_sample_sd_m"] == pytest.approx(3 / math.sqrt(2))
    assert group["target_attainment"][1] == {"target_m": 2, "attained_run_count": 1,
                                           "denominator": 4, "fraction": 0.25}
    # 5 m fit failed convergence: finite RMSE remains visible but is not attained.
    assert group["target_attainment"][2]["attained_run_count"] == 2


def test_yaw_signed_modes_and_missing_angles_are_not_zero_filled():
    group = summarize([record(1, 0, 1, yaw=(1, 3)), record(1, 5, 1, yaw=(-1, 1)),
                       record(2, 0, 1, yaw=(None, 2))])
    modes = group["angle_errors_deg"]
    assert modes["left_yaw_heading_deg"]["mean"] == 0
    assert modes["left_yaw_heading_deg"]["rmse"] == 1
    assert modes["left_yaw_heading_deg"]["count"] == 2
    assert modes["right_yaw_heading_deg"]["count"] == 3
    assert modes["common_yaw_error_deg"]["mean"] == 1
    assert modes["differential_yaw_error_deg"]["mean"] == -2
    assert modes["differential_yaw_error_deg"]["q95_absolute"] == 2
    assert modes["left_roll_optical_deg"]["count"] == 0
    assert modes["left_roll_optical_deg"]["rmse"] is None


def test_all_invalid_is_not_reported_as_zero_rmse():
    group = summarize([record(1, 0, None, valid=0, yaw=(None, None)),
                       record(2, 0, None, valid=0, yaw=(None, None))])
    assert group["rmse_m"]["count"] == 0
    assert group["rmse_m"]["mean"] is None
    assert group["between_flight_mean_sample_sd_m"] is None
    assert group["finite_flight_mean_count"] == 0
    assert all(row["fraction"] == 0 for row in group["target_attainment"])


def test_calibration_failure_counts_against_availability():
    failed = record(2, 0, None, valid=0)
    failed["calibration"]["convergence_status"] = "FAILED"
    failed["evaluation"] = {"status": "NOT_EVALUATED_CALIBRATION_FAILED", "metrics": None}
    group = summarize([record(1, 0, 1), failed])
    assert group["mean_valid_reconstruction_fraction_failure_inclusive"] == 0.5
    assert group["not_evaluated_calibration_failed_run_count"] == 1


def test_gt_unavailable_does_not_remove_valid_reconstruction():
    group = summarize([record(1, 0, None, evaluable=0)])
    assert group["finite_rmse_run_count"] == 0
    assert group["zero_valid_reconstruction_run_count"] == 0
    assert group["mean_valid_reconstruction_fraction_failure_inclusive"] == 1


def test_missing_duplicate_and_mislabeled_records_are_rejected():
    a, b = record(1, 0, 1), record(2, 0, 1)
    expected = [a["case"], b["case"]]
    with pytest.raises(ValueError, match="missing 1"):
        summarize_cases([a], expected)
    with pytest.raises(ValueError, match="duplicate"):
        summarize_cases([a, a, b], expected)
    wrong = deepcopy(a)
    wrong["case"]["imu_sigma_deg"] = 0.1
    with pytest.raises(ValueError, match="differs"):
        summarize_cases([wrong, b], expected)


def test_an_alias_cannot_count_the_same_experiment_twice():
    a = record(1, 0, 1)
    alias = deepcopy(a)
    alias["case"]["case_key"] = "different-label-same-experiment"
    with pytest.raises(ValueError, match="duplicate expected"):
        summarize([a, alias])


def test_status_and_reconstruction_counts_must_agree():
    row = record(1, 0, 1)
    row["evaluation"]["status"] = "NO_VALID_POSITION_ESTIMATES"
    with pytest.raises(ValueError, match="contradicts"):
        summarize([row])
    empty = record(1, 0, None, valid=0)
    empty["evaluation"]["status"] = "EVALUATED"
    with pytest.raises(ValueError, match="contradicts"):
        summarize([empty])


def test_successful_or_available_pose_cannot_be_reported_as_missing_fit():
    row = record(1, 0, 1)
    row["evaluation"] = {"status": "NOT_EVALUATED_CALIBRATION_FAILED", "metrics": None}
    with pytest.raises(ValueError, match="available calibration"):
        summarize([row])
    row["calibration"]["convergence_status"] = "NOT_CONVERGED"
    row["calibration"]["estimated_R_WC"] = {"left": [[1, 0, 0], [0, 1, 0], [0, 0, 1]]}
    with pytest.raises(ValueError, match="available calibration"):
        summarize([row])


@pytest.mark.parametrize("mutation", [
    {"position_3d_rmse_m": float("nan")},
    {"position_3d_rmse_m": -1},
    {"valid_reconstruction_fraction": 0.5},
    {"error_evaluable_pair_count": 101},
    {"error_evaluable_pair_count": 0},
])
def test_inconsistent_metrics_do_not_silently_enter_summary(mutation):
    row = record(1, 0, 1)
    row["evaluation"]["metrics"].update(mutation)
    with pytest.raises(ValueError):
        summarize([row])
