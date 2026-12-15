#!/usr/bin/env python3
"""Prepare/execute a NEW paper analysis only with an explicit --execute flag.

Without --execute this command reads/validates inputs and creates no output.
The runner owns new output directories; the campaign and old analysis are read
only. No noise generator, capture, path-selection or old evaluation helper is
called. It does not recover or assert equality to the unavailable final paper.

Compatibility boundary: ExistingRuntime alone uses analyze_campaign's private
readers _image_pairs, _interpolate_rtk, _select_time_stratified, _camera_truth
and _attitude_trace. Their current file hashes are recorded. Calibration and
triangulation use calibration_solver's public API. Replace this adapter if
those helper contracts change; do not call the old pipeline's writing helpers.
Positions are ENU E/N/U metres, camera rays optical RDF, attitude radians.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import sys
from pathlib import Path

# Direct-script and module execution use the same repository-owned preparer.
SIM_ROOT = Path(__file__).resolve().parents[2]
if str(SIM_ROOT) not in sys.path:
    sys.path.insert(0, str(SIM_ROOT))
from campaigns.stereo_v1_1 import prepare_paper_reanalysis as prep

BASE_SIGMA_DEG = 0.02
RTK_FIELDS = ("position_world_enu_m", "covariance_world_enu_m2")
SIDES = ("left", "right")
CAMERA_FIELDS = ("optical_center_rtk_position_world_enu_m",
                 "camera_imu_roll_pitch_mean_optical_rad",
                 "camera_imu_roll_pitch_covariance_optical_rad2")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write_json(path, value):
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
    with path.open("x", encoding="utf-8") as stream:
        stream.write(encoded)
        stream.flush()
        os.fsync(stream.fileno())
    return prep._sha(path)


def verify_hashes(root, hashes):
    for relative, expected in hashes.items():
        require(prep._sha(prep._inside(root, relative)) == expected, f"input hash mismatch: {relative}")


def verify_zero_pose(payload):
    """Check recorded camera-link FLU quaternion against nominal north/+20deg.

    Rz_world(90deg) Ry_link(-20deg) gives the nominal link quaternion below;
    FLU-to-optical RDF changes its basis, not this recorded XYZW quaternion.
    q and -q are equivalent. This is an admission check, never a fitted input.
    """
    a, b = math.sin(math.radians(10)) / math.sqrt(2), math.cos(math.radians(10)) / math.sqrt(2)
    nominal = (a, -a, b, b)
    for side in SIDES:
        q = payload["camera_payloads"][side]["observed_optical_orientation_world_from_entity_xyzw"]
        require(len(q) == 4 and all(math.isfinite(x) for x in q), "invalid recorded camera quaternion")
        length = math.sqrt(sum(x * x for x in q))
        require(length > 0, "zero recorded camera quaternion")
        q = [x / length for x in q]
        distance = min(math.dist(q, nominal), math.dist(q, [-x for x in nominal]))
        require(distance < 1e-7, "IMU rescaling requires verified nominal G0 roll/pitch/yaw zero")


def scaled_cameras(sensor, sigma_deg):
    """Reuse fixed standardized 0.02deg errors; no draw and no runtime truth."""
    require(sigma_deg in prep.IMU_LEVELS_DEG, "undeclared IMU sigma")
    require(set(sensor["cameras"]) == set(SIDES), "sensor camera set mismatch")
    base_variance = math.radians(BASE_SIGMA_DEG) ** 2
    variance = math.radians(sigma_deg) ** 2
    result = {}
    for side in SIDES:
        source = sensor["cameras"][side]
        mean = source["camera_imu_roll_pitch_mean_optical_rad"]
        cov = source["camera_imu_roll_pitch_covariance_optical_rad2"]
        require(len(mean) == 2 and all(math.isfinite(x) for x in mean), "invalid IMU mean")
        require(len(cov) == 2 and all(len(row) == 2 for row in cov), "invalid IMU covariance")
        require(all(math.isclose(cov[i][j], base_variance if i == j else 0.0,
                                 rel_tol=1e-12, abs_tol=1e-18) for i in range(2) for j in range(2)),
                "source IMU prior is not diagonal 0.02deg")
        center = source["optical_center_rtk_position_world_enu_m"]
        require(len(center) == 3 and all(math.isfinite(x) for x in center), "invalid ENU camera center")
        result[side] = {"optical_center_rtk_position_world_enu_m": list(center),
                        "camera_imu_roll_pitch_mean_optical_rad": [x * (sigma_deg / BASE_SIGMA_DEG) for x in mean],
                        "camera_imu_roll_pitch_covariance_optical_rad2": [[variance, 0.0], [0.0, variance]]}
    return {"cameras": result}


def stage_cases(plan, stage):
    require(stage in ("pilot", "main"), "unknown stage")
    require(plan.get("case_count") == 18000 and plan.get("cases") == prep._cases(), "plan case matrix mismatch")
    cases = plan["cases"]
    if stage == "pilot":
        cases = [r for r in cases if r["imu_sigma_deg"] == BASE_SIGMA_DEG and
                 r["trial_index"] == 0 and r["calibration_run_id"].endswith("-R01")]
    require(len(cases) == (30 if stage == "pilot" else 18000), "stage cardinality mismatch")
    return cases


def preflight(plan_path, output, stage):
    """Read-only admission, including archived sensor checksums; no model import."""
    plan_path = plan_path.resolve(strict=True)
    plan = prep._json(plan_path)
    require(plan.get("schema_version") == "paper_reanalysis_plan_v1" and
            plan.get("mode") == "PLAN_ONLY" and plan.get("execution_status") == "NOT_RUN", "not a preparation plan")
    require(plan.get("preparer_sha256") == prep._sha(Path(prep.__file__)), "preparer changed since plan creation")
    require(not Path(plan["campaign_root_from_plan_directory"]).is_absolute(), "plan root locator must be relative")
    root = (plan_path.parent / plan["campaign_root_from_plan_directory"]).resolve(strict=True)
    require(not output.exists() and not output.is_symlink(), "output already exists; partial results must be preserved")
    output = output.resolve()
    require(not output.is_relative_to(root) and not root.is_relative_to(output), "output overlaps campaign input")
    require(output.parent.is_dir(), "output parent must already exist")
    cases = stage_cases(plan, stage)
    hashes = dict(plan["source_sha256"])
    require(bool(hashes), "empty input identity")
    verify_hashes(root, hashes)
    status = prep._json(root / "run_status.json")
    slots = {r["run_id"]: r for r in status["run_slots"]}
    raw = {r["run_id"]: r for r in plan["raw_runs"]}
    require(len(slots) == len(status["run_slots"]) == len(raw) == len(plan["raw_runs"]) == 39,
            "raw census mismatch")
    require(set(slots) == set(raw), "plan raw identities differ from saved status")
    analysis_id = plan["source_analysis_id"]
    require(analysis_id == prep._json(root / "analysis_latest.json")["analysis_id"], "analysis pointer mismatch")
    analysis = prep._inside(root, f"analysis_versions/{analysis_id}")
    freeze_path = analysis / "analysis_freeze.json"
    freeze = prep._json(freeze_path)
    manifest_path = analysis / "analysis_run_manifest.json"
    source_manifest = prep._json(manifest_path)
    protocol_path = prep._inside(root, freeze["source_protocol"]["source"])
    required = {"run_status.json", "manifest_actual.json", "analysis_latest.json", prep.SNAPSHOT,
                freeze_path.relative_to(root).as_posix(), manifest_path.relative_to(root).as_posix(),
                protocol_path.relative_to(root).as_posix()}
    for run_id, row in raw.items():
        slot = slots[run_id]
        selected = slot["attempts"][-1]
        require(row["attempt_id"] == selected["attempt_id"] and row["recording_path"] == selected["recording_path"]
                and row["saved_qc_status"] == slot["status"] and slot["status"] in prep.VALID,
                f"plan/status disagreement: {run_id}")
        directory = prep._inside(root, row["recording_path"])
        names = ["checksums.sha256", *prep.METADATA]
        if run_id.startswith("G0-"):
            names += [*prep.PAIR_FILES, "ground_truth.jsonl"]
            verify_zero_pose(prep._json(directory / "camera_truth.json"))
            pairs = prep._science_pairs(directory)
            require(pairs == row["pairs"], f"science admission changed: {run_id}")
            require(pairs["both_detected_science_pairs"] == pairs["finite_in_image_both_detected_science_pairs"],
                    "all-detected evaluation requires finite in-image observations")
            # The legacy reader uses image_index only to find the last exposure.
            checksums = {l.split(maxsplit=1)[1].lstrip("*"): l.split(maxsplit=1)[0]
                         for l in (directory / "checksums.sha256").read_text().splitlines() if l.strip()}
            extra = directory / "image_index.jsonl"
            require(prep._sha(extra) == checksums[extra.name], "raw image index checksum mismatch")
            hashes[extra.relative_to(root).as_posix()] = checksums[extra.name]
        required.update((directory / n).relative_to(root).as_posix() for n in names)
    require(required.issubset(plan["source_sha256"]), "plan omits required raw or frozen input hashes")
    protocol = prep._json(protocol_path)
    require(freeze["source_protocol"] == source_manifest["source_protocol"] and
            prep._sha(protocol_path) == freeze["source_protocol"]["sha256"], "protocol identity mismatch")
    vehicle = protocol["vehicle"]
    require(vehicle.get("reference_definition_inspected") == "project_defined_vehicle_reference_at_base_link_origin"
            and vehicle.get("reference_offset_parent_m_inspected") == [0, 0, 0], "unknown vehicle reference alias")
    require(protocol["camera"]["physical_pose_groups"]["G0"] == {"heading_left_deg": 0, "heading_right_deg": 0},
            "G0 nominal heading contract changed")
    frozen_cases_path = analysis / "calibration_freeze_manifest.json"
    frozen_cases_sha = prep._sha(frozen_cases_path)
    require(frozen_cases_sha == freeze["primary_calibration_checksums_manifest_sha256"], "calibration manifest changed")
    hashes[frozen_cases_path.relative_to(root).as_posix()] = frozen_cases_sha
    frozen_cases = prep._json(frozen_cases_path)
    reused = {}
    shared_sensor_hashes = {}
    for run_id, trial in sorted({(r["calibration_run_id"], r["trial_index"]) for r in cases}):
        attempt = raw[run_id]["attempt_id"]
        relative = f"derived/{run_id}/{attempt}/trial_{trial:03d}/Y0/matched_200"
        directory = prep._inside(analysis, relative)
        checksums_path = directory / "calibration_checksums.json"
        expected = frozen_cases[f"{relative}/calibration_checksums.json"]
        require(prep._sha(checksums_path) == expected, "archived case checksum manifest changed")
        hashes[checksums_path.relative_to(root).as_posix()] = expected
        checksums = prep._json(checksums_path)
        for name in ("sensor_observations.json", "drone_rtk_observations.jsonl", "trial_config.json",
                     "sensor_generation_provenance.json", "drone_rtk_generation_provenance.json"):
            path = directory / name
            require(prep._sha(path) == checksums[name], f"archived sensor input changed: {relative}/{name}")
            hashes[path.relative_to(root).as_posix()] = checksums[name]
        config = prep._json(directory / "trial_config.json")
        require(config["calibration_run_id"] == run_id and config["evaluation_run_id"] == f"G0-V0-{run_id[-3:]}"
                and config["trial_index"] == trial and config["yaw_case"] == "Y0"
                and config["sample_scope"] == "matched_200" and config["solver_pair_count"] == 200
                and config["initial_yaw_rad"] == {"left": 0.0, "right": 0.0}, "archived trial identity mismatch")
        require(config["sensor_observations_sha256"] == checksums["sensor_observations.json"] and
                config["drone_rtk_observations_sha256"] == checksums["drone_rtk_observations.jsonl"],
                "archived trial input identity mismatch")
        sensor = prep._json(directory / "sensor_observations.json")
        require(sensor["rig_group"] == "G0" and sensor["monte_carlo_trial_index"] == trial
                and sensor["flight_repetition"] == int(run_id[-2:]), "sensor realization identity mismatch")
        scaled_cameras(sensor, BASE_SIGMA_DEG)
        shared_key = (sensor["flight_repetition"], trial)
        observed_sha = checksums["sensor_observations.json"]
        require(shared_sensor_hashes.setdefault(shared_key, observed_sha) == observed_sha,
                "camera sensor realization differs across paired paths")
        sensor_provenance = prep._json(directory / "sensor_generation_provenance.json")
        require(sensor_provenance["observation_sha256"] == observed_sha, "camera sensor provenance mismatch")
        provenance = prep._json(directory / "drone_rtk_generation_provenance.json")
        gt_relative = f"{raw[run_id]['recording_path']}/ground_truth.jsonl"
        require(provenance["source_ground_truth_sha256"] == hashes[gt_relative] and
                provenance["trial_index"] == trial and provenance["sample_rate_hz"] == 10
                and provenance["sigma_xyz_m"] == [0.02, 0.02, 0.04]
                and not provenance["shared_bias_enabled"] and provenance["timestamp_offset_ns"] == 0,
                "drone RTK provenance mismatch")
        reused[(run_id, trial)] = directory
    code_dir = Path(__file__).resolve().parent
    code_hashes = {name: prep._sha(code_dir / name) for name in source_manifest["algorithm_sha256"]}
    code_hashes.update({Path(__file__).name: prep._sha(Path(__file__)), Path(prep.__file__).name: prep._sha(Path(prep.__file__))})
    dependencies = {"python": platform.python_version()}
    for name in ("numpy", "scipy"):
        try:
            dependencies[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            dependencies[name] = None
    return {"plan": plan, "plan_path": plan_path, "root": root, "output": output, "cases": cases,
            "slots": slots, "raw": raw, "protocol": protocol, "reused": reused,
            "identity": {"schema_version": "paper_reanalysis_execution_v1", "stage": stage,
                         "case_count": len(cases), "plan_sha256": prep._sha(plan_path),
                         "plan_locator_from_output": os.path.relpath(plan_path, output),
                         "campaign_locator_from_output": os.path.relpath(root, output),
                         "source_sha256": hashes, "code_sha256": code_hashes, "dependencies": dependencies,
                         "source_analysis_id": analysis_id, "source_dependencies": plan["source_dependencies"],
                         "historical_paper_equality": "NOT_ESTABLISHED",
                         "sensor_policy": "reuse frozen draws; scale zero-mean IMU by sigma/0.02; no new noise",
                         "validation_policy": "all detected V0 pairs reconstructed before GT alignment",
                         "compatibility_boundary": "ExistingRuntime uses named private read-only analyzer helpers"}}


def evaluation_rows(pairs, estimates, centers, rotations, align, nominal_count, detected_count):
    """Score already reconstructed ENU positions; align cannot affect pair choice.

    The injected align callable is invoked only here, after every estimate was
    produced. No triangulation is done by this pure reporting function.
    """
    require(len(estimates) == len(pairs) == detected_count, "evaluation pair cardinality mismatch")
    samples, square_errors, axis_squares = [], [], [[], [], []]
    finite_count = valid_count = aligned_count = 0
    alignment_counts = {}
    for pair, estimate in zip(pairs, estimates):
        finite = estimate is not None and len(estimate) == 3 and all(math.isfinite(x) for x in estimate)
        finite_count += int(finite)
        depth = {}
        for side in SIDES:
            depth[side] = (sum((estimate[j] - centers[side][j]) * rotations[side][j][2] for j in range(3))
                           if finite else None)
        front = finite and all(x > 0 for x in depth.values())
        valid_count += int(front)
        truth = align(pair["simulation_epoch"], pair["timestamp_ns"])
        alignment_counts[truth.status] = alignment_counts.get(truth.status, 0) + 1
        aligned = truth.status in ("EXACT", "INTERPOLATED") and truth.position_world_enu_m is not None
        aligned_count += int(aligned)
        error = [estimate[j] - truth.position_world_enu_m[j] for j in range(3)] if front and aligned else None
        if error is not None:
            require(all(math.isfinite(x) for x in error), "nonfinite aligned position error")
            square_errors.append(sum(x * x for x in error))
            for j in range(3):
                axis_squares[j].append(error[j] ** 2)
        samples.append({"pair_id": pair["pair_id"], "timestamp_ns": pair["timestamp_ns"],
                        "simulation_epoch": pair["simulation_epoch"], "estimated_world_enu_m": list(estimate) if finite else None,
                        "true_world_enu_m": list(truth.position_world_enu_m) if aligned else None,
                        "error_world_enu_m": error, "finite_reconstruction": finite,
                        "positive_depth": front, "depth_optical_m": depth,
                        "gt_alignment_status": truth.status, "gt_aligned": aligned,
                        "error_evaluable": error is not None})
    metrics = {"nominal_science_pair_count": nominal_count, "both_detected_pair_count": detected_count,
               "reconstruction_attempt_count": len(estimates), "finite_reconstruction_count": finite_count,
               "valid_position_estimate_count": valid_count, "ground_truth_aligned_pair_count": aligned_count,
               "error_evaluable_pair_count": len(square_errors), "ground_truth_alignment_status_counts": alignment_counts,
               "valid_reconstruction_fraction": valid_count / detected_count if detected_count else 0.0,
               "position_3d_rmse_m": math.sqrt(sum(square_errors) / len(square_errors)) if square_errors else None,
               "axis_rmse_world_enu_m": [math.sqrt(sum(v) / len(v)) if v else None for v in axis_squares],
               "error_definition": "estimated minus true ENU east,north,up metres; finite front-facing and GT-aligned only"}
    return metrics, samples


class ExistingRuntime:
    """The sole adapter to existing calibration code; instantiated after --execute."""
    def __init__(self, context):
        from campaigns.stereo_v1_1 import analyze_campaign as analyzer
        from campaigns.stereo_v1_1 import calibration_solver as solver
        from campaigns.stereo_v1_1.gt_alignment import GroundTruthSeries
        self.context, self.analyzer, self.solver, self.truth_type = context, analyzer, solver, GroundTruthSeries
        self.pair_cache, self.calibration_cache = {}, {}
        self.intrinsics = {key: float(context["protocol"]["camera"][key])
                           for key in ("fx_px", "fy_px", "cx_px", "cy_px")}

    def pairs(self, run_id):
        if run_id not in self.pair_cache:
            pairs, _ = self.analyzer._image_pairs(self.context["root"], self.context["slots"][run_id])
            counts = self.context["raw"][run_id]["pairs"]
            require(len(pairs) == counts["both_detected_science_pairs"], "legacy reader changed all-detected pair set")
            self.pair_cache[run_id] = pairs
        return self.pair_cache[run_id]

    def calibration_inputs(self, case):
        key = (case["calibration_run_id"], case["trial_index"])
        if key not in self.calibration_cache:
            directory = self.context["reused"][key]
            sensor = prep._json(directory / "sensor_observations.json")
            rtk_rows = list(prep._rows(directory / "drone_rtk_observations.jsonl"))
            paired = [(p, self.analyzer._interpolate_rtk(rtk_rows, p)) for p in self.pairs(key[0])]
            paired = [(p, r) for p, r in paired if r is not None]
            selected = self.analyzer._select_time_stratified([p for p, _ in paired], 200)
            require(len(selected) == 200, "matched calibration selection failed")
            rtk_by_id = {p["pair_id"]: r for p, r in paired}
            self.calibration_cache[key] = sensor, selected, [rtk_by_id[p["pair_id"]] for p in selected]
        sensor, selected, rtk = self.calibration_cache[key]
        config = {"initial_yaw_rad": {"left": 0.0, "right": 0.0}, "pixel_sigma_px": 1.0,
                  "mc_seed": case["trial_index"], "trial_index": case["trial_index"],
                  "calibration_run_id": case["calibration_run_id"], "evaluation_run_id": case["evaluation_run_id"],
                  "yaw_case": "Y0", "sample_scope": "matched_200"}
        return {"method": case["method"], "attitude_variant": case["attitude_variant"],
                "sensor_observations": scaled_cameras(sensor, case["imu_sigma_deg"]), "trial_config": config,
                "image_pairs": copy.deepcopy(selected), "intrinsics": dict(self.intrinsics),
                "drone_rtk_observations": None if case["method"] == "C_no_drone_rtk_joint" else
                    [{name: copy.deepcopy(row[name]) for name in RTK_FIELDS} for row in rtk]}

    def solve(self, **inputs):
        return self.solver.solve_calibration(**inputs)

    def evaluate(self, case, calibration):
        run_id = case["evaluation_run_id"]
        attempt = prep._inside(self.context["root"], self.context["raw"][run_id]["recording_path"])
        if calibration.get("estimated_R_WC") is None or calibration.get("fixed_camera_centers_world_m") is None:
            return {"status": "NOT_EVALUATED_CALIBRATION_FAILED", "metrics": None,
                    "attitude_trace": self.analyzer._attitude_trace(calibration, self.analyzer._camera_truth(attempt))}, []
        pairs = self.pairs(run_id)
        centers, rotations = calibration["fixed_camera_centers_world_m"], calibration["estimated_R_WC"]
        # Exceptions are technical execution failures, never statistical invalid
        # reconstructions. Only normal nonfinite/behind-camera outputs count as
        # invalid measurements; execute() preserves and reports exceptions.
        estimates = self.solver.triangulate_stereo_pairs(
            [p["left_uv_px"] for p in pairs], [p["right_uv_px"] for p in pairs],
            camera_centers_world_enu_m=centers, rotations_world_from_optical=rotations,
            intrinsics=self.intrinsics, pixel_sigma_px=1.0).tolist()
        # Deliberately after reconstruction: no GT-dependent subset is triangulated.
        series = self.truth_type(prep._rows(attempt / "ground_truth.jsonl"))
        counts = self.context["raw"][run_id]["pairs"]
        metrics, samples = evaluation_rows(pairs, estimates, centers, rotations, series.align,
                                          counts["synchronized_science_pairs"], counts["both_detected_science_pairs"])
        trace = self.analyzer._attitude_trace(calibration, self.analyzer._camera_truth(attempt))
        return {"status": "EVALUATED" if metrics["valid_position_estimate_count"] else "NO_VALID_POSITION_ESTIMATES",
                "metrics": metrics, "attitude_trace": trace}, samples


def execute(context, runtime_factory=ExistingRuntime):
    """Two-stage transaction; preserve every partial artifact on any failure."""
    output = context["output"]
    require(not output.exists() and not output.is_symlink(), "output already exists")
    require(prep._sha(context["plan_path"]) == context["identity"]["plan_sha256"], "plan changed after preflight")
    verify_hashes(context["root"], context["identity"]["source_sha256"])
    verify_hashes(Path(__file__).resolve().parent, context["identity"]["code_sha256"])
    output.mkdir()
    write_json(output / "execution_manifest.json", {**context["identity"], "status": "RUNNING"})
    with (output / "original_plan.json").open("xb") as stream:
        stream.write(context["plan_path"].read_bytes())
    require(prep._sha(output / "original_plan.json") == context["identity"]["plan_sha256"], "plan changed while copying")
    completed = 0
    current = None
    phase = "initialization"
    try:
        snapshot = output / "source_snapshot"
        snapshot.mkdir()
        for name, expected in context["identity"]["code_sha256"].items():
            require(Path(name).name == name and name.endswith(".py"), "invalid source snapshot filename")
            data = (Path(__file__).resolve().parent / name).read_bytes()
            require(hashlib.sha256(data).hexdigest() == expected, f"code changed before snapshot: {name}")
            with (snapshot / name).open("xb") as stream:
                stream.write(data)
            require(prep._sha(snapshot / name) == expected, "source snapshot copy mismatch")
        write_json(snapshot / "checksums.json", context["identity"]["code_sha256"])
        verify_hashes(Path(__file__).resolve().parent, context["identity"]["code_sha256"])
        runtime = runtime_factory(context)
        frozen = {}
        phase = "calibration"
        for current in context["cases"]:
            directory = prep._inside(output, "cases/" + current["case_key"])
            directory.mkdir(parents=True)
            inputs = runtime.calibration_inputs(current)
            require(set(inputs) == {"method", "attitude_variant", "sensor_observations", "trial_config",
                                    "image_pairs", "intrinsics", "drone_rtk_observations"}, "solver input allowlist exceeded")
            require(set(inputs["sensor_observations"]) == {"cameras"}, "sensor provenance leaked into solver")
            require(set(inputs["sensor_observations"]["cameras"]) == set(SIDES) and
                    all(set(inputs["sensor_observations"]["cameras"][s]) == set(CAMERA_FIELDS) for s in SIDES),
                    "camera input allowlist exceeded")
            require(set(inputs["trial_config"]) == {"initial_yaw_rad", "pixel_sigma_px", "mc_seed", "trial_index",
                                                    "calibration_run_id", "evaluation_run_id", "yaw_case", "sample_scope"},
                    "solver configuration allowlist exceeded")
            require(inputs["method"] == current["method"] and inputs["attitude_variant"] == current["attitude_variant"],
                    "solver method/variant mismatch")
            require(len(inputs["image_pairs"]) == 200 and len({p["pair_id"] for p in inputs["image_pairs"]}) == 200,
                    "calibration requires 200 unique image pairs")
            allowed_pair_fields = {"pair_id", "left_frame_id", "right_frame_id", "simulation_epoch", "timestamp_ns",
                                   "left_detection_status", "right_detection_status", "left_uv_px", "right_uv_px",
                                   "image_width_px", "image_height_px"}
            require(all(set(p).issubset(allowed_pair_fields) for p in inputs["image_pairs"]),
                    "image pair allowlist exceeded")
            require(set(inputs["intrinsics"]) == {"fx_px", "fy_px", "cx_px", "cy_px"}, "intrinsics allowlist exceeded")
            if inputs["drone_rtk_observations"] is not None:
                require(len(inputs["drone_rtk_observations"]) == 200 and
                        all(set(r) == set(RTK_FIELDS) for r in inputs["drone_rtk_observations"]),
                        "RTK input allowlist exceeded")
            require((inputs["drone_rtk_observations"] is None) == (current["method"] == "C_no_drone_rtk_joint"),
                    "method RTK isolation violated")
            input_sha = write_json(directory / "estimator_inputs.json", inputs)
            calibration = runtime.solve(**inputs)
            expected_result = {"method": current["method"], "attitude_variant": current["attitude_variant"],
                               "calibration_run_id": current["calibration_run_id"],
                               "evaluation_run_id": current["evaluation_run_id"], "mc_seed": current["trial_index"],
                               "selected_pair_ids": [p["pair_id"] for p in inputs["image_pairs"]]}
            require(isinstance(calibration, dict) and all(calibration.get(k) == v for k, v in expected_result.items()),
                    "solver result identity or selected pairs do not match the planned case")
            calibration_sha = write_json(directory / "calibration.json", calibration)
            frozen[current["case_key"]] = {"calibration_sha256": calibration_sha, "estimator_inputs_sha256": input_sha}
        verify_hashes(Path(__file__).resolve().parent, context["identity"]["code_sha256"])
        write_json(output / "calibration_freeze.json", {"status": "FROZEN_BEFORE_V0_RECONSTRUCTION", "cases": frozen})
        phase = "evaluation"
        for current in context["cases"]:
            directory = prep._inside(output, "cases/" + current["case_key"])
            calibration_path = directory / "calibration.json"
            require(prep._sha(calibration_path) == frozen[current["case_key"]]["calibration_sha256"], "calibration changed after freeze")
            calibration = prep._json(calibration_path)
            evaluation, samples = runtime.evaluate(current, calibration)
            with (directory / "samples.jsonl").open("x", encoding="utf-8") as stream:
                for row in samples:
                    stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
            result = {"case": current, "calibration": calibration, "evaluation": evaluation,
                      "calibration_sha256": frozen[current["case_key"]]["calibration_sha256"],
                      "samples_sha256": prep._sha(directory / "samples.jsonl")}
            result_sha = write_json(directory / "result.json", result)
            with (output / "result_index.jsonl").open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"case_key": current["case_key"], "result_sha256": result_sha,
                                         "result_path": (directory / "result.json").relative_to(output).as_posix()}) + "\n")
            completed += 1
        require(completed == len(context["cases"]), "incomplete stage cannot be marked complete")
        verify_hashes(context["root"], context["identity"]["source_sha256"])
        verify_hashes(Path(__file__).resolve().parent, context["identity"]["code_sha256"])
        write_json(output / "completion.json", {"status": "COMPLETE", "completed_cases": completed,
                                               "source_integrity_after_execution": "PASS"})
    except BaseException as exc:
        write_json(output / "failure.json", {"status": "FAILED_PARTIAL_PRESERVED", "completed_cases": completed,
                                            "case_key": current["case_key"] if current else None,
                                            "phase": phase, "technical_execution_failure": True,
                                            "error_type": type(exc).__name__, "message": str(exc)})
        raise
    return {"status": "COMPLETE", "completed_cases": completed}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--stage", choices=("pilot", "main"), required=True)
    parser.add_argument("--execute", action="store_true", help="Execute only after explicit user approval")
    args = parser.parse_args(argv)
    try:
        context = preflight(args.plan, args.output, args.stage)
        if not args.execute:
            print(json.dumps({"status": "PREFLIGHT_PASS", "execution_status": "NOT_RUN",
                              "case_count": len(context["cases"]), "plan_sha256": context["identity"]["plan_sha256"],
                              "verified_input_files": len(context["identity"]["source_sha256"]),
                              "output_created": False}))
            return 0
        print(json.dumps(execute(context)))
        return 0
    except (OSError, ValueError, KeyError, TypeError, IndexError, ImportError) as exc:
        parser.exit(2, f"paper reanalysis stopped: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
