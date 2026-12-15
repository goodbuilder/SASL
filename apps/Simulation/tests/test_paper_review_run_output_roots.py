from __future__ import annotations

import importlib.util
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SIM_ROOT = REPOSITORY_ROOT / "apps" / "Simulation"
PERMUTATION_SCRIPT = SIM_ROOT / "campaigns/stereo_v1_1/run_paper_review_permutation_analysis.py"
INITIAL_YAW_SCRIPT = SIM_ROOT / "campaigns/stereo_v1_1/run_initial_yaw_sensitivity.py"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    "name,path,root_name",
    [
        ("review_permutation_source", PERMUTATION_SCRIPT, "PROJECT"),
        ("review_initial_yaw_source", INITIAL_YAW_SCRIPT, "REPO_ROOT"),
    ],
)
def test_campaign_source_resolves_repository_root_independent_of_cwd(name, path, root_name, tmp_path):
    module = load_module(name, path)
    assert getattr(module, root_name).resolve() == REPOSITORY_ROOT.resolve()
    output = module.resolve_output_directory(REPOSITORY_ROOT, None, "smoke_001")
    assert output == (SIM_ROOT / "outputs" / "paper_review_resolution" / "smoke_001").resolve()
    assert not output.exists()


@pytest.mark.parametrize(
    "name,path",
    [
        ("review_permutation_cli", PERMUTATION_SCRIPT),
        ("review_initial_yaw_cli", INITIAL_YAW_SCRIPT),
    ],
)
def test_cli_help_and_relative_output_root_work_from_another_directory(name, path, tmp_path):
    env_python = REPOSITORY_ROOT / ".venv/bin/python"
    help_run = subprocess.run(
        [str(env_python), str(path), "--help"], cwd=tmp_path,
        check=True, capture_output=True, text=True,
    )
    assert "--output-root" in help_run.stdout
    assert "--run-id" in help_run.stdout
    if name == "review_initial_yaw_cli":
        assert "--detector-observations-root" in help_run.stdout
        assert "--detector-source-manifest" in help_run.stdout


@pytest.mark.parametrize(
    "name,path",
    [
        ("review_permutation_validation", PERMUTATION_SCRIPT),
        ("review_initial_yaw_validation", INITIAL_YAW_SCRIPT),
    ],
)
def test_output_root_rejects_escape_and_run_id_rejects_path_components(name, path, tmp_path):
    module = load_module(name, path)
    with pytest.raises(ValueError, match="output_root must (be under|resolve inside)"):
        module.resolve_output_directory(REPOSITORY_ROOT, tmp_path / "outside", "safe")
    with pytest.raises(ValueError, match="output_root must (be under|resolve inside)"):
        module.resolve_output_directory(REPOSITORY_ROOT, SIM_ROOT / "outputs/unignored", "safe")
    with pytest.raises(ValueError, match="run_id"):
        module.resolve_output_directory(REPOSITORY_ROOT, None, "../escape")


def test_initial_yaw_accepts_canonical_reviewer_gate_run_root():
    module = load_module("review_initial_yaw_reviewer_root", INITIAL_YAW_SCRIPT)
    reviewer_root = SIM_ROOT / "outputs" / "reviewer_gate_runs" / "campaign_001"
    output = module.resolve_output_directory(REPOSITORY_ROOT, reviewer_root, "initial_yaw")
    assert output == (reviewer_root / "supplemental" / "initial_yaw").resolve()
    assert module.is_reviewer_gate_run_root(REPOSITORY_ROOT, reviewer_root)
    assert not output.exists()
    with pytest.raises(ValueError, match="requires explicit replacement-detector"):
        module.validate_output_input_mode(REPOSITORY_ROOT, output, None, None)
    with pytest.raises(ValueError, match="run_id='initial_yaw'"):
        module.resolve_output_directory(REPOSITORY_ROOT, reviewer_root, "other")


