"""Output-schema checks for the paired image-loss reviewer-gate exports."""

import csv
import hashlib
import importlib.util
import json
from pathlib import Path


SCRIPT = Path(__file__).with_name("run_image_loss_sensitivity.py")
SPEC = importlib.util.spec_from_file_location("run_image_loss_sensitivity", SCRIPT)
loss = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(loss)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _case():
    input_names = (
        "image_pairs", "camera_sensor", "camera_sensor_json", "drone_rtk_source_jsonl",
        "drone_rtk_aligned_to_image_pairs", "trial_config_json", "heldout_v0_pair_set",
        "heldout_v0_ground_truth", "heldout_v0_camera_truth", "detector_source_manifest",
        "current_solver", "current_evaluator", "archived_huber_calibration",
        "archived_huber_evaluation",
    )
    input_hashes = {name: f"{index + 1:064x}" for index, name in enumerate(input_names)}
    return {
        "case_id": "G0-P0-R01/MC000/A_rtk_independent/RPY_IMU",
        "calibration_run_id": "G0-P0-R01",
        "evaluation_run_id": "G0-V0-R01",
        "trial_index": 0,
        "path_id": "P0",
        "method": "A_rtk_independent",
        "attitude_variant": "RPY_IMU",
        "data_scope": "matched_200",
        "image_loss_pair": ["huber", "squared"],
        "paired_input_fingerprint": "a" * 64,
        "input_hashes": input_hashes,
        "calibration_comparison": {
            "huber_reused": {
                "convergence_status": "CONVERGED",
                "conditioning": {"rank_deficient": False},
            },
            "squared_new": {
                "convergence_status": "CONVERGED",
                "conditioning": {"rank_deficient": False},
                "objective": 1.25,
            },
        },
        "evaluation_comparison": {
            "huber": {"metrics": {"position_3d_rmse_m": 1.2,
                                    "valid_measurement_rate": 1.0}},
            "squared": {"metrics": {"position_3d_rmse_m": 1.5,
                                      "valid_measurement_rate": 0.995}},
            "archived_huber_reproduction_delta_m": 0.0,
        },
        "evaluation_pair_policy": {"heldout_selected_pair_count": 200},
        "paired_position_rmse_difference_squared_minus_huber_m": 0.3,
    }


def test_writes_deterministic_gate_exports_with_case_and_hash_identities(tmp_path):
    output_root = (tmp_path / "reviewer_gate_runs" / "RUN-LOSS-001" / "supplemental"
                   / "loss_sensitivity")
    case = _case()
    case_path = loss._case_result_path(output_root, case)
    case_path.parent.mkdir(parents=True)
    case_path.write_text(json.dumps(case, sort_keys=True) + "\n", encoding="utf-8")

    hashes = loss._write_review_gate_exports(output_root, [case])
    metrics_path = output_root / "case_metrics.csv"
    deltas_path = output_root / "paired_deltas.csv"
    manifest_path = output_root / "input_hash_manifest.json"
    assert all(path.is_file() for path in (metrics_path, deltas_path, manifest_path))

    with metrics_path.open(newline="", encoding="utf-8") as stream:
        metrics = list(csv.DictReader(stream))
    with deltas_path.open(newline="", encoding="utf-8") as stream:
        deltas = list(csv.DictReader(stream))
    assert len(metrics) == len(deltas) == 1
    assert metrics[0]["huber_v0_rmse_m"] == "1.2"
    assert metrics[0]["squared_v0_rmse_m"] == "1.5"
    assert metrics[0]["squared_minus_huber_v0_rmse_m"] == "0.3"
    assert deltas[0]["case_id"] == case["case_id"]
    assert deltas[0]["squared_minus_huber_v0_rmse_m"] == "0.3"

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entry = manifest["cases"][0]
    expected_input_hashes = dict(sorted(case["input_hashes"].items()))
    assert manifest["schema_version"] == "paired_image_loss_input_hash_manifest_v1"
    assert manifest["case_count"] == 1
    assert entry["fit_input_hashes"] == expected_input_hashes
    assert entry["fit_input_hashes_sha256"] == loss._canonical_hash(expected_input_hashes)
    assert entry["fit_result_identities"]["huber"]["result_sha256"] == expected_input_hashes[
        "archived_huber_calibration"
    ]
    assert entry["fit_result_identities"]["squared"]["result_sha256"] == loss._canonical_hash(
        case["calibration_comparison"]["squared_new"]
    )
    assert entry["case_result_locator"] == str(case_path.relative_to(output_root))
    assert entry["case_result_sha256"] == _sha(case_path)
    assert manifest["generated_artifacts_sha256"] == {
        "case_metrics.csv": _sha(metrics_path),
        "paired_deltas.csv": _sha(deltas_path),
    }
    assert hashes == {
        "case_metrics_sha256": _sha(metrics_path),
        "paired_deltas_sha256": _sha(deltas_path),
        "input_hash_manifest_sha256": _sha(manifest_path),
    }

    first_bytes = {path.name: path.read_bytes() for path in (metrics_path, deltas_path, manifest_path)}
    loss._write_review_gate_exports(output_root, [case])
    assert first_bytes == {path.name: path.read_bytes() for path in
                           (metrics_path, deltas_path, manifest_path)}


