#!/usr/bin/env python3
"""Reuse archived MC100 camera fits and evaluate all original V0 science pairs.

--plan is the six-level input-admission TEMPLATE, not this execution matrix.
Without --execute only input/archive checks run; no output is created. Execution
writes reuse_plan.json for 15,000 saved .02deg fits and the 3,000-case MC20
subset. No calibration optimizer, sensor generator, or new flight is invoked.

ArchiveReuseRuntime is the compatibility boundary to run_paper_reanalysis:
its solve operation means verified archived-result lookup, not optimization.
The inherited input selection and transaction writer retain their contracts.
Only reporting GT/camera truth is cached by V0 flight, consumed after image-only
reconstruction. The parent runner's source files remain untouched.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import itertools
import json
import sys
from pathlib import Path
from types import SimpleNamespace

SIM_ROOT = Path(__file__).resolve().parents[2]
if str(SIM_ROOT) not in sys.path:
    sys.path.insert(0, str(SIM_ROOT))
from campaigns.stereo_v1_1 import run_paper_reanalysis as runner

prep = runner.prep
METHOD_VARIANTS = set(itertools.product(prep.METHODS, prep.VARIANTS))


def reuse_cases():
    cases = []
    for path, rep, trial, method, variant in itertools.product(
            prep.PATHS, range(1, 6), range(100), prep.METHODS, prep.VARIANTS):
        run_id = f"G0-{path}-R{rep:02d}"
        cases.append({"case_key": f"{run_id}/MC{trial:03d}/imu_0.02deg/{method}/{variant}",
                      "calibration_run_id": run_id, "evaluation_run_id": f"G0-V0-R{rep:02d}",
                      "imu_sigma_deg": .02, "trial_index": trial, "method": method,
                      "attitude_variant": variant, "execution_status": "NOT_RUN"})
    runner.require(len(cases) == len({r["case_key"] for r in cases}) == 15000, "MC100 matrix mismatch")
    runner.require(sum(r["trial_index"] % 5 == 0 for r in cases) == 3000, "MC20 subset mismatch")
    return cases


def json_sha(value):
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def primary_fits(bundle, run_id, trial):
    selected = {}
    for fit in bundle["results"]:
        key = (fit["method"], fit["attitude_variant"])
        if key not in METHOD_VARIANTS:
            continue  # The archived YAW_IDEAL diagnostic is not this experiment.
        runner.require(key not in selected, "duplicate primary archived fit")
        runner.require(fit["calibration_run_id"] == run_id and fit["evaluation_run_id"] == f"G0-V0-{run_id[-3:]}"
                       and fit["mc_seed"] == trial and fit["observation_count"] == 200,
                       "archived fit identity/population mismatch")
        ids = fit["selected_pair_ids"]
        runner.require(len(ids) == len(set(ids)) == 200, "archived fit lacks 200 unique pair IDs")
        selected[key] = fit
    runner.require(set(selected) == METHOD_VARIANTS, "archived bundle lacks the six primary fits")
    ids = next(iter(selected.values()))["selected_pair_ids"]
    runner.require(all(f["selected_pair_ids"] == ids for f in selected.values()), "archived methods used different pairs")
    return selected


def validate_sensor_fit(fit, sensor):
    cameras = runner.scaled_cameras(sensor, .02)["cameras"]  # Ratio 1; no new draw or changed mean.
    for side in runner.SIDES:
        expected = cameras[side]
        runner.require(fit["fixed_camera_centers_world_m"][side] == expected["optical_center_rtk_position_world_enu_m"]
                       and fit["imu_prior_means_rad"][side] == expected["camera_imu_roll_pitch_mean_optical_rad"]
                       and fit["imu_prior_covariance_rad2"][side] == expected["camera_imu_roll_pitch_covariance_optical_rad2"],
                       "archived fit sensor center/mean/prior mismatch")
    policy = fit["optimizer_policy"]
    runner.require(policy["pixel_sigma_px"] == 1.0 and policy["loss"] == "Huber"
                   and policy["f_scale_standardized_residual"] == 1.345, "archived fit weighting mismatch")


def admit_archives(context, cases):
    """Verify the explicit archive census; all reads are bounded by case IDs."""
    root = context["root"]
    analysis = prep._inside(root, f"analysis_versions/{context['identity']['source_analysis_id']}")
    freeze = prep._json(analysis / "analysis_freeze.json")
    manifest_path = analysis / "calibration_freeze_manifest.json"
    runner.require(prep._sha(manifest_path) == freeze["primary_calibration_checksums_manifest_sha256"],
                   "frozen calibration manifest changed")
    manifest = prep._json(manifest_path)
    hashes = context["identity"]["source_sha256"]
    hashes[manifest_path.relative_to(root).as_posix()] = prep._sha(manifest_path)

    def verified(path, expected, as_json=False):
        path = prep._inside(root, path.relative_to(root).as_posix())
        if as_json:
            data = path.read_bytes()
            actual = hashlib.sha256(data).hexdigest()
        else:
            actual = prep._sha(path)
        runner.require(actual == expected, f"archived input checksum mismatch: {path.relative_to(root)}")
        hashes[path.relative_to(root).as_posix()] = actual
        return json.loads(data) if as_json else actual

    shared, archives = {}, {}
    keys = sorted({(case["calibration_run_id"], case["trial_index"]) for case in cases})
    for run_id, trial in keys:
        attempt = context["raw"][run_id]["attempt_id"]
        relative = f"derived/{run_id}/{attempt}/trial_{trial:03d}/Y0/matched_200"
        directory = prep._inside(analysis, relative)
        checksum_relative = relative + "/calibration_checksums.json"
        checksums = verified(directory / "calibration_checksums.json", manifest[checksum_relative], True)
        documents = {}
        for name in ("sensor_observations.json", "drone_rtk_observations.jsonl", "trial_config.json",
                     "sensor_generation_provenance.json", "drone_rtk_generation_provenance.json", "calibration_results.json"):
            documents[name] = verified(directory / name, checksums[name], name.endswith(".json"))
        config, sensor = documents["trial_config.json"], documents["sensor_observations.json"]
        runner.require(config["calibration_run_id"] == run_id and config["evaluation_run_id"] == f"G0-V0-{run_id[-3:]}"
                       and config["trial_index"] == trial and config["yaw_case"] == "Y0"
                       and config["sample_scope"] == "matched_200" and config["solver_pair_count"] == 200
                       and config["initial_yaw_rad"] == {"left": 0.0, "right": 0.0}, "archived configuration mismatch")
        runner.require(config["sensor_observations_sha256"] == checksums["sensor_observations.json"]
                       and config["drone_rtk_observations_sha256"] == checksums["drone_rtk_observations.jsonl"],
                       "archived configuration input hashes differ")
        rep = int(run_id[-2:])
        runner.require(sensor["rig_group"] == "G0" and sensor["flight_repetition"] == rep
                       and sensor["monte_carlo_trial_index"] == trial, "archived sensor identity mismatch")
        camera_hash = checksums["sensor_observations.json"]
        runner.require(shared.setdefault((rep, trial), camera_hash) == camera_hash, "cross-path camera draw mismatch")
        runner.require(documents["sensor_generation_provenance.json"]["observation_sha256"] == camera_hash,
                       "archived camera generation provenance mismatch")
        provenance = documents["drone_rtk_generation_provenance.json"]
        gt_path = f"{context['raw'][run_id]['recording_path']}/ground_truth.jsonl"
        runner.require(provenance["source_ground_truth_sha256"] == hashes[gt_path] and provenance["trial_index"] == trial
                       and provenance["sample_rate_hz"] == 10 and provenance["sigma_xyz_m"] == [.02, .02, .04]
                       and not provenance["shared_bias_enabled"] and provenance["timestamp_offset_ns"] == 0,
                       "archived RTK generation provenance mismatch")
        fits = primary_fits(documents["calibration_results.json"], run_id, trial)
        for fit in fits.values():
            validate_sensor_fit(fit, sensor)
        context["reused"][(run_id, trial)] = directory
        archives[(run_id, trial)] = {"calibration_run_id": run_id, "trial_index": trial,
                                     "bundle_path": (directory / "calibration_results.json").relative_to(root).as_posix(),
                                     "bundle_sha256": checksums["calibration_results.json"],
                                     "calibration_checksums_sha256": manifest[checksum_relative]}
    return archives


def preflight(plan_path, output):
    context = runner.preflight(plan_path, output, "main")
    cases = reuse_cases()
    archives = admit_archives(context, cases)
    runner.require(len(archives) == 2500, "MC100 requires 2,500 archived bundles")
    return configure_context(context, cases, archives)


def configure_context(context, cases, archives):
    """Attach the actual execution matrix (also usable with tiny test fixtures)."""
    parent = context["plan"]
    plan = {"schema_version": "mc100_archived_fit_reuse_plan_v1", "mode": "REUSE_ARCHIVED_CALIBRATION",
            "execution_status": "NOT_RUN", "calibration_recomputed": False, "sensor_regenerated": False, "new_flight": False,
            "parent_plan_sha256": context["identity"]["plan_sha256"],
            "parent_plan_role": "INPUT_ADMISSION_TEMPLATE_ONLY; its six IMU levels and 18,000 cases are not executed",
            "source_analysis_id": context["identity"]["source_analysis_id"],
            "imu_actual_sigma_deg": .02, "imu_assumed_sigma_deg": .02,
            "mc_identifiers": sorted({r["trial_index"] for r in cases}), "case_count": len(cases), "cases": cases,
            "manuscript_subset": {"mc_identifiers": list(range(0, 100, 5)),
                                  "case_count": sum(r["trial_index"] % 5 == 0 for r in cases),
                                  "rule": "same MC100 results; keep trial_index divisible by five; no extra fits"},
            "calibration_scope": "archived Y0 matched_200", "evaluation_scope": "all original synchronized both-detected science V0 pairs",
            "coordinate_contract": parent["coordinate_contract"], "historical_final_paper_equality": "NOT_ESTABLISHED",
            "excluded_conditions": "0.05deg P0/P2 and other IMU levels are not part of this MC100 main analysis",
            "source_fit_bundles": list(archives.values())}
    identity = context["identity"]
    identity.update(stage="reuse_mc100_sigma_0p02", case_count=len(cases), calibration_recomputed=False,
                    sensor_regenerated=False, new_flight=False, reused_fit_count=len(cases),
                    parent_plan_role=plan["parent_plan_role"], execution_plan_path="reuse_plan.json",
                    execution_plan_sha256=json_sha(plan), parent_input_admission_plan_sha256=identity["plan_sha256"],
                    original_plan_role="archived input-admission template; actual execution matrix is reuse_plan.json",
                    reporting_status="NOT_RUN; root reporting command owns statistics and figures")
    for name in (Path(__file__).name, "paper_reanalysis_statistics.py"):
        identity["code_sha256"][name] = prep._sha(Path(__file__).resolve().parent / name)
    context.update(cases=cases, archives=archives, reuse_plan=plan, parent_admission_plan=parent, plan=plan)
    return context


class ArchiveReuseRuntime(runner.ExistingRuntime):
    def __init__(self, context):
        super().__init__(context)
        # An inherited optimization call cannot reach an optimizer via this proxy.
        self.solver = SimpleNamespace(triangulate_stereo_pairs=self.solver.triangulate_stereo_pairs)
        self._bundle_cache_key, self._bundle_cache = None, None
        self._input_cache_key = None
        self._gt_cache, self._camera_truth_cache = {}, {}

    def _fit(self, run_id, trial, method, variant):
        key = (run_id, trial)
        if self._bundle_cache_key != key:
            source = self.context["archives"][key]
            path = prep._inside(self.context["root"], source["bundle_path"])
            raw = path.read_bytes()
            runner.require(hashlib.sha256(raw).hexdigest() == source["bundle_sha256"], "archived fit changed after admission")
            self._bundle_cache = primary_fits(json.loads(raw), run_id, trial)
            self._bundle_cache_key = key
        return self._bundle_cache[(method, variant)]

    def _matching_fit(self, inputs):
        config = inputs["trial_config"]
        fit = self._fit(config["calibration_run_id"], config["trial_index"], inputs["method"], inputs["attitude_variant"])
        runner.require(fit["selected_pair_ids"] == [p["pair_id"] for p in inputs["image_pairs"]],
                       "current 200-pair selection differs from archived fit")
        runner.require(config["initial_yaw_rad"] == {"left": 0.0, "right": 0.0}
                       and config["pixel_sigma_px"] == 1.0 and config["sample_scope"] == "matched_200"
                       and config["yaw_case"] == "Y0" and config["evaluation_run_id"] == fit["evaluation_run_id"]
                       and config["mc_seed"] == fit["mc_seed"], "reuse estimator configuration mismatch")
        validate_sensor_fit(fit, inputs["sensor_observations"])
        runner.require((inputs["drone_rtk_observations"] is None) == (inputs["method"] == "C_no_drone_rtk_joint"),
                       "reuse RTK method isolation violated")
        expected_intrinsics = {k: float(self.context["protocol"]["camera"][k])
                               for k in ("fx_px", "fy_px", "cx_px", "cy_px")}
        runner.require(inputs["intrinsics"] == expected_intrinsics, "reuse intrinsics differ from frozen protocol")
        return fit

    def calibration_inputs(self, case):
        runner.require(case["imu_sigma_deg"] == .02, "reuse requires the archived 0.02deg condition")
        key = (case["calibration_run_id"], case["trial_index"])
        if key != self._input_cache_key:
            self.calibration_cache.clear()  # Adjacent six methods share one immutable batch.
            self._input_cache_key = key
        inputs = super().calibration_inputs(case)
        self._matching_fit(inputs)
        return inputs

    def solve(self, **inputs):
        """Return existing bytes' decoded values; never call solve_calibration."""
        return copy.deepcopy(self._matching_fit(inputs))

    def _camera_truth(self, run_id, attempt):
        if run_id not in self._camera_truth_cache:
            self._camera_truth_cache[run_id] = self.analyzer._camera_truth(attempt)
        return self._camera_truth_cache[run_id]

    def evaluate(self, case, calibration):
        run_id = case["evaluation_run_id"]
        attempt = prep._inside(self.context["root"], self.context["raw"][run_id]["recording_path"])
        if calibration.get("estimated_R_WC") is None or calibration.get("fixed_camera_centers_world_m") is None:
            return {"status": "NOT_EVALUATED_CALIBRATION_FAILED", "metrics": None,
                    "attitude_trace": self.analyzer._attitude_trace(calibration, self._camera_truth(run_id, attempt))}, []
        pairs = self.pairs(run_id)
        centers, rotations = calibration["fixed_camera_centers_world_m"], calibration["estimated_R_WC"]
        estimates = self.solver.triangulate_stereo_pairs(
            [p["left_uv_px"] for p in pairs], [p["right_uv_px"] for p in pairs],
            camera_centers_world_enu_m=centers, rotations_world_from_optical=rotations,
            intrinsics=self.intrinsics, pixel_sigma_px=1.0).tolist()
        # Cache construction and every align call remain AFTER reconstruction.
        if run_id not in self._gt_cache:
            self._gt_cache[run_id] = self.truth_type(prep._rows(attempt / "ground_truth.jsonl"))
        counts = self.context["raw"][run_id]["pairs"]
        metrics, samples = runner.evaluation_rows(pairs, estimates, centers, rotations, self._gt_cache[run_id].align,
                                                counts["synchronized_science_pairs"], counts["both_detected_science_pairs"])
        trace = self.analyzer._attitude_trace(calibration, self._camera_truth(run_id, attempt))
        return {"status": "EVALUATED" if metrics["valid_position_estimate_count"] else "NO_VALID_POSITION_ESTIMATES",
                "metrics": metrics, "attitude_trace": trace}, samples


