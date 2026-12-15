"""Only fixture inputs and injected fakes: never run calibration/triangulation."""
from __future__ import annotations

import copy
import importlib.util
import json
import math
from pathlib import Path
from types import SimpleNamespace

import pytest
import test_prepare_paper_reanalysis as preparation_fixtures

base_campaign = preparation_fixtures.campaign
digest, dump = preparation_fixtures.digest, preparation_fixtures.dump

SCRIPT = Path(__file__).resolve().parents[1] / "campaigns/stereo_v1_1/run_paper_reanalysis.py"
spec = importlib.util.spec_from_file_location("paper_runner", SCRIPT)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def sensor():
    variance = math.radians(.02) ** 2
    return {"rig_group": "G0", "flight_repetition": 1, "monte_carlo_trial_index": 0,
            "cameras": {side: {"optical_center_rtk_position_world_enu_m": [x, 0, .1],
                               "camera_imu_roll_pitch_mean_optical_rad": [.0001, -.0002],
                               "camera_imu_roll_pitch_covariance_optical_rad2": [[variance, 0], [0, variance]]}
                        for side, x in [("left", -12.5), ("right", 12.5)]}}


@pytest.fixture
def planned(base_campaign, tmp_path):
    root = base_campaign
    analysis = root / "analysis_versions/analysis_fixture"
    protocol_path = root / "frozen_protocol/spec.json"
    protocol = json.loads(protocol_path.read_text())
    protocol["camera"] = {"physical_pose_groups": {"G0": {"heading_left_deg": 0, "heading_right_deg": 0}},
                          "fx_px": 100, "fy_px": 100, "cx_px": 0, "cy_px": 0}
    dump(protocol_path, protocol)
    # Independently specified nominal Gazebo-link XYZW, not produced by runner.
    q = [.12278780396897285, -.12278780396897282, .696364240320019, .6963642403200189]
    status = json.loads((root / "run_status.json").read_text())
    old_manifest = json.loads((analysis / "analysis_run_manifest.json").read_text())
    for slot in status["run_slots"]:
        directory = root / slot["attempts"][-1]["recording_path"]
        dump(directory / "camera_truth.json", {"camera_payloads": {
            side: {"observed_optical_orientation_world_from_entity_xyzw": q} for side in ["left", "right"]}})
        lines = "".join(f"{digest(p)}  {p.name}\n" for p in sorted(directory.iterdir())
                        if p.is_file() and p.name != "checksums.sha256")
        (directory / "checksums.sha256").write_text(lines)
        old_manifest["source_attempt_checksums_sha256"][slot["run_id"] + "/a01"] = digest(directory / "checksums.sha256")
    frozen_cases = {}
    for path_id in range(5):
        run_id = f"G0-P{path_id}-R01"
        relative = f"derived/{run_id}/a01/trial_000/Y0/matched_200"
        directory = analysis / relative
        directory.mkdir(parents=True)
        dump(directory / "sensor_observations.json", sensor())
        (directory / "drone_rtk_observations.jsonl").write_text('{}\n')
        hashes = {p.name: digest(p) for p in directory.iterdir()}
        dump(directory / "trial_config.json", {
            "calibration_run_id": run_id, "evaluation_run_id": "G0-V0-R01", "trial_index": 0,
            "yaw_case": "Y0", "sample_scope": "matched_200", "solver_pair_count": 200,
            "initial_yaw_rad": {"left": 0, "right": 0}, "sensor_observations_sha256": hashes["sensor_observations.json"],
            "drone_rtk_observations_sha256": hashes["drone_rtk_observations.jsonl"]})
        dump(directory / "sensor_generation_provenance.json", {"observation_sha256": hashes["sensor_observations.json"]})
        dump(directory / "drone_rtk_generation_provenance.json", {
            "source_ground_truth_sha256": digest(root / f"raw/{run_id}/a01/ground_truth.jsonl"),
            "trial_index": 0, "sample_rate_hz": 10, "sigma_xyz_m": [.02, .02, .04],
            "shared_bias_enabled": False, "timestamp_offset_ns": 0})
        dump(directory / "calibration_checksums.json", {p.name: digest(p) for p in directory.iterdir()})
        frozen_cases[relative + "/calibration_checksums.json"] = digest(directory / "calibration_checksums.json")
    dump(analysis / "calibration_freeze_manifest.json", frozen_cases)
    frozen = json.loads((analysis / "analysis_freeze.json").read_text())
    frozen["source_protocol"]["sha256"] = digest(protocol_path)
    frozen["primary_calibration_checksums_manifest_sha256"] = digest(analysis / "calibration_freeze_manifest.json")
    dump(analysis / "analysis_freeze.json", frozen)
    old_manifest["source_protocol"] = frozen["source_protocol"]
    dump(analysis / "analysis_run_manifest.json", old_manifest)
    dump(root / "analysis_latest.json", {"analysis_id": "analysis_fixture",
                                         "analysis_freeze_sha256": digest(analysis / "analysis_freeze.json")})
    plan_path = tmp_path / "plan.json"
    runner.prep.prepare_plan(root, plan_path)
    return root, plan_path