def test_initial_yaw_root_discovery_does_not_require_ignored_recordings(tmp_path):
    module = load_module("review_initial_yaw_root_without_recordings", INITIAL_YAW_SCRIPT)
    clone_root = tmp_path / "checkout"
    script = clone_root / "apps/Simulation/campaigns/stereo_v1_1/run_initial_yaw_sensitivity.py"
    script.parent.mkdir(parents=True)
    script.write_text("# root marker\n", encoding="utf-8")
    assert module.find_repo_root(script) == clone_root
    assert not (clone_root / "apps/Simulation/recordings").exists()


def test_fresh_yaw_runtime_selects_only_manifest_routed_detector_pairs(tmp_path):
    module = load_module("review_initial_yaw_fresh_pairs", INITIAL_YAW_SCRIPT)
    observations_root = tmp_path / "replay/preprocessing/observations"
    old_pair = {"pair_id": "pair-001", "left_uv_px": [10.0, 20.0], "right_uv_px": [30.0, 40.0]}
    fresh_pair = {"pair_id": "pair-001", "left_uv_px": [111.0, 222.0], "right_uv_px": [333.0, 444.0]}
    calls = []

    def image_pairs(_root, _slot, observations_root=None):
        calls.append(observations_root)
        if observations_root is None:
            return [old_pair], {"both_detected_science_pair_count": 1}
        return [fresh_pair], {"both_detected_science_pair_count": 1, "nominal_science_pair_count": 2}

    class FakeExistingRuntime:
        def __init__(self, context):
            self.context = context
            self.pair_cache = {}
            self.analyzer = SimpleNamespace(_image_pairs=image_pairs)

    context = {
        "root": tmp_path / "raw",
        "slots": {"G0-P0-R01": {"run_id": "G0-P0-R01"}},
        "protocol": {"camera": {"fx_px": 1, "fy_px": 1, "cx_px": 0, "cy_px": 0}},
    }
    source_entry = {
        "files_sha256": {"paired_observations.jsonl": "d" * 64},
    }
    bundle = {
        "observations_root": observations_root,
        "source_manifest_sha256": "a" * 64,
        "source_manifest": {
            "detector": {"model_sha256": "b" * 64},
            "run_sources": {"G0-P0-R01": source_entry, "G0-V0-R01": source_entry},
        },
    }
    fresh_runtime_type = type("FreshRuntime", (module.FreshDetectorRuntimeMixin,
                                                 FakeExistingRuntime), {})
    runtime = fresh_runtime_type(context, bundle)
    selected = runtime.pairs("G0-P0-R01")
    assert selected == [fresh_pair]
    assert selected[0] != old_pair
    assert calls == [observations_root]
    assert runtime.detector_case_provenance("G0-P0-R01", "G0-V0-R01")[
        "calibration_detector_observations_sha256"] == "d" * 64


def test_fresh_yaw_rejects_missing_detector_manifest(tmp_path):
    module = load_module("review_initial_yaw_missing_manifest", INITIAL_YAW_SCRIPT)
    obs = tmp_path / "replay/preprocessing/observations"
    obs.mkdir(parents=True)
    context = {"root": tmp_path / "raw", "slots": {}}
    with pytest.raises(FileNotFoundError):
        module.validate_detector_bundle(context, obs, tmp_path / "missing_manifest.json")
    with pytest.raises(ValueError, match="both observations_root and detector source manifest"):
        module.validate_detector_bundle(context, obs, None)


def test_fresh_yaw_rejects_manifest_bound_to_different_campaign(tmp_path):
    module = load_module("review_initial_yaw_mismatched_manifest", INITIAL_YAW_SCRIPT)
    raw_root = tmp_path / "raw"
    raw_root.mkdir()
    (raw_root / "run_status.json").write_text('{"campaign":"current"}\n', encoding="utf-8")
    replay_root = tmp_path / "replay"
    obs = replay_root / "preprocessing/observations"
    obs.mkdir(parents=True)
    (replay_root / "replay_input_freeze.json").write_text("{}\n", encoding="utf-8")
    manifest_path = tmp_path / "detector_source_manifest.json"
    manifest_path.write_text(json.dumps({
        "schema_version": "stereo_v1_1_detector_source_manifest_v1",
        "observation_root_contract": (
            "all relative_observation_directory values resolve only under --detector-observations-root"),
        "source_campaign_status_sha256": "0" * 64,
        "run_sources": {},
    }), encoding="utf-8")
    context = {"root": raw_root, "slots": {}}
    with pytest.raises(ValueError, match="different campaign status"):
        module.validate_detector_bundle(context, obs, manifest_path)


