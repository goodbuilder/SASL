"""Compare completed, uncounted development P0/V0 limit conditions read-only."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from campaigns.stereo_v1_1.diagnose_altitude_tracking import INPUT_FILES, compare_samples, read, rows, sha


EXTRA_FILES = ("descent_limit_application.json", "descent_limit_readback.json",
               "controller_result.json", "qc_report.json", "runner_result.json")


def verify_case(attempt, expected_limit):
    qc = read(attempt/"qc_report.json")
    if (qc.get("development") is not True or qc.get("counted_in_campaign") is not False
            or qc.get("status") not in ("VALID", "VALID_WITH_WARNINGS")):
        raise ValueError("comparison requires an uncounted, source-QC-valid development run")
    manifest = read(attempt/"run_manifest.json")
    effective = read(attempt/"effective_config.json")
    requested = manifest.get("development_parameter_override") or {}
    if requested.get("requested_limit_mps") != expected_limit or effective.get("development_parameter_override") != requested:
        raise ValueError("development override provenance mismatch")
    application = read(attempt/"descent_limit_application.json")
    actual = read(attempt/"descent_limit_readback.json")
    controller = read(attempt/"controller_result.json")
    if (application["requested_limit_mps"] != expected_limit
            or application["confirmation_status"] not in ("CONFIRMED", "ALREADY_SET")
            or actual["readback"]["status"] != "READ"
            or actual["readback"]["value_mps"] != expected_limit
            or controller["controller_status"] != "science_completed"):
        raise ValueError("requested setting or complete science flight not confirmed")
    saved = dict(line.split(None, 1)[::-1] for line in (attempt/"checksums.sha256").read_text().splitlines() if line.strip())
    hashes = {}
    for name in (*INPUT_FILES, *EXTRA_FILES):
        hashes[name] = sha(attempt/name)
        if saved.get(name) != hashes[name]:
            raise ValueError(f"development source hash mismatch: {name}")
    for key, filename in (("descent_limit_application", "descent_limit_application.json"),
                          ("descent_limit_readback", "descent_limit_readback.json")):
        if controller[key]["sha256"] != hashes[filename]:
            raise ValueError("controller application/readback hash mismatch")
    return manifest, effective, hashes


def collect(root):
    environment = read(root/"environment_report.json")
    if environment.get("status") != "PREFLIGHT_PASS":
        raise ValueError("development environment preflight is not passing")
    environment_hash = sha(root/"environment_report.json")
    runs, candidates = [], []
    for attempt in sorted((root/"개발시험").glob("runner_*")):
        manifest_path = attempt/"run_manifest.json"
        if not manifest_path.is_file(): continue
        manifest = read(manifest_path)
        setting = (manifest.get("development_parameter_override") or {}).get("requested_limit_mps")
        status_path = attempt/"qc_report.json"
        status = read(status_path).get("status") if status_path.is_file() else "INCOMPLETE"
        candidates.append({"attempt": attempt.name, "run_id": manifest.get("run_id"),
                           "limit_mps": setting, "qc_status": status})
    for path_id in ("P0", "V0"):
        for limit in (1.5, 2.0):
            options = [row for row in candidates if row["run_id"] == f"G0-{path_id}-R01"
                       and row["limit_mps"] == limit and row["qc_status"] in ("VALID", "VALID_WITH_WARNINGS")]
            if not options:
                raise ValueError(f"no completed QC-valid development case: {path_id}, {limit} m/s")
            selected = options[-1]  # Latest completed attempt, never selected by error magnitude.
            attempt = root/"개발시험"/selected["attempt"]
            manifest, effective, hashes = verify_case(attempt, limit)
            if effective.get("environment_report_sha256") != environment_hash:
                raise ValueError("development environment changed since the source flight")
            data, stats = compare_samples(rows(attempt/"flight_state.jsonl"), rows(attempt/"ground_truth.jsonl"),
                rows(attempt/"px4_local_position.jsonl"), read(attempt/"flight_reference.json"),
                read(attempt/"coordinate_frame_check.json"), rows(attempt/"events.jsonl"),
                read(attempt/"workbook_parameters.json")["Motion"])
            runs.append({"case_id": f"{path_id} / {limit:.1f} m/s", "run_id": manifest["run_id"],
                "path_id": path_id, "limit_mps": limit, "attempt_id": manifest["attempt_id"],
                "observed_limit_mps": read(attempt/"descent_limit_readback.json")["readback"]["value_mps"],
                "application_status": read(attempt/"descent_limit_application.json")["confirmation_status"],
                "source_path_from_campaign": str(attempt.relative_to(root)), "source_hashes": hashes,
                "seed_requested": manifest["seed_requested"], "campaign_code_sha256": effective["campaign_code_sha256"],
                "environment_report_sha256": environment_hash,
                "stats": stats, "rows": data})
    comparisons = []
    for path_id in ("P0", "V0"):
        baseline, modified = [row for row in runs if row["path_id"] == path_id]
        for name in ("flight_reference.json", "workbook_parameters.json"):
            if baseline["source_hashes"][name] != modified["source_hashes"][name]:
                raise ValueError(f"paired reference or run parameters differ: {path_id}/{name}")
        if (baseline["seed_requested"] != modified["seed_requested"]
                or baseline["campaign_code_sha256"] != modified["campaign_code_sha256"]):
            raise ValueError("paired source code or requested seeds differ")
        before = baseline["stats"]["gt_minus_plan_m"]["rmse_m"]
        after = modified["stats"]["gt_minus_plan_m"]["rmse_m"]
        comparisons.append({"path_id": path_id, "baseline_rmse_m": before, "modified_rmse_m": after,
                            "rmse_reduction_fraction": (1-after/before
                                if before is not None and before > 0 and after is not None else None)})
    sim_root = Path(__file__).resolve().parents[2]
    return {"schema_version": "development_descent_limit_comparison_v1",
            "source_root_identity": (str(root.relative_to(sim_root)) if root.is_relative_to(sim_root)
                                     else "configured_external_development_root"),
            "source_code_sha256": sha(Path(__file__)), "all_attempts": candidates,
            "calculation_code_sha256": sha(Path(__file__).with_name("diagnose_altitude_tracking.py")),
            "gt_alignment_code_sha256": sha(Path(__file__).with_name("gt_alignment.py")),
            "environment_report_sha256": environment_hash,
            "scope": "one current-source development run per path and limit; not a statistical replication claim",
            "px4_time_policy": "cached PX4 observation at control tick; source acquisition-time offset unverified",
            "runs": runs, "comparisons": comparisons}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--development-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    root, target = args.development_root.resolve(), args.output_dir.resolve()
    if target.is_relative_to(root) or root.is_relative_to(target):
        raise ValueError("comparison output must be separate from source attempts")
    if target.exists(): raise FileExistsError("comparison output exists")
    payload = collect(root)
    target.mkdir(parents=True, exist_ok=False)
    (target/"comparison.json").write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    print(json.dumps(payload["comparisons"], ensure_ascii=False))


if __name__ == "__main__":
    main()
