"""Summarize completed paper cases without fitting or selecting experiments.

Input contract: immutable case records plus the complete expected case list.
Position metrics are world ENU metres, relative to the base_link origin.
Reported angle errors are degrees from the reporting-only attitude trace;
their common and differential yaw components follow manuscript Equation (10).
No ground truth, sensor generator, optimizer, or plotting module is imported.
"""
from __future__ import annotations

import math
import re
import statistics
from collections import defaultdict

CASE_FIELDS = (
    "case_key", "calibration_run_id", "evaluation_run_id", "imu_sigma_deg",
    "method", "attitude_variant", "trial_index",
)
ANGLE_FIELDS = ("yaw_heading_deg", "roll_optical_deg", "pitch_correction_deg")


def _number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)


def _count(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return value


def _quantile(ordered, probability):
    """Linear interpolation at (n - 1) * p, including n == 1."""
    coordinate = (len(ordered) - 1) * probability
    lower = math.floor(coordinate)
    upper = math.ceil(coordinate)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (coordinate - lower)


def _distribution(values):
    ordered = sorted(values)
    if not ordered:
        return {"count": 0, "mean": None, "rmse": None, "median": None,
                "q05": None, "q95": None, "q95_absolute": None, "min": None, "max": None}
    return {"count": len(ordered), "mean": statistics.fmean(ordered),
            "rmse": math.sqrt(statistics.fmean(value * value for value in ordered)),
            "median": _quantile(ordered, 0.5), "q05": _quantile(ordered, 0.05),
            "q95": _quantile(ordered, 0.95),
            "q95_absolute": _quantile(sorted(abs(value) for value in ordered), 0.95),
            "min": ordered[0], "max": ordered[-1]}


def _identity(case):
    if not isinstance(case, dict) or any(field not in case for field in CASE_FIELDS):
        raise ValueError("case identity is incomplete")
    run = case["calibration_run_id"]
    match = re.fullmatch(r"G0-(P[0-4])-R(0[1-5])", run) if isinstance(run, str) else None
    if match is None or case["evaluation_run_id"] != f"G0-V0-R{match[2]}":
        raise ValueError("calibration and evaluation flight identity mismatch")
    sigma = _number(case["imu_sigma_deg"], "imu_sigma_deg")
    if sigma <= 0:
        raise ValueError("imu_sigma_deg must be positive")
    _count(case["trial_index"], "trial_index")
    if not isinstance(case["case_key"], str) or not case["case_key"]:
        raise ValueError("case_key must be a nonempty string")
    if case["method"] not in {"A_rtk_independent", "B_rtk_joint", "C_no_drone_rtk_joint"}:
        raise ValueError("unknown calibration method")
    if case["attitude_variant"] not in {"YAW_ONLY", "RPY_IMU"}:
        raise ValueError("unknown attitude variant")
    return (case["method"], case["attitude_variant"], match[1], sigma), int(match[2])


def _metrics(record):
    evaluation = record.get("evaluation")
    if not isinstance(evaluation, dict):
        raise TypeError("evaluation record must be an object")
    metrics = evaluation.get("metrics")
    status = evaluation.get("status")
    if metrics is None:
        if status != "NOT_EVALUATED_CALIBRATION_FAILED":
            raise ValueError("missing metrics without an explicit calibration failure")
        calibration = record.get("calibration", {})
        if (calibration.get("convergence_status") == "CONVERGED"
                or calibration.get("estimated_R_WC") is not None):
            raise ValueError("available calibration cannot be labeled unevaluated calibration failure")
        return None, 0.0, 0, True
    if status not in {"EVALUATED", "NO_VALID_POSITION_ESTIMATES"}:
        raise ValueError("unrecognized evaluated status")
    detected = _count(metrics.get("both_detected_pair_count"), "both_detected_pair_count")
    valid = _count(metrics.get("valid_position_estimate_count"), "valid_position_estimate_count")
    evaluable = _count(metrics.get("error_evaluable_pair_count"), "error_evaluable_pair_count")
    if not 0 <= evaluable <= valid <= detected or detected == 0:
        raise ValueError("invalid detected/reconstructed/error-evaluable counts")
    if (status == "NO_VALID_POSITION_ESTIMATES") != (valid == 0):
        raise ValueError("evaluation status contradicts valid reconstruction count")
    fraction = _number(metrics.get("valid_reconstruction_fraction"), "valid_reconstruction_fraction")
    if not 0 <= fraction <= 1 or not math.isclose(fraction, valid / detected, rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError("reconstruction fraction must use the detected-pair denominator")
    rmse = metrics.get("position_3d_rmse_m")
    if rmse is None:
        if evaluable:
            raise ValueError("nonempty error set requires a finite RMSE")
    else:
        rmse = _number(rmse, "position_3d_rmse_m")
        if rmse < 0 or not evaluable:
            raise ValueError("RMSE requires a nonempty error set and a nonnegative value")
    return rmse, fraction, valid, False


def summarize_cases(records, expected_cases, targets_m=(1.0, 2.0, 5.0, 10.0)):
    """Refuse missing/duplicate/mislabeled runs rather than hide them in means.

    Quantiles describe run-level RMSEs, not instantaneous position errors.
    Unconverged but finite results remain in RMSE and angle distributions.
    Target attainment additionally requires solver convergence and >=99%
    reconstruction validity. Its denominator includes every planned case.
    """
    expected, experiment_identities = {}, set()
    for case in expected_cases:
        _identity(case)
        key = case["case_key"]
        identity = tuple(case[field] for field in CASE_FIELDS if field != "case_key")
        if key in expected or identity in experiment_identities:
            raise ValueError("duplicate expected case")
        expected[key] = case
        experiment_identities.add(identity)
    if not expected:
        raise ValueError("expected case list must not be empty")
    targets = tuple(_number(value, "target") for value in targets_m)
    if not targets or len(set(targets)) != len(targets) or any(value <= 0 for value in targets):
        raise ValueError("targets must be unique positive finite numbers")
    grouped, seen = defaultdict(list), set()
    for record in records:
        case = record.get("case", {})
        group, repetition = _identity(case)
        key = case["case_key"]
        if key in seen or key not in expected:
            raise ValueError("duplicate or unexpected completed case")
        if any(case[field] != expected[key][field] for field in CASE_FIELDS):
            raise ValueError("completed case differs from expected experiment identity")
        calibration = record.get("calibration")
        if not isinstance(calibration, dict) or "convergence_status" not in calibration:
            raise ValueError("calibration status is missing")
        _metrics(record)
        seen.add(key)
        grouped[group].append((record, repetition))
    if seen != set(expected):
        raise ValueError(f"missing {len(set(expected) - seen)} planned case records")

    groups = []
    for group, rows in sorted(grouped.items()):
        rmse_values, validity, flight_values = [], [], defaultdict(list)
        angles = {f"{side}_{axis}": [] for side in ("left", "right") for axis in ANGLE_FIELDS}
        angles.update(common_yaw_error_deg=[], differential_yaw_error_deg=[])
        attainment = {value: 0 for value in targets}
        converged = zero_valid = not_evaluated = 0
        for record, repetition in rows:
            flight_values[repetition]  # Preserve flights with no finite RMSE.
            rmse, fraction, valid, skipped = _metrics(record)
            solved = record["calibration"]["convergence_status"] == "CONVERGED"
            converged += int(solved)
            zero_valid += int(valid == 0)
            not_evaluated += int(skipped)
            validity.append(fraction)
            if rmse is not None:
                rmse_values.append(rmse)
                flight_values[repetition].append(rmse)
            for target in targets:
                attainment[target] += int(solved and fraction >= 0.99 and rmse is not None and rmse <= target)
            camera_trace = (record["evaluation"].get("attitude_trace") or {}).get("per_camera", {})
            yaw = {}
            for side in ("left", "right"):
                errors = (camera_trace.get(side) or {}).get("estimated_error") or {}
                for axis in ANGLE_FIELDS:
                    value = errors.get(axis)
                    if value is not None:
                        value = _number(value, f"{side}_{axis}")
                        angles[f"{side}_{axis}"].append(value)
                        if axis == "yaw_heading_deg":
                            yaw[side] = value
            if len(yaw) == 2:
                angles["common_yaw_error_deg"].append((yaw["left"] + yaw["right"]) / 2)
                angles["differential_yaw_error_deg"].append(yaw["left"] - yaw["right"])
        per_flight = [{"repetition": rep, "finite_rmse_run_count": len(values),
                       "mean_rmse_m": statistics.fmean(values) if values else None}
                      for rep, values in sorted(flight_values.items())]
        flight_means = [row["mean_rmse_m"] for row in per_flight if row["mean_rmse_m"] is not None]
        rmse_distribution = _distribution(rmse_values)
        # The paper reports the arithmetic mean of run RMSEs. Do not expose a
        # second, ambiguously named RMS-of-RMSE statistic to table exporters.
        del rmse_distribution["rmse"]
        del rmse_distribution["q95_absolute"]
        groups.append({
            "method": group[0], "attitude_variant": group[1], "path_id": group[2], "imu_sigma_deg": group[3],
            "total_run_count": len(rows), "converged_run_count": converged,
            "finite_rmse_run_count": len(rmse_values), "zero_valid_reconstruction_run_count": zero_valid,
            "not_evaluated_calibration_failed_run_count": not_evaluated,
            "rmse_m": rmse_distribution,
            "mean_valid_reconstruction_fraction_failure_inclusive": statistics.fmean(validity),
            "flight_means": per_flight,
            "finite_flight_mean_count": len(flight_means),
            "between_flight_mean_sample_sd_m": statistics.stdev(flight_means) if len(flight_means) >= 2 else None,
            "target_attainment": [{"target_m": target, "attained_run_count": count,
                                    "denominator": len(rows), "fraction": count / len(rows)}
                                   for target, count in attainment.items()],
            "angle_errors_deg": {name: _distribution(values) for name, values in angles.items()},
        })
    return {
        "schema_version": "paper_reanalysis_statistics_v1", "case_count": len(seen), "groups": groups,
        "rmse_population": "finite run-level RMSE, including unconverged fits; no instantaneous-error pooling",
        "missing_policy": "missing planned records are errors; unavailable values remain null and counts are reported",
        "validity_population": "every planned case; a calibration failure contributes zero availability",
        "quantile_method": "linear interpolation at (n-1)*p; signed quantiles and absolute q95 for angles",
        "angle_error_contract": "stored wrapped individual errors; common=(left+right)/2; differential=left-right; degrees",
        "coordinate_contract": "position errors in ENU E,N,U metres at base_link origin; optical RDF projection",
    }