def test_initial_yaw_verification_receipt_binds_outputs_and_detector_inputs(tmp_path, monkeypatch):
    module = load_module("review_initial_yaw_verification", INITIAL_YAW_SCRIPT)
    monkeypatch.setattr(module, "REPO_ROOT", tmp_path)
    root = tmp_path / "apps/Simulation/outputs/reviewer_gate_runs/campaign_001/supplemental/initial_yaw"
    root.mkdir(parents=True)
    for name in ("results.jsonl", "summary_by_path_method_offset.csv",
                 "summary_by_flight_path_method_offset.csv", "manifest.json", "completion.json"):
        (root / name).write_text(name + "\n", encoding="utf-8")
    completion = {"status": "COMPLETE", "completed_case_offset_results": 2000}
    bundle = {"source_manifest_sha256": "a" * 64, "replay_input_freeze_sha256": "b" * 64}
    receipt = module.write_verification_receipt(root, completion, bundle)
    persisted = json.loads((root / "verification.json").read_text(encoding="utf-8"))
    assert receipt == persisted
    assert persisted["output_sha256"]["results.jsonl"] == hashlib.sha256(
        (root / "results.jsonl").read_bytes()).hexdigest()
    assert persisted["manifest_sha256"] == persisted["output_sha256"]["manifest.json"]
    assert persisted["detector_source_manifest_sha256"] == "a" * 64
    assert persisted["replay_input_freeze_sha256"] == "b" * 64
    assert persisted["old_cached_image_points_used"] is False
    assert persisted["archived_zero_offset_calibrations_used"] is False


def test_permutation_accepts_exact_future_reviewer_gate_artifact_root():
    module = load_module("review_permutation_reviewer_gate_root", PERMUTATION_SCRIPT)
    run_id = "gate_20261110_001"
    artifact_root = SIM_ROOT / "outputs" / "reviewer_gate_runs" / run_id / "supplemental" / "permutation"
    assert module.resolve_output_directory(REPOSITORY_ROOT, artifact_root, run_id) == artifact_root.resolve()
    assert module.reviewer_gate_run_id(REPOSITORY_ROOT, artifact_root.relative_to(REPOSITORY_ROOT)) == run_id
    with pytest.raises(ValueError, match="run_id must match reviewer_gate_runs"):
        module.resolve_output_directory(REPOSITORY_ROOT, artifact_root, "different_run")
    parser = module.build_parser()
    assert "reviewer_gate_runs/<RUN_ID>/supplemental/permutation" in parser.format_help()


def test_permutation_project_root_discovery_does_not_require_recordings(tmp_path):
    module = load_module("review_permutation_root_discovery", PERMUTATION_SCRIPT)
    repo_root = tmp_path / "checkout"
    script = repo_root / "apps/Simulation/campaigns/stereo_v1_1/runner.py"
    script.parent.mkdir(parents=True)
    script.touch()
    assert not (repo_root / "apps/Simulation/recordings").exists()
    assert module.find_project_root(script) == repo_root