def test_default_cli_is_preflight_only_and_does_not_import_runtime(planned, tmp_path, monkeypatch, capsys):
    root, plan = planned
    output = tmp_path / "must_not_exist"
    def forbidden(*args, **kwargs):
        raise AssertionError("execution was not authorized")
    monkeypatch.setattr(runner, "execute", forbidden)
    before = {p.relative_to(root): digest(p) for p in root.rglob("*") if p.is_file()}
    assert runner.main(["--plan", str(plan), "--output", str(output), "--stage", "pilot"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["execution_status"] == "NOT_RUN" and result["case_count"] == 30
    assert not output.exists()
    assert {p.relative_to(root): digest(p) for p in root.rglob("*") if p.is_file()} == before


def test_matrix_rejects_tampering_and_main_retains_18000(planned):
    _, path = planned
    plan = json.loads(path.read_text())
    assert len(runner.stage_cases(plan, "main")) == 18000
    pilot = runner.stage_cases(plan, "pilot")
    assert len(pilot) == 30 and {c["imu_sigma_deg"] for c in pilot} == {.02}
    assert {c["trial_index"] for c in pilot} == {0}
    assert {c["calibration_run_id"] for c in pilot} == {f"G0-P{i}-R01" for i in range(5)}
    plan["cases"][0]["imu_sigma_deg"] = .123
    with pytest.raises(ValueError, match="matrix"):
        runner.stage_cases(plan, "pilot")


@pytest.mark.parametrize("relative", ["raw/G0-P0-R01/a01/ground_truth.jsonl",
    "analysis_versions/analysis_fixture/derived/G0-P0-R01/a01/trial_000/Y0/matched_200/sensor_observations.json"])
def test_raw_and_archived_sensor_tampering_rejected(planned, tmp_path, relative):
    root, plan = planned
    (root / relative).write_text('{"changed": true}\n')
    with pytest.raises(ValueError, match="hash mismatch|sensor input changed"):
        runner.preflight(plan, tmp_path / "out", "pilot")
    assert not (tmp_path / "out").exists()


def test_output_overlap_existing_and_omitted_hashes_rejected(planned, tmp_path):
    root, plan = planned
    with pytest.raises(ValueError, match="overlaps"):
        runner.preflight(plan, root / "new_output", "pilot")
    out = tmp_path / "old"
    out.mkdir()
    (out / "partial").write_text("keep")
    with pytest.raises(ValueError, match="already exists"):
        runner.preflight(plan, out, "pilot")
    assert (out / "partial").read_text() == "keep"
    data = json.loads(plan.read_text())
    data["source_sha256"].pop("raw/G0-P0-R01/a01/ground_truth.jsonl")
    dump(plan, data)
    with pytest.raises(ValueError, match="omits"):
        runner.preflight(plan, tmp_path / "out", "pilot")


def test_imu_scaling_is_paired_and_does_not_change_centers_or_original():
    original = sensor()
    before = copy.deepcopy(original)
    for sigma in [.001, .005, .01, .02, .05, .1]:
        scaled = runner.scaled_cameras(original, sigma)
        assert set(scaled) == {"cameras"}
        for side in ["left", "right"]:
            camera = scaled["cameras"][side]
            assert camera["optical_center_rtk_position_world_enu_m"] == before["cameras"][side]["optical_center_rtk_position_world_enu_m"]
            assert camera["camera_imu_roll_pitch_mean_optical_rad"] == pytest.approx([.0001 * sigma / .02, -.0002 * sigma / .02])
            assert camera["camera_imu_roll_pitch_covariance_optical_rad2"][0][0] == pytest.approx(math.radians(sigma)**2)
    assert original == before
    original["cameras"]["left"]["camera_imu_roll_pitch_covariance_optical_rad2"][0][0] *= 2
    with pytest.raises(ValueError, match="0.02deg"):
        runner.scaled_cameras(original, .1)
    with pytest.raises(ValueError, match="nominal"):
        runner.verify_zero_pose({"camera_payloads": {s: {"observed_optical_orientation_world_from_entity_xyzw": [0, 0, 0, 1]}
                                                    for s in ["left", "right"]}})


def pair(index):
    return {"pair_id": f"p{index}", "simulation_epoch": 0, "timestamp_ns": index,
            "left_uv_px": [1, 2], "right_uv_px": [2, 2]}


def calibration():
    return {"method": "A_rtk_independent", "attitude_variant": "RPY_IMU", "convergence_status": "CONVERGED",
            "fixed_camera_centers_world_m": {s: [0, 0, 0] for s in ["left", "right"]},
            "estimated_R_WC": {s: [[1, 0, 0], [0, 1, 0], [0, 0, 1]] for s in ["left", "right"]}}


class FakeRuntime:
    def __init__(self, context):
        self.context = context
        self.calls = 0

    def calibration_inputs(self, case):
        return {"method": case["method"], "attitude_variant": case["attitude_variant"],
                "sensor_observations": runner.scaled_cameras(sensor(), case["imu_sigma_deg"]),
                "trial_config": {"initial_yaw_rad": {"left": 0, "right": 0}, "pixel_sigma_px": 1,
                                 "mc_seed": 0, "trial_index": 0, "calibration_run_id": case["calibration_run_id"],
                                 "evaluation_run_id": case["evaluation_run_id"], "yaw_case": "Y0", "sample_scope": "matched_200"},
                "image_pairs": [pair(i) for i in range(200)], "intrinsics": {"fx_px": 100, "fy_px": 100, "cx_px": 0, "cy_px": 0},
                "drone_rtk_observations": None if case["method"] == "C_no_drone_rtk_joint" else [
                    {"position_world_enu_m": [0, 0, 1], "covariance_world_enu_m2": [[1, 0, 0], [0, 1, 0], [0, 0, 1]]}
                    for _ in range(200)]}

    def solve(self, **inputs):
        self.calls += 1
        assert (inputs["drone_rtk_observations"] is None) == (inputs["method"] == "C_no_drone_rtk_joint")
        assert set(inputs["sensor_observations"]) == {"cameras"}
        return {**calibration(), "method": inputs["method"], "attitude_variant": inputs["attitude_variant"],
                "calibration_run_id": inputs["trial_config"]["calibration_run_id"],
                "evaluation_run_id": inputs["trial_config"]["evaluation_run_id"],
                "mc_seed": inputs["trial_config"]["mc_seed"],
                "selected_pair_ids": [p["pair_id"] for p in inputs["image_pairs"]]}

    def evaluate(self, case, result):
        freeze = json.loads((self.context["output"] / "calibration_freeze.json").read_text())
        assert self.calls == len(self.context["cases"]) == len(freeze["cases"])
        path = self.context["output"] / "cases" / case["case_key"] / "calibration.json"
        assert digest(path) == freeze["cases"][case["case_key"]]["calibration_sha256"]
        return {"status": "EVALUATED", "metrics": {"position_3d_rmse_m": .25,
                "valid_position_estimate_count": 1, "error_evaluable_pair_count": 1,
                "both_detected_pair_count": 1, "valid_reconstruction_fraction": 1},
                "attitude_trace": {"per_camera": {side: {"estimated_error": {"yaw_heading_deg": yaw,
                     "roll_optical_deg": 0, "pitch_correction_deg": 0}}
                     for side, yaw in [("left", 1), ("right", -1)]}}}, [
                         {"pair_id": "fake", "error_world_enu_m": [.25, 0, 0]}]


def test_fake_only_two_phase_execution_freezes_all_before_evaluation(planned, tmp_path):
    root, plan = planned
    context = runner.preflight(plan, tmp_path / "output", "pilot")
    before = {p.relative_to(root): digest(p) for p in root.rglob("*") if p.is_file()}
    result = runner.execute(context, runtime_factory=FakeRuntime)
    assert result == {"status": "COMPLETE", "completed_cases": 30}
    assert digest(context["output"] / "original_plan.json") == digest(plan)
    for name, expected in context["identity"]["code_sha256"].items():
        assert digest(context["output"] / "source_snapshot" / name) == expected
    rows = [json.loads(l) for l in (context["output"] / "result_index.jsonl").read_text().splitlines()]
    assert len(rows) == 30
    saved = json.loads((context["output"] / rows[0]["result_path"]).read_text())
    assert saved["case"] == context["cases"][0] and saved["evaluation"]["metrics"]["position_3d_rmse_m"] == .25
    from campaigns.stereo_v1_1.paper_reanalysis_statistics import summarize_cases
    records = [json.loads((context["output"] / r["result_path"]).read_text()) for r in rows]
    summary = summarize_cases(records, context["cases"])
    assert summary["case_count"] == 30 and len(summary["groups"]) == 30
    for group in summary["groups"]:
        assert group["rmse_m"]["mean"] == .25
        assert group["angle_errors_deg"]["common_yaw_error_deg"]["mean"] == 0
        assert group["angle_errors_deg"]["differential_yaw_error_deg"]["mean"] == 2
    assert {p.relative_to(root): digest(p) for p in root.rglob("*") if p.is_file()} == before


def test_fake_failure_preserves_calibrations_and_refuses_resume(planned, tmp_path):
    _, plan = planned
    class Failing(FakeRuntime):
        def evaluate(self, *args):
            raise RuntimeError("fixture evaluator failure")
    context = runner.preflight(plan, tmp_path / "output", "pilot")
    with pytest.raises(RuntimeError, match="fixture"):
        runner.execute(context, runtime_factory=Failing)
    assert (context["output"] / "calibration_freeze.json").exists()
    assert json.loads((context["output"] / "failure.json").read_text())["status"] == "FAILED_PARTIAL_PRESERVED"
    with pytest.raises(ValueError, match="already exists"):
        runner.execute(context, runtime_factory=Failing)


def test_truth_injection_rejected_before_fake_solver(planned, tmp_path):
    _, plan = planned
    class Leaking(FakeRuntime):
        def calibration_inputs(self, case):
            inputs = super().calibration_inputs(case)
            inputs["image_pairs"][0]["ground_truth_world_enu_m"] = [0, 0, 0]
            return inputs
        def solve(self, **inputs):
            raise AssertionError("solver must not see truth")
    context = runner.preflight(plan, tmp_path / "output", "pilot")
    with pytest.raises(ValueError, match="pair allowlist"):
        runner.execute(context, runtime_factory=Leaking)
    assert not (context["output"] / "calibration_freeze.json").exists()


def test_reporting_distinguishes_reconstruction_from_gt_availability():
    pose = calibration()
    def align(epoch, stamp):
        return SimpleNamespace(status="UNAVAILABLE" if stamp == 1 else "EXACT",
                               position_world_enu_m=None if stamp == 1 else [0, 0, 0])
    metrics, rows = runner.evaluation_rows([pair(i) for i in range(4)], [[1, 2, 3], [9, 0, 1], [1, 2, -1], None],
        pose["fixed_camera_centers_world_m"], pose["estimated_R_WC"], align, 6, 4)
    assert metrics["valid_position_estimate_count"] == 2
    assert metrics["ground_truth_aligned_pair_count"] == 3
    assert metrics["error_evaluable_pair_count"] == 1
    assert metrics["valid_reconstruction_fraction"] == .5
    assert metrics["position_3d_rmse_m"] == pytest.approx(math.sqrt(14))
    assert rows[1]["positive_depth"] and not rows[1]["gt_aligned"]
    assert rows[2]["error_world_enu_m"] is None and rows[3]["estimated_world_enu_m"] is None
    metrics, _ = runner.evaluation_rows([pair(0)], [[1, 2, -1]], pose["fixed_camera_centers_world_m"],
                                      pose["estimated_R_WC"], align, 1, 1)
    assert metrics["valid_position_estimate_count"] == 0 and metrics["position_3d_rmse_m"] is None


def test_adapter_uses_fake_reconstruction_before_gt_and_evaluates_nonconverged_pose(tmp_path):
    calls = []
    (tmp_path / "ground_truth.jsonl").write_text('{}\n')
    class FakeTruth:
        def __init__(self, rows):
            calls.append("truth")
            assert calls[0] == "reconstruction"
            list(rows)
        def align(self, epoch, stamp):
            return SimpleNamespace(status="UNAVAILABLE", position_world_enu_m=None)
    def fake_reconstruct(*args, **kwargs):
        assert "truth" not in calls
        calls.append("reconstruction")
        assert len(args[0]) == 2
        return SimpleNamespace(tolist=lambda: [[0, 0, 1], [0, 0, 2]])
    runtime = object.__new__(runner.ExistingRuntime)
    runtime.context = {"root": tmp_path, "raw": {"G0-V0-R01": {"recording_path": ".",
        "pairs": {"synchronized_science_pairs": 2, "both_detected_science_pairs": 2}}}}
    runtime.solver = SimpleNamespace(triangulate_stereo_pairs=fake_reconstruct)
    runtime.analyzer = SimpleNamespace(_camera_truth=lambda path: {}, _attitude_trace=lambda result, truth: {"per_camera": {}},
                                      np=SimpleNamespace(linalg=SimpleNamespace(LinAlgError=ArithmeticError)))
    runtime.truth_type = FakeTruth
    runtime.intrinsics = {}
    runtime.pairs = lambda run_id: [pair(0), pair(1)]
    pose = calibration()
    pose["convergence_status"] = "RANK_DEFICIENT"
    result, rows = runtime.evaluate({"evaluation_run_id": "G0-V0-R01"}, pose)
    assert calls == ["reconstruction", "truth"]
    assert result["status"] == "EVALUATED" and result["metrics"]["error_evaluable_pair_count"] == 0
    assert result["metrics"]["position_3d_rmse_m"] is None and len(rows) == 2
    pose["estimated_R_WC"] = None
    result, rows = runtime.evaluate({"evaluation_run_id": "G0-V0-R01"}, pose)
    assert result["status"] == "NOT_EVALUATED_CALIBRATION_FAILED" and rows == []
    assert calls == ["reconstruction", "truth"]


def test_code_identity_change_stops_before_calibration_freeze(planned, tmp_path):
    _, plan = planned
    class ChangedIdentity(FakeRuntime):
        def solve(self, **inputs):
            result = super().solve(**inputs)
            if self.calls == 30:
                self.context["identity"]["code_sha256"][SCRIPT.name] = "0" * 64
            return result
    context = runner.preflight(plan, tmp_path / "output", "pilot")
    with pytest.raises(ValueError, match="hash mismatch"):
        runner.execute(context, runtime_factory=ChangedIdentity)
    assert not (context["output"] / "calibration_freeze.json").exists()
    assert (context["output"] / "source_snapshot" / SCRIPT.name).exists()
    failure = json.loads((context["output"] / "failure.json").read_text())
    assert failure["technical_execution_failure"] and failure["phase"] == "calibration"


def test_adapter_strips_rtk_metadata_and_excludes_rtk_from_c():
    runtime = object.__new__(runner.ExistingRuntime)
    observed = {"position_world_enu_m": [0, 0, 1], "covariance_world_enu_m2": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                "interpolation_alpha": .5, "reference_point": "vehicle_reference_link", "shared_bias_m": None}
    runtime.calibration_cache = {("G0-P0-R01", 0): (sensor(), [pair(i) for i in range(200)], [observed] * 200)}
    runtime.intrinsics = {"fx_px": 100, "fy_px": 100, "cx_px": 0, "cy_px": 0}
    case = {"calibration_run_id": "G0-P0-R01", "evaluation_run_id": "G0-V0-R01", "trial_index": 0,
            "method": "A_rtk_independent", "attitude_variant": "RPY_IMU", "imu_sigma_deg": .02}
    inputs = runtime.calibration_inputs(case)
    assert all(set(row) == {"position_world_enu_m", "covariance_world_enu_m2"}
               for row in inputs["drone_rtk_observations"])
    assert "reference_point" in observed
    case["method"] = "C_no_drone_rtk_joint"
    assert runtime.calibration_inputs(case)["drone_rtk_observations"] is None


def test_wrong_solver_case_identity_is_technical_failure_before_freeze(planned, tmp_path):
    _, plan = planned
    class WrongIdentity(FakeRuntime):
        def solve(self, **inputs):
            result = super().solve(**inputs)
            result["mc_seed"] = 95
            return result
    context = runner.preflight(plan, tmp_path / "output", "pilot")
    with pytest.raises(ValueError, match="solver result identity"):
        runner.execute(context, runtime_factory=WrongIdentity)
    assert not (context["output"] / "calibration_freeze.json").exists()
    assert not list((context["output"] / "cases").rglob("calibration.json"))
    failure = json.loads((context["output"] / "failure.json").read_text())
    assert failure["technical_execution_failure"] and failure["completed_cases"] == 0