def test_fresh_raw39_case_keeps_its_huber_baseline_explicit(tmp_path, monkeypatch):
    huber = {"calibration_run_id": "G0-P0-R01", "mc_seed": 0,
             "method": "A_rtk_independent", "attitude_variant": "RPY_IMU",
             "data_scope": "matched_200", "selected_pair_ids": ["pair-000"],
             "convergence_status": "CONVERGED", "optimizer_policy": {"loss": "Huber"},
             "conditioning": {"rank_deficient": False}}
    squared = {**huber, "optimizer_policy": {"loss": "squared"}, "objective": 1.4}
    monkeypatch.setattr(loss.analysis, "_evaluation_record", lambda result, *args: {
        "evaluation_status": "EVALUATED",
        "metrics": {"position_3d_rmse_m": 1.2 if result["optimizer_policy"]["loss"] == "Huber" else 1.4,
                    "valid_measurement_rate": 1.0}})
    group = {
        "run_id": "G0-P0-R01", "trial": 0, "v0_run_id": "G0-V0-R01",
        "huber": {("A_rtk_independent", "RPY_IMU"): {
            "result": huber, "calibration_sha256": "a" * 64,
            "evaluation_sha256": "b" * 64, "primary_v0_evaluation_sha256": "c" * 64,
            "primary_evaluation": {"metrics": {"position_3d_rmse_m": 1.2}}}},
        "input_hashes": {"image_pairs": "d" * 64, "camera_sensor_json": "e" * 64,
            "drone_rtk_source_jsonl": "f" * 64, "drone_rtk_aligned_to_image_pairs": "1" * 64,
            "trial_config_json": "2" * 64},
        "paired_input_fingerprint": "3" * 64, "input_locators": {},
        "detector_source_manifest_sha256": "4" * 64,
        "analysis_contract_sha256": "5" * 64, "analysis_freeze_sha256": "6" * 64,
        "detector_source_manifest": {"model_sha256": "5" * 64},
    }
    v0 = {"pair_summary": {}, "pairs": [{"pair_id": "v0-000"}],
        "pair_sha256": "6" * 64, "camera_truth": {}, "truth_series": object(),
        "gt_sha256": "7" * 64, "gt_receipt_sha256": "8" * 64,
        "gt_locator": "G0-V0-R01/a01/ground_truth.jsonl",
        "gt_source_raw_state_index_sha256": "9" * 64,
        "raw_attempt_locator": "G0-V0-R01/a01",
        "camera_truth_sha256": "a" * 64,
        "camera_truth_locator": "G0-V0-R01/a01/camera_truth.json"}
    fresh = loss._fresh_case_payload(group, "A_rtk_independent", "RPY_IMU",
                                     {"result": squared, "exception": None}, v0, {})
    assert fresh["schema_version"] == "paired_image_loss_case_v2"
    assert fresh["huber_baseline_source_kind"] == "fresh_raw39_primary_huber"
    assert fresh["calibration_comparison"]["huber_fresh"] == huber
    assert "huber_reused" not in fresh["calibration_comparison"]
    assert fresh["input_hashes"]["fresh_huber_calibration"] == "a" * 64
    assert fresh["evaluation_pair_policy"]["v0_matched_200_selection"] is False
    assert fresh["evaluation_pair_policy"]["method"] == (
        "all synchronized both-detected science pairs; never V0 subsampling")

    output_root = tmp_path / "supplemental" / "loss_sensitivity"
    case_path = loss._case_result_path(output_root, fresh)
    case_path.parent.mkdir(parents=True)
    case_path.write_text(json.dumps(fresh, sort_keys=True) + "\n", encoding="utf-8")
    loss._write_review_gate_exports(output_root, [fresh])
    with (output_root / "case_metrics.csv").open(newline="", encoding="utf-8") as stream:
        row = next(csv.DictReader(stream))
    assert row["huber_baseline_source_kind"] == "fresh_raw39_primary_huber"
    assert row["fresh_huber_calibration_sha256"] == "a" * 64
    assert row["archived_huber_calibration_sha256"] == ""
    manifest = json.loads((output_root / "input_hash_manifest.json").read_text(encoding="utf-8"))
    assert manifest["cases"][0]["fit_result_identities"]["huber"] == {
        "result_sha256": "a" * 64,
        "hash_kind": "fresh_raw39_calibration_result_file_sha256"}