def test_four_vector_audit_registers_seed_census_definitions_and_exact_inputs(tmp_path):
    module = load_module("review_permutation_four_vector_audit", PERMUTATION_SCRIPT)
    run_id = "G0-P2-R01"
    seeded_permutations, seeded_draws = module.generate_permutations(1234, 2, 3)
    pair_ids = ["pair-001", "pair-002", "pair-003"]
    observed = [[11.0, 12.0, 31.0, 32.0], [13.0, 14.0, 33.0, 34.0], [15.0, 16.0, 35.0, 36.0]]
    projected = [[1.0, 2.0, 3.0, 4.0], [2.0, 3.0, 4.0, 5.0], [3.0, 4.0, 5.0, 6.0]]
    vectors = [[o - p for o, p in zip(o_row, p_row)] for o_row, p_row in zip(observed, projected)]
    residual_rows = [
        {
            "run_id": run_id,
            "pair_id": pair_id,
            "observed_bbox_centers_uv_px": obs,
            "true_reference_projection_uv_px": proj,
            "paired_residual_vector_left_du_dv_right_du_dv_px": vector,
        }
        for pair_id, obs, proj, vector in zip(pair_ids, observed, projected, vectors)
    ]
    design = {
        "permutation_index_vectors": seeded_permutations,
        "pair_count_per_calibration": 3,
        "permutation_count": 2,
        "permutation_seed": 1234,
        "rng": "NumPy PCG64",
        "permutation_generation_draws": seeded_draws,
        "source_runs": [run_id],
        "fit_case_count": 3,
        "source_hashes": {run_id: {"raw/input.json": "a" * 64}},
        "evaluation_source_hashes": {"G0-V0-R01": {"raw/input.json": "b" * 64}},
        "inputs_and_runtime": {"protocol_sha256": "c" * 64},
    }
    mean = [sum(vector[index] for vector in vectors) / len(vectors) for index in range(4)]
    prepared_cases = [{"run_id": run_id, "selected_pair_ids": pair_ids, "residual_vectors_px": vectors,
                       "residual_component_mean_px": mean}]
    input_hashes = {
        name: (str(index) * 64)
        for index, name in enumerate(("registered_design.json", "case_inputs.jsonl", "residual_vectors.jsonl",
                                      "evaluation_inputs.jsonl"), start=1)
    }

    audit = module.build_four_vector_audit(design, prepared_cases, residual_rows, input_hashes)

    assert audit["status"] == "REGISTERED_BEFORE_FIT_EXECUTION"
    assert audit["permutation_seed"] == 1234
    assert audit["permutation_index_vectors"] == design["permutation_index_vectors"]
    assert audit["vector_component_order"] == module.FOUR_VECTOR_COMPONENTS
    assert audit["exact_source_inputs"][0]["selected_pair_ids"] == pair_ids
    assert audit["exact_source_inputs"][0]["four_component_residual_vectors_px"] == vectors
    assert audit["exact_source_inputs"][0]["residual_component_mean_px"] == mean
    assert audit["coordinate_contract"]["image_coordinate_order"] == "left (u,v), then right (u,v), pixels"
    assert audit["planned_vector_reassignments"] == 6
    assert audit["case_audits"][0]["all_permutations_preserve_whole_vector_rows"] is True
    broken = {**design, "permutation_index_vectors": [[1, 1, 2], [2, 1, 0]]}
    with pytest.raises(ValueError, match="complete pair-index permutation"):
        module.build_four_vector_audit(broken, prepared_cases, residual_rows, input_hashes)


def test_artifact_sha256_inventory_covers_registered_files(tmp_path):
    module = load_module("review_permutation_artifact_inventory", PERMUTATION_SCRIPT)
    names = module.REGISTERED_PREPARATION_ARTIFACTS + module.RUN_OUTPUT_ARTIFACTS
    for name in names:
        (tmp_path / name).write_text(name, encoding="utf-8")
    inventory = module.artifact_sha256_inventory(tmp_path, names)
    assert inventory == {name: hashlib.sha256(name.encode()).hexdigest() for name in names}