def execute_reuse(context, runtime_factory=ArchiveReuseRuntime):
    runner.require(context["cases"] == context["reuse_plan"]["cases"], "execution differs from reuse plan")
    runner.require(json_sha(context["reuse_plan"]) == context["identity"]["execution_plan_sha256"], "reuse plan changed")
    def factory(current):
        actual = runner.write_json(current["output"] / "reuse_plan.json", current["reuse_plan"])
        runner.require(actual == current["identity"]["execution_plan_sha256"], "persisted reuse plan mismatch")
        return runtime_factory(current)
    result = runner.execute(context, runtime_factory=factory)
    runner.write_json(context["output"] / "reuse_completion.json", {
        **result, "calibration_recomputed": False, "sensor_regenerated": False, "new_flight": False,
        "execution_plan_sha256": context["identity"]["execution_plan_sha256"],
        "reporting_status": "NOT_RUN; statistics and figures are a separate stage"})
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True, help="parent input-admission template")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--execute", action="store_true", help="reuse saved fits and reconstruct V0; never recalibrate")
    args = parser.parse_args(argv)
    try:
        context = preflight(args.plan, args.output)
        if not args.execute:
            print(json.dumps({"status": "PREFLIGHT_PASS", "execution_status": "NOT_RUN", "case_count": len(context["cases"]),
                              "subset_case_count": context["reuse_plan"]["manuscript_subset"]["case_count"], "archived_bundle_count": len(context["archives"]),
                              "verified_input_files": len(context["identity"]["source_sha256"]), "output_created": False,
                              "calibration_recomputed": False, "sensor_regenerated": False, "new_flight": False}))
            return 0
        print(json.dumps(execute_reuse(context)))
        return 0
    except (OSError, ValueError, KeyError, TypeError, IndexError, ImportError) as exc:
        parser.exit(2, f"MC100 reuse stopped: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
