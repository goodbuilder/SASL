"""No optimizer/real triangulation: archived fixtures and injected evaluators."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
import test_run_paper_reanalysis as fixtures

base_campaign = fixtures.base_campaign
admission_fixture = fixtures.planned
dump, digest = fixtures.dump, fixtures.digest
SCRIPT = Path(__file__).resolve().parents[1] / "campaigns/stereo_v1_1/reuse_mc100_analysis.py"
spec = importlib.util.spec_from_file_location("mc100_reuse", SCRIPT)
reuse = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reuse)


def archived_fit(run_id, trial, method, variant):
    cameras = fixtures.sensor()["cameras"]
    return {**fixtures.calibration(), "method": method, "attitude_variant": variant,
            "calibration_run_id": run_id, "evaluation_run_id": f"G0-V0-{run_id[-3:]}", "mc_seed": trial,
            "observation_count": 200, "selected_pair_ids": [f"p{i}" for i in range(1, 201)],
            "fixed_camera_centers_world_m": {s: c["optical_center_rtk_position_world_enu_m"] for s, c in cameras.items()},
            "imu_prior_means_rad": {s: c["camera_imu_roll_pitch_mean_optical_rad"] for s, c in cameras.items()},
            "imu_prior_covariance_rad2": {s: c["camera_imu_roll_pitch_covariance_optical_rad2"] for s, c in cameras.items()},
            "optimizer_policy": {"loss": "Huber", "f_scale_standardized_residual": 1.345, "pixel_sigma_px": 1.0}}


@pytest.fixture
def context(admission_fixture, tmp_path):
    root, _ = admission_fixture
    analysis = root / "analysis_versions/analysis_fixture"
    manifest_path = analysis / "calibration_freeze_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    for relative in list(manifest):
        directory = analysis / Path(relative).parent
        # The independent fixture contains only five R01/MC000 bundles.
        run_id = next(part for part in directory.parts if part.startswith("G0-P"))
        results = [archived_fit(run_id, 0, m, v) for m in ["A_rtk_independent", "B_rtk_joint", "C_no_drone_rtk_joint"]
                   for v in ["YAW_ONLY", "RPY_IMU"]]
        dump(directory / "calibration_results.json", {"results": results})
        checksums = json.loads((directory / "calibration_checksums.json").read_text())
        checksums["calibration_results.json"] = digest(directory / "calibration_results.json")
        dump(directory / "calibration_checksums.json", checksums)
        manifest[relative] = digest(directory / "calibration_checksums.json")
    dump(manifest_path, manifest)
    freeze_path = analysis / "analysis_freeze.json"
    freeze = json.loads(freeze_path.read_text())
    freeze["primary_calibration_checksums_manifest_sha256"] = digest(manifest_path)
    dump(freeze_path, freeze)
    latest = json.loads((root / "analysis_latest.json").read_text())
    latest["analysis_freeze_sha256"] = digest(freeze_path)
    dump(root / "analysis_latest.json", latest)
    parent = tmp_path / "admission_with_fits.json"
    reuse.prep.prepare_plan(root, parent)
    ctx = reuse.runner.preflight(parent, tmp_path / "output", "pilot")
    archives = reuse.admit_archives(ctx, ctx["cases"])
    return reuse.configure_context(ctx, ctx["cases"], archives)


class FakeArchiveRuntime(reuse.ArchiveReuseRuntime):
    optimizer_calls = 0

    def __init__(self, context):
        self.context = context
        self.calls = 0
        self._bundle_cache_key, self._bundle_cache = None, None
        def forbidden_optimizer(**kwargs):
            type(self).optimizer_calls += 1
            raise AssertionError("optimizer is forbidden for archive reuse")
        self.solver = SimpleNamespace(solve_calibration=forbidden_optimizer)

    def calibration_inputs(self, case):
        inputs = fixtures.FakeRuntime.calibration_inputs(self, case)
        inputs["image_pairs"] = [fixtures.pair(i) for i in range(1, 201)]
        self._matching_fit(inputs)
        return inputs

    def solve(self, **inputs):
        self.calls += 1
        return super().solve(**inputs)

    def evaluate(self, case, calibration):
        return fixtures.FakeRuntime.evaluate(self, case, calibration)


def test_actual_mc100_and_mc20_identities_are_distinct_from_parent_18k():
    cases = reuse.reuse_cases()
    assert len(cases) == len({r["case_key"] for r in cases}) == 15000
    assert {r["imu_sigma_deg"] for r in cases} == {.02}
    assert {r["trial_index"] for r in cases} == set(range(100))
    subset = {r["case_key"]: r for r in cases if r["trial_index"] % 5 == 0}
    parent_subset = {r["case_key"]: r for r in reuse.prep._cases() if r["imu_sigma_deg"] == .02}
    assert len(subset) == 3000 and subset == parent_subset
    assert len({r["calibration_run_id"] for r in cases}) == 25


def test_fake_persistence_reuses_values_without_optimizer_and_hands_off_to_summary(context):
    from campaigns.stereo_v1_1.paper_reanalysis_statistics import summarize_cases
    root = context["root"]
    before = {p.relative_to(root): digest(p) for p in root.rglob("*") if p.is_file()}
    FakeArchiveRuntime.optimizer_calls = 0
    assert reuse.execute_reuse(context, runtime_factory=FakeArchiveRuntime)["completed_cases"] == 30
    assert FakeArchiveRuntime.optimizer_calls == 0
    output = context["output"]
    plan = json.loads((output / "reuse_plan.json").read_text())
    parent = json.loads((output / "original_plan.json").read_text())
    assert plan["case_count"] == 30 and parent["case_count"] == 18000
    assert "TEMPLATE_ONLY" in plan["parent_plan_role"] and plan["cases"] == context["cases"]
    assert plan["calibration_recomputed"] is plan["sensor_regenerated"] is plan["new_flight"] is False
    index = [json.loads(line) for line in (output / "result_index.jsonl").read_text().splitlines()]
    records = [json.loads((output / r["result_path"]).read_text()) for r in index]
    for record in records:
        case = record["case"]
        assert record["calibration"] == archived_fit(case["calibration_run_id"], case["trial_index"],
                                                      case["method"], case["attitude_variant"])
    summary = summarize_cases(records, plan["cases"])
    assert summary["case_count"] == 30
    assert all(group["angle_errors_deg"]["differential_yaw_error_deg"]["mean"] == 2 for group in summary["groups"])
    manifest = json.loads((output / "execution_manifest.json").read_text())
    assert manifest["execution_plan_sha256"] == digest(output / "reuse_plan.json")
    for name in ["reuse_mc100_analysis.py", "paper_reanalysis_statistics.py"]:
        assert digest(output / "source_snapshot" / name) == manifest["code_sha256"][name]
    assert {p.relative_to(root): digest(p) for p in root.rglob("*") if p.is_file()} == before


def test_archive_bundle_tampering_is_rejected_in_admission_and_runtime(context):
    key = next(iter(context["archives"]))
    path = context["root"] / context["archives"][key]["bundle_path"]
    path.write_text('{"results": []}\n')
    with pytest.raises(ValueError, match="checksum mismatch"):
        reuse.admit_archives(context, context["cases"])
    runtime = FakeArchiveRuntime(context)
    with pytest.raises(ValueError, match="changed after admission"):
        runtime.calibration_inputs(context["cases"][0])
    assert not context["output"].exists()


@pytest.mark.parametrize("alter", ["pair_ids", "center", "prior", "method_rtk"])
def test_archived_condition_mismatch_refused_without_optimizer(context, alter):
    runtime = FakeArchiveRuntime(context)
    case = context["cases"][0]
    inputs = runtime.calibration_inputs(case)
    if alter == "pair_ids":
        inputs["image_pairs"][0]["pair_id"] = "other"
    elif alter == "center":
        inputs["sensor_observations"]["cameras"]["left"]["optical_center_rtk_position_world_enu_m"][0] += 1
    elif alter == "prior":
        inputs["sensor_observations"]["cameras"]["left"]["camera_imu_roll_pitch_mean_optical_rad"][0] += .1
    else:
        inputs["drone_rtk_observations"] = None
    with pytest.raises(ValueError, match="selection differs|sensor center/mean/prior|RTK method isolation"):
        runtime.solve(**inputs)
    assert FakeArchiveRuntime.optimizer_calls == 0


def test_lookup_returns_independent_copy_and_c_gets_no_rtk(context):
    runtime = FakeArchiveRuntime(context)
    case = next(r for r in context["cases"] if r["method"] == "C_no_drone_rtk_joint")
    inputs = runtime.calibration_inputs(case)
    assert inputs["drone_rtk_observations"] is None
    first = runtime.solve(**inputs)
    first["selected_pair_ids"][0] = "mutated_return"
    second = runtime.solve(**inputs)
    assert second["selected_pair_ids"][0] == "p1"


def test_reuse_default_cli_never_executes_or_creates_output(context, monkeypatch, capsys):
    monkeypatch.setattr(reuse, "preflight", lambda *args: context)
    def forbidden(*args, **kwargs):
        raise AssertionError("default CLI must not execute")
    monkeypatch.setattr(reuse, "execute_reuse", forbidden)
    assert reuse.main(["--plan", str(context["plan_path"]), "--output", str(context["output"])]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output["execution_status"] == "NOT_RUN" and output["calibration_recomputed"] is False
    assert not context["output"].exists()


def test_technical_evaluation_failure_preserves_reused_fits(context):
    class Failing(FakeArchiveRuntime):
        def evaluate(self, *args):
            raise RuntimeError("fixture evaluation failure")
    with pytest.raises(RuntimeError, match="fixture evaluation failure"):
        reuse.execute_reuse(context, runtime_factory=Failing)
    assert (context["output"] / "reuse_plan.json").exists()
    assert (context["output"] / "calibration_freeze.json").exists()
    assert not (context["output"] / "reuse_completion.json").exists()
    failure = json.loads((context["output"] / "failure.json").read_text())
    assert failure["technical_execution_failure"] and failure["phase"] == "evaluation"


def test_gt_reporting_cache_is_consumed_only_after_each_fake_reconstruction(tmp_path):
    events = []
    (tmp_path / "ground_truth.jsonl").write_text('{}\n')
    class FakeTruth:
        def __init__(self, rows):
            assert events[-1] == "reconstruct"
            events.append("read_gt")
            list(rows)
        def align(self, epoch, timestamp):
            events.append("align")
            return SimpleNamespace(status="EXACT", position_world_enu_m=[0, 0, 0])
    def reconstruct(*args, **kwargs):
        events.append("reconstruct")
        return SimpleNamespace(tolist=lambda: [[0, 0, 1], [0, 0, 2]])
    def camera_truth(path):
        events.append("camera_truth")
        return {}
    runtime = object.__new__(reuse.ArchiveReuseRuntime)
    runtime.context = {"root": tmp_path, "raw": {"G0-V0-R01": {"recording_path": ".", "pairs": {
        "synchronized_science_pairs": 2, "both_detected_science_pairs": 2}}}}
    runtime._gt_cache, runtime._camera_truth_cache = {}, {}
    runtime.pairs = lambda run: [fixtures.pair(0), fixtures.pair(1)]
    runtime.solver = SimpleNamespace(triangulate_stereo_pairs=reconstruct)
    runtime.truth_type = FakeTruth
    runtime.analyzer = SimpleNamespace(_camera_truth=camera_truth, _attitude_trace=lambda *args: {})
    runtime.intrinsics = {}
    for _ in range(2):
        evaluation, samples = runtime.evaluate({"evaluation_run_id": "G0-V0-R01"}, fixtures.calibration())
        assert evaluation["status"] == "EVALUATED" and len(samples) == 2
    assert events == ["reconstruct", "read_gt", "align", "align", "camera_truth", "reconstruct", "align", "align"]