def test_external_detector_manifest_is_verified_and_selected_pixels_come_from_it(tmp_path, monkeypatch):
    module = load_module("review_permutation_detector_source", PERMUTATION_SCRIPT)
    observation_dir = tmp_path / "observations" / "G0-P2-R01" / "a01"
    observation_dir.mkdir(parents=True)
    files = {
        "observations_left.jsonl": '{"frame_id":"left:1","bbox_center_uv_px":[111.0,222.0]}\n',
        "observations_right.jsonl": '{"frame_id":"right:1","bbox_center_uv_px":[333.0,444.0]}\n',
        "paired_observations.jsonl": '{"pair_id":"pair-001","left_frame_id":"left:1","right_frame_id":"right:1"}\n',
        "observation_summary.json": json.dumps({"model_sha256": "a" * 64, "ultralytics_version": "test"}),
    }
    output_hashes = {}
    for name, content in files.items():
        (observation_dir / name).write_text(content, encoding="utf-8")
        output_hashes[name] = hashlib.sha256(content.encode()).hexdigest()
    receipt = {
        "status": "REPLAY_COMPLETE_NO_INFERENCE_ERRORS",
        "run_id": "G0-P2-R01",
        "attempt_id": "a01",
        "input_freeze_sha256": "b" * 64,
        "source_sha256": {"checksums.sha256": "c" * 64},
        "output_sha256": output_hashes,
    }
    (observation_dir / "replay_admission.json").write_text(json.dumps(receipt), encoding="utf-8")
    provenance = module.verify_detector_observation_manifest(observation_dir, "G0-P2-R01", "a01")
    assert provenance["model_sha256"] == "a" * 64
    assert provenance["old_cached_image_points_used"] is False

    from campaigns.stereo_v1_1 import analysis_inputs
    source_root = tmp_path / "raw_campaign"
    monkeypatch.setattr(module, "CAMPAIGN", source_root)
    monkeypatch.setattr(module, "OBSERVATIONS_ROOT", observation_dir.parent.parent)
    monkeypatch.setattr(analysis_inputs, "observation_directory",
                        lambda raw, slot, derived: observation_dir)
    slot = {"run_id": "G0-P2-R01", "attempts": [{"attempt_id": "a01"}]}
    resolved, routed_provenance = module.residual_observation_directory(None, slot, source_root / "a01")
    assert resolved == observation_dir
    assert routed_provenance["source_kind"] == "validated_detector_replay_manifest"

    # The selector receives only replay-derived rows. The intentionally
    # different legacy/cache row is not a parameter or a fallback candidate.
    legacy_cached_pair = {"pair_id": "pair-001", "left_uv_px": [10.0, 20.0], "right_uv_px": [30.0, 40.0]}
    new_pair = {"pair_id": "pair-001", "left_uv_px": [111.0, 222.0], "right_uv_px": [333.0, 444.0]}
    selected = module.select_pairs_by_frozen_ids([new_pair], ["pair-001"], source_label="test replay manifest")
    assert selected == [new_pair]
    assert selected[0] != legacy_cached_pair
    with pytest.raises(ValueError, match="unavailable"):
        module.select_pairs_by_frozen_ids([], ["pair-001"], source_label="test replay manifest")
    (observation_dir / "observations_left.jsonl").write_text(
        '{"frame_id":"left:1","bbox_center_uv_px":[10.0,20.0]}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="differs from replay manifest"):
        module.verify_detector_observation_manifest(observation_dir, "G0-P2-R01", "a01")


def test_source_copied_cli_exposes_future_replay_roots():
    module = load_module("review_permutation_detector_cli", PERMUTATION_SCRIPT)
    parser = module.build_parser()
    parsed = parser.parse_args([
        "prepare", "--campaign-root", "apps/Simulation/recordings/future_campaign",
        "--detector-observations-root", "apps/Simulation/outputs/future_replay/preprocessing/observations",
        "--analysis-root", "apps/Simulation/recordings/frozen_analysis",
        "--run-id", "detector_replay_001",
    ])
    assert parsed.campaign_root.endswith("future_campaign")
    assert parsed.detector_observations_root.endswith("preprocessing/observations")
    assert parsed.analysis_root.endswith("frozen_analysis")
