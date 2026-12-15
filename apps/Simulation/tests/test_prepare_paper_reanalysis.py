"""Independent small saved-input fixtures: preparation must never fit a model."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "campaigns/stereo_v1_1/prepare_paper_reanalysis.py"
spec = importlib.util.spec_from_file_location("paper_plan", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def dump(path, value):
    path.write_text(json.dumps(value) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pair_fixture(directory, count):
    dump(directory / "controller_result.json", {"controller_status": "science_completed"})
    (directory / "events.jsonl").write_text("\n".join(json.dumps(row) for row in [
        {"event": "science_start", "simulation_epoch": 0, "simulation_timestamp_ns": 100},
        {"event": "science_end", "simulation_epoch": 0, "simulation_timestamp_ns": 100 + count - 1},
    ]) + "\n")
    pairs, left, right = [], [], []
    # Include an out-of-science exposure; only the count in the window is eligible.
    for index in range(count + 1):
        stamp = 99 + index
        pairs.append({"pair_id": f"p{index}", "left_frame_id": f"l{index}", "right_frame_id": f"r{index}",
                      "simulation_epoch": 0, "left_image_timestamp_ns": stamp,
                      "right_image_timestamp_ns": stamp, "pair_midpoint_timestamp_ns": stamp, "pair_delta_ns": 0})
        for rows, side in ((left, "l"), (right, "r")):
            rows.append({"frame_id": f"{side}{index}", "simulation_epoch": 0, "image_timestamp_ns": stamp,
                         "detection_status": "DETECTED", "bbox_center_uv_px": [20, 30],
                         "image_width_px": 1280, "image_height_px": 720})
    for name, rows in (("paired_observations", pairs), ("observations_left", left), ("observations_right", right)):
        (directory / f"{name}.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")


@pytest.fixture
def campaign(tmp_path):
    root = tmp_path / "input"
    root.mkdir()
    slots, attempts, source_checksums = [], [], {}
    # Fixture census is written independently of the planner constants.
    combinations = [("G0", p, r) for p in ["P0", "P1", "P2", "P3", "P4", "V0"] for r in range(1, 6)]
    combinations += [("G1", p, r) for p in ["P0", "P4", "V0"] for r in range(1, 4)]
    for group, path, rep in combinations:
        run = f"{group}-{path}-R{rep:02d}"
        relative = f"raw/{run}/a01"
        directory = root / relative
        directory.mkdir(parents=True)
        attempt = {"run_id": run, "attempt_id": "a01", "recording_path": relative, "status": "VALID"}
        attempts.append(attempt)
        slots.append({"run_id": run, "rig_group": group, "path_id": path, "repetition": rep,
                      "status": "VALID", "attempts": [attempt]})
        for name in ["camera_truth", "image_index_summary", "observation_summary"]:
            dump(directory / f"{name}.json", {"fixture": name})
        dump(directory / "run_manifest.json", {"run_id": run, "attempt_id": "a01"})
        dump(directory / "qc_report.json", {"status": "VALID"})
        dump(directory / "effective_config.json", {
            "camera_center_frame": "gazebo_world_enu:east,north,up_m",
            "camera_ray_frame": "opencv_optical_rdf:right,down,forward",
            "vehicle_reference_link": "vehicle_reference_link"})
        pair_fixture(directory, 201 if path == "V0" else 200)
        for name in ["ground_truth", "image_index", "pair_index"]:
            (directory / f"{name}.jsonl").write_text('{}\n')
        (directory / "raw_images_or_lossless_bag").mkdir()
        checksum_text = "".join(f"{digest(f)}  {f.name}\n" for f in sorted(directory.iterdir()) if f.is_file())
        (directory / "checksums.sha256").write_text(checksum_text)
        source_checksums[f"{run}/a01"] = digest(directory / "checksums.sha256")
    failed = {"run_id": "G0-P0-R01", "attempt_id": "failed", "recording_path": "raw/failed", "status": "FAILED"}
    (root / failed["recording_path"]).mkdir()
    attempts.append(failed)
    dump(root / "run_status.json", {"planned_run_count": 39, "valid_run_count": 39, "run_slots": slots})
    dump(root / "manifest_actual.json", {"planned_run_count": 39, "actual_attempt_count": 40, "attempts": attempts})
    analysis = root / "analysis_versions/analysis_fixture"
    analysis.mkdir(parents=True)
    algorithm = {}
    archive_path = root / "source_evidence/frozen_analysis_source_snapshot_001/analysis_sources.zip"
    archive_path.parent.mkdir(parents=True)
    with zipfile.ZipFile(archive_path, "w") as archive:
        for name in ["calibration_solver.py", "analyze_campaign.py", "generate_sensor_observations.py",
                     "generate_drone_rtk_observations.py"]:
            source = f"# inert archived fixture: {name}\n".encode()
            archive.writestr(f"apps/Simulation/campaigns/stereo_v1_1/{name}", source)
            algorithm[name] = hashlib.sha256(source).hexdigest()
    protocol_path = root / "frozen_protocol/spec.json"
    protocol_path.parent.mkdir()
    dump(protocol_path, {"vehicle": {"reference_link": "vehicle_reference_link",
                                    "reference_definition_inspected": "project_defined_vehicle_reference_at_base_link_origin",
                                    "reference_offset_parent_m_inspected": [0, 0, 0]}})
    protocol_identity = {"source": "frozen_protocol/spec.json", "sha256": digest(protocol_path)}
    dump(analysis / "analysis_freeze.json", {"algorithm_sha256": algorithm, "source_protocol": protocol_identity})
    dump(analysis / "analysis_run_manifest.json", {"analysis_id": "analysis_fixture", "algorithm_sha256": algorithm,
                                                   "source_attempt_checksums_sha256": source_checksums,
                                                   "source_protocol": protocol_identity})
    dump(root / "analysis_latest.json", {"analysis_id": "analysis_fixture",
                                         "analysis_freeze_sha256": digest(analysis / "analysis_freeze.json")})
    return root


def test_plan_cli_preserves_inputs_and_plans_exact_matrix(campaign, tmp_path):
    before = {p.relative_to(campaign): digest(p) for p in campaign.rglob("*") if p.is_file()}
    output = tmp_path / "plan.json"
    result = subprocess.run([sys.executable, str(SCRIPT), "--campaign-root", str(campaign), "--output", str(output)],
                            text=True, capture_output=True, check=False)
    assert result.returncode == 0, result.stderr
    plan = json.loads(output.read_text())
    assert plan["mode"] == "PLAN_ONLY" and plan["execution_status"] == "NOT_RUN"
    assert plan["audit"]["historical_attempt_directory_count"] == 40
    assert plan["audit"]["selected_raw_run_count"] == 39
    assert plan["audit"]["paper_input_run_count"] == 30
    assert plan["audit"]["g0_ground_truth_integrity"].startswith("PASS")
    assert plan["coordinate_contract"]["reference_alias_basis"]["sha256"] == digest(campaign / "frozen_protocol/spec.json")
    cases = plan["cases"]
    assert plan["case_count"] == len(cases) == len({r["case_key"] for r in cases}) == 18000
    assert Counter(r["imu_sigma_deg"] for r in cases) == {v: 3000 for v in [.001, .005, .01, .02, .05, .1]}
    assert {r["trial_index"] for r in cases} == set(range(0, 100, 5))
    assert Counter(r["method"] for r in cases) == {v: 6000 for v in ["A_rtk_independent", "B_rtk_joint", "C_no_drone_rtk_joint"]}
    assert Counter(r["attitude_variant"] for r in cases) == {"YAW_ONLY": 9000, "RPY_IMU": 9000}
    assert all(r["evaluation_run_id"] == "G0-V0-" + r["calibration_run_id"].split("-")[-1] for r in cases)
    assert all(r["execution_status"] == "NOT_RUN" for r in cases)
    assert len([r for r in plan["raw_runs"] if r["planned_for_paper"]]) == 30
    assert {r["pairs"]["finite_in_image_both_detected_science_pairs"] for r in plan["raw_runs"]
            if r["run_id"].startswith("G0-V0")} == {201}
    assert "ALL" in plan["analysis_contract"]["validation"]
    assert plan["analysis_contract"]["historical_final_paper_match"].startswith("NOT_ESTABLISHED")
    assert not Path(plan["campaign_root_from_plan_directory"]).is_absolute()
    assert {p.relative_to(campaign): digest(p) for p in campaign.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize("target", ["raw/G0-P0-R01/a01/ground_truth.jsonl", "raw/G1-P4-R03/a01/run_manifest.json"])
def test_missing_selected_input_rejected_before_output(campaign, tmp_path, target):
    (campaign / target).unlink()
    output = tmp_path / "missing.json"
    with pytest.raises((OSError, ValueError)):
        module.prepare_plan(campaign, output)
    assert not output.exists()


@pytest.mark.parametrize("name", ["camera_truth.json", "ground_truth.jsonl"])
def test_modified_metadata_and_frozen_hash_are_rejected(campaign, tmp_path, name):
    (campaign / "raw/G0-P0-R01/a01" / name).write_text('{"changed":true}\n')
    with pytest.raises(ValueError, match="metadata hash mismatch"):
        module.prepare_plan(campaign, tmp_path / "changed.json")
    assert not (tmp_path / "changed.json").exists()
    freeze = campaign / "analysis_versions/analysis_fixture/analysis_freeze.json"
    freeze.write_text('{}\n')
    with pytest.raises(ValueError, match="frozen analysis checksum"):
        module.prepare_plan(campaign, tmp_path / "freeze.json")


def test_output_protection_checks_even_before_input_read(tmp_path):
    root = tmp_path / "input"
    root.mkdir()
    existing = tmp_path / "existing.json"
    existing.write_text("preserve")
    with pytest.raises(ValueError, match="already exists"):
        module.prepare_plan(root, existing)
    assert existing.read_text() == "preserve"
    with pytest.raises(ValueError, match="outside"):
        module.prepare_plan(root, root / "new.json")
    alias = tmp_path / "alias"
    alias.symlink_to(root, target_is_directory=True)
    with pytest.raises(ValueError, match="outside"):
        module.prepare_plan(root, alias / "new.json")
    assert not (root / "new.json").exists()


def test_duplicate_census_and_historical_directory_loss_rejected(campaign, tmp_path):
    status_path = campaign / "run_status.json"
    status = json.loads(status_path.read_text())
    original = status["run_slots"][-1]
    status["run_slots"][-1] = status["run_slots"][0]
    dump(status_path, status)
    with pytest.raises(ValueError, match="39-run census"):
        module.prepare_plan(campaign, tmp_path / "duplicate.json")
    status["run_slots"][-1] = original
    dump(status_path, status)
    (campaign / "raw/failed").rmdir()
    with pytest.raises(ValueError, match="historical raw attempt"):
        module.prepare_plan(campaign, tmp_path / "lost.json")


def test_pair_count_excludes_nondetection_and_out_of_bounds_and_rejects_reuse(tmp_path):
    pair_fixture(tmp_path, 3)
    path = tmp_path / "observations_left.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    rows[1]["detection_status"] = "NOT_DETECTED"
    rows[2]["bbox_center_uv_px"] = [1280, 30]
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    counts = module._science_pairs(tmp_path)
    assert counts["synchronized_science_pairs"] == 3
    assert counts["both_detected_science_pairs"] == 2
    assert counts["finite_in_image_both_detected_science_pairs"] == 1
    pairs = tmp_path / "paired_observations.jsonl"
    with pairs.open("a") as stream:
        stream.write(pairs.read_text().splitlines()[1] + "\n")
    with pytest.raises(ValueError, match="reused"):
        module._science_pairs(tmp_path)


def test_source_path_escape_rejected(tmp_path):
    with pytest.raises(ValueError, match="escapes"):
        module._inside(tmp_path, "../outside")
