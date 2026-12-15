"""Replay frozen canonical geometry without touching a live geometry owner.

R,T are optical RDF right-from-left. Public output is baseline-center FRD, m.
Differences below are changes in the same attempt's output, never GT errors.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from types import SimpleNamespace

from Workstation.tools.feature_free_replay_data import (
    GEOMETRY_CONTRACT, geometry_ready, load_index, write_json_new,
)
from Workstation.workstation_core.triangulation import (
    invert_left_to_right_camera_transform,
    triangulate_pixels_with_relative_pose_attempt,
)


def triangulate(geometry: dict, left_uv=None, right_uv=None) -> dict:
    if not geometry_ready(geometry):
        return dict(reason="missing_geometry", computed=False, values=None)
    rotation, center = invert_left_to_right_camera_transform(geometry["rotation"], geometry["translation"])

    def camera(side):
        row = geometry[side + "_camera"]
        return SimpleNamespace(camera_matrix=row["camera_matrix"],
                               distortion_coefficients=row["distortion_coefficients"],
                               width=row.get("width_px", 0), height=row.get("height_px", 0))

    attempt = triangulate_pixels_with_relative_pose_attempt(
        left_pixel=tuple(geometry["left_uv"] if left_uv is None else left_uv),
        right_pixel=tuple(geometry["right_uv"] if right_uv is None else right_uv),
        left_intrinsics=camera("left"), right_intrinsics=camera("right"),
        rotation_right_to_left=rotation, translation_right_in_left_m=center,
    )
    if attempt.result is None:
        return dict(reason=attempt.reason, computed=False, values=None)
    value = attempt.result
    return dict(reason=attempt.reason, computed=True,
                values=[*value.point_m, value.range_m],
                left_depth_m=value.left_depth_m, right_depth_m=value.right_depth_m,
                both_forward=value.left_depth_m > 0 and value.right_depth_m > 0,
                ray_gap_m=value.closest_gap_m, ray_angle_deg=value.ray_angle_deg,
                baseline_m=value.baseline_m)


def compare_recorded(geometry: dict, *, abs_tol=1e-6, rel_tol=1e-10) -> dict:
    result = triangulate(geometry)
    stored = [geometry.get(key) for key in ("forward_m", "right_m", "down_m", "range_m")]
    ready = (result["computed"] and all(isinstance(v, (int, float)) and not isinstance(v, bool)
                                     and math.isfinite(v) for v in stored))
    differences = [abs(a - b) for a, b in zip(stored, result["values"])] if ready else None
    return dict(**result, stored=stored,
                bit_equal=bool(ready and all(float(a).hex() == float(b).hex()
                                             for a, b in zip(stored, result["values"]))),
                close=bool(ready and all(math.isclose(a, b, abs_tol=abs_tol, rel_tol=rel_tol)
                                        for a, b in zip(stored, result["values"]))),
                max_abs_difference_m=max(differences) if differences else None)


def replay_index(index_path: Path, output: Path, *, abs_tol=1e-6, rel_tol=1e-10) -> dict:
    manifest, pairs = load_index(index_path)
    output.mkdir(parents=True, exist_ok=True)
    if (output / "replay.jsonl").exists() or (output / "replay_summary.json").exists():
        raise FileExistsError("replay results already exist")
    groups = defaultdict(Counter)
    maximum = defaultdict(float)
    with (output / "replay.jsonl").open("x", encoding="utf-8") as stream:
        for pair in pairs:
            for method in pair["methods"]:
                group = method["variant"] + "/" + method["method_id"]
                geometry = method.get("geometry")
                if geometry is None:
                    result = dict(reason=method.get("reason", "missing_geometry"), computed=False,
                                  values=None, close=False, bit_equal=False, max_abs_difference_m=None)
                else:
                    result = compare_recorded(geometry, abs_tol=abs_tol, rel_tol=rel_tol)
                row = dict(pair_id=pair["pair_id"], session=pair["session"], pair_sequence=pair["pair_sequence"],
                           variant=method["variant"], method_id=method["method_id"],
                           recorded_status=method.get("status"), **result)
                stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
                groups[group]["outcomes"] += 1
                for key in ("computed", "bit_equal", "close", "both_forward"):
                    groups[group][key] += bool(result.get(key, False))
                if result.get("max_abs_difference_m") is not None:
                    maximum[group] = max(maximum[group], result["max_abs_difference_m"])
    summary = dict(schema="workstation-feature-free-replay-summary-v1", geometry_contract=GEOMETRY_CONTRACT,
                   pair_count=len(pairs), gt_state=manifest["gt_state"], abs_tol_m=abs_tol, rel_tol=rel_tol,
                   groups={key: dict(value, max_abs_difference_m=maximum.get(key)) for key, value in sorted(groups.items())},
                   interpretation="arithmetic compatibility only; signed-depth/archive correction variants are not GT accuracy")
    summary["all_recorded_results_close"] = all(g["close"] == g["outcomes"] for g in summary["groups"].values())
    write_json_new(output / "replay_summary.json", summary)
    return summary


def geometry_change(method: dict, left_uv, right_uv) -> dict:
    """Same frozen R,T,K,D; change only detector pixels, retain signed diagnostics."""
    geometry = method.get("geometry")
    if not geometry_ready(geometry):
        return dict(computed=False, reason="missing_geometry")
    result = triangulate(geometry, left_uv, right_uv)
    if result["computed"]:
        original = [geometry.get(key) for key in ("forward_m", "right_m", "down_m", "range_m")]
        if all(isinstance(v, (int, float)) and math.isfinite(v) for v in original):
            result["output_position_change_m"] = math.sqrt(sum((a - b) ** 2 for a, b in zip(result["values"][:3], original[:3])))
            result["output_range_change_m"] = result["values"][3] - original[3]
    return result
