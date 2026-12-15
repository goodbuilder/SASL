#!/usr/bin/env python3
"""Read-only summary of the selected Goheung GPS-baseline-yaw sessions.

Usage:
  python3 analyze_selected_runs.py --data-root /path/to/고흥-archive

The script reads recalculated XLSX workbooks and method-evaluation JSONL
records. It writes nothing, creates no intermediate files, and never opens an
input in write mode. The input root is supplied by the operator so no
machine-specific path is stored in this repository.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from zipfile import ZipFile


MAIN_METHOD = "pixhawk_rp_gps_baseline_yaw"
COMPARATOR_METHOD = "pixhawk_rtk_live"
TIMESTAMP_ADVISORY_S = 0.050
ATTITUDE_STALE_ADVISORY_S = 2.0
GPS_DEFAULT_MAXIMUM_AGE_S = 1.0  # ReadinessConfig default; descriptive sensitivity only.
LOW_MARGIN_DEG = 5.0
DEPTH_ELIGIBILITY_RULE = "left_depth_m > 0 and right_depth_m > 0 for both methods"

SESSIONS = (
    {
        "session": "20260908_145439_055874217+0900 ideal 1x 장시간 호버링",
        "stamp": "20260908_145439_055874217+0900",
    },
    {
        "session": "20260909_134706_280991371+0900",
        "stamp": "20260909_134706_280991371+0900",
    },
    {
        "session": "20260910_103112_746633543+0900",
        "stamp": "20260910_103112_746633543+0900",
    },
)

NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def _cell_text(cell: ET.Element, shared_strings: list[str]) -> str:
    value = cell.find("m:v", NS)
    text = "" if value is None else (value.text or "")
    if cell.attrib.get("t") == "s" and text:
        text = shared_strings[int(text)]
    inline = cell.find("m:is", NS)
    if inline is not None:
        text = "".join(node.text or "" for node in inline.findall(".//m:t", NS))
    return text


def read_sheet(path: Path, requested_name: str) -> list[tuple[int, dict[str, str]]]:
    """Read cached cell values from one XLSX sheet without modifying the file."""
    with ZipFile(path, mode="r") as workbook:
        names = set(workbook.namelist())
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
            shared_strings = [
                "".join(node.text or "" for node in item.findall(".//m:t", NS))
                for item in root.findall("m:si", NS)
            ]

        workbook_root = ET.fromstring(workbook.read("xl/workbook.xml"))
        relationship_root = ET.fromstring(workbook.read("xl/_rels/workbook.xml.rels"))
        relationships = {
            relation.attrib["Id"]: relation.attrib["Target"]
            for relation in relationship_root
        }

        for sheet in workbook_root.findall("m:sheets/m:sheet", NS):
            if sheet.attrib["name"] != requested_name:
                continue
            target = relationships[sheet.attrib[f"{{{NS['r']}}}id"]].lstrip("/")
            if not target.startswith("xl/"):
                target = f"xl/{target}"
            sheet_root = ET.fromstring(workbook.read(target))
            result: list[tuple[int, dict[str, str]]] = []
            for row in sheet_root.findall(".//m:sheetData/m:row", NS):
                values: dict[str, str] = {}
                for cell in row.findall("m:c", NS):
                    column = "".join(
                        char for char in cell.attrib.get("r", "") if char.isalpha()
                    )
                    values[column] = _cell_text(cell, shared_strings)
                result.append((int(row.attrib["r"]), values))
            return result

    raise KeyError(f"sheet not found: {requested_name} in {path.name}")


def quantile(values: list[float], probability: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * weight


def as_float(value: object) -> float | None:
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def method_summary(summary_rows: list[tuple[int, dict[str, str]]]) -> dict[str, str]:
    labels = {"측정 시간 (s)", "영상 쌍 수", "원본 저장 상태"}
    return {
        row.get("A", ""): row.get("B", "")
        for _, row in summary_rows
        if row.get("A", "") in labels
    }


def parse_method_statuses(
    flat_rows: list[tuple[int, dict[str, str]]],
) -> tuple[Counter[str], Counter[str]]:
    status_counts: Counter[str] = Counter()
    class_counts: Counter[str] = Counter()
    for row_number, row in flat_rows:
        if row_number == 1 or row.get("D") != MAIN_METHOD:
            continue
        status_counts[row.get("F", "")] += 1
        left_class = row.get("N", "")
        right_class = row.get("V", "")
        class_counts[f"{left_class} / {right_class}"] += 1
    return status_counts, class_counts


def parse_method_depths(
    flat_rows: list[tuple[int, dict[str, str]]],
) -> dict[str, dict[int, dict[str, object]]]:
    outputs: dict[str, dict[int, dict[str, object]]] = {
        MAIN_METHOD: {},
        COMPARATOR_METHOD: {},
    }
    for row_number, row in flat_rows:
        method_id = row.get("D", "")
        if row_number == 1 or method_id not in outputs:
            continue
        sequence = as_float(row.get("C"))
        if sequence is None:
            continue
        left_depth = as_float(row.get("BD"))
        right_depth = as_float(row.get("BE"))
        range_m = as_float(row.get("AP"))
        outputs[method_id][int(sequence)] = {
            "left_depth_m": left_depth,
            "right_depth_m": right_depth,
            "range_m": range_m,
            "status": row.get("F", ""),
            "forward_depth": (
                left_depth is not None
                and right_depth is not None
                and left_depth > 0.0
                and right_depth > 0.0
            ),
            "both_nonpositive_depth": (
                left_depth is not None
                and right_depth is not None
                and left_depth <= 0.0
                and right_depth <= 0.0
            ),
            "mixed_depth_sign": (
                left_depth is not None
                and right_depth is not None
                and ((left_depth <= 0.0) != (right_depth <= 0.0))
            ),
        }
    return outputs


def parse_pair_ranges(
    comparison_rows: list[tuple[int, dict[str, str]]],
) -> list[dict[str, float]]:
    header_row = next(
        (
            row
            for _, row in comparison_rows
            if row.get("A") == "영상 쌍"
        ),
        None,
    )
    if header_row is None:
        raise ValueError("same-pair comparison header not found")
    columns = {
        column: label
        for column, label in header_row.items()
        if label in ("Pixhawk RTK", "GPS Yaw 90°")
    }
    if set(columns.values()) != {"Pixhawk RTK", "GPS Yaw 90°"}:
        raise ValueError("comparison sheet lacks one of the two methods")

    header_line = next(
        line for line, row in comparison_rows if row.get("A") == "영상 쌍"
    )
    pairs: list[dict[str, float]] = []
    for line, row in comparison_rows:
        if line <= header_line:
            continue
        pixhawk = as_float(row.get(next(k for k, v in columns.items() if v == "Pixhawk RTK")))
        yaw90 = as_float(row.get(next(k for k, v in columns.items() if v == "GPS Yaw 90°")))
        sequence = as_float(row.get("A"))
        if pixhawk is None or yaw90 is None or sequence is None:
            continue
        pairs.append(
            {
                "pair_sequence": sequence,
                "pixhawk_rtk_m": pixhawk,
                "gps_yaw_90_m": yaw90,
            }
        )
    return pairs


def summarize_paired_ranges(pairs: list[dict[str, float]]) -> dict[str, object]:
    if not pairs:
        return {
            "n": 0,
            "gps_yaw_90": None,
            "pixhawk_rtk": None,
            "gps_yaw_minus_pixhawk": None,
        }
    differences = [
        pair["gps_yaw_90_m"] - pair["pixhawk_rtk_m"] for pair in pairs
    ]
    absolute_differences = [abs(value) for value in differences]
    return {
        "n": len(pairs),
        "gps_yaw_90": {
            "median": statistics.median(pair["gps_yaw_90_m"] for pair in pairs),
            "min": min(pair["gps_yaw_90_m"] for pair in pairs),
            "max": max(pair["gps_yaw_90_m"] for pair in pairs),
        },
        "pixhawk_rtk": {
            "median": statistics.median(pair["pixhawk_rtk_m"] for pair in pairs),
            "min": min(pair["pixhawk_rtk_m"] for pair in pairs),
            "max": max(pair["pixhawk_rtk_m"] for pair in pairs),
        },
        "gps_yaw_minus_pixhawk": {
            "signed_median": statistics.median(differences),
            "signed_min": min(differences),
            "signed_max": max(differences),
            "absolute_median": statistics.median(absolute_differences),
            "absolute_q1": quantile(absolute_differences, 0.25),
            "absolute_q3": quantile(absolute_differences, 0.75),
            "positive_count": sum(value > 0 for value in differences),
            "negative_count": sum(value < 0 for value in differences),
            "zero_count": sum(value == 0 for value in differences),
        },
    }


def distribution(values: list[float]) -> dict[str, object]:
    return {
        "n": len(values),
        "median": quantile(values, 0.50),
        "p95": quantile(values, 0.95),
        "max": max(values) if values else None,
    }


def analyze_method_log(path: Path, forward_sequences: set[int]) -> dict[str, object]:
    branch_counts: Counter[str] = Counter()
    consensus_counts: Counter[str] = Counter()
    low_margin_count = 0
    p1_reference_count = 0
    p2_reference_count = 0
    both_reference_count = 0
    both_prefer_minus_count = 0
    both_prefer_plus_count = 0
    reference_disagreement_count = 0
    status_counts: Counter[str] = Counter()
    fix_quality_counts: Counter[str] = Counter()
    gnss_skews: list[float] = []
    camera_pair_skews: list[float] = []
    score_margins: list[float] = []
    p1_yaw_ages: list[float] = []
    p2_yaw_ages: list[float] = []
    baseline_lengths: list[float] = []
    fresh_pair_sequences: list[int] = []
    fresh_branch_counts: Counter[str] = Counter()
    fresh_consensus_counts: Counter[str] = Counter()
    gps_clock_domain_counts: Counter[str] = Counter()
    paired_gps_acquisition_timestamp_count = 0
    pair_count = 0
    gps_ages: dict[str, list[float]] = {"p1": [], "p2": []}
    fresh_gps_sequences: list[int] = []
    forward_gaps: dict[str, list[float]] = {MAIN_METHOD: [], COMPARATOR_METHOD: []}

    with path.open("r", encoding="utf-8") as source:
        for line in source:
            record = json.loads(line)
            for outcome in record.get("outcomes", []):
                method_id = outcome.get("method_id")
                sequence = as_float(record.get("pair_sequence"))
                if method_id in forward_gaps and sequence in forward_sequences:
                    gap = as_float((outcome.get("result", {}).get("triangulated") or {}).get("closest_gap_m"))
                    if gap is not None:
                        forward_gaps[method_id].append(gap)
                if outcome.get("method_id") != MAIN_METHOD:
                    continue
                attempt = outcome.get("attempt_payload", {})
                pair_count += 1
                status_counts[str(attempt.get("measurement_validity", "missing"))] += 1
                pair_sequence = as_float(record.get("pair_sequence"))

                branch = attempt.get("measurement_yaw_branch_offset_deg")
                branch_counts[str(branch)] += 1
                consensus_counts[str(attempt.get("measurement_yaw_consensus"))] += 1
                low_margin_count += bool(attempt.get("measurement_yaw_low_margin"))
                p1_age = as_float(attempt.get("measurement_yaw_p1_age_s"))
                p2_age = as_float(attempt.get("measurement_yaw_p2_age_s"))
                if p1_age is not None:
                    p1_yaw_ages.append(p1_age)
                if p2_age is not None:
                    p2_yaw_ages.append(p2_age)
                if (
                    pair_sequence is not None
                    and p1_age is not None
                    and p2_age is not None
                    and p1_age <= ATTITUDE_STALE_ADVISORY_S
                    and p2_age <= ATTITUDE_STALE_ADVISORY_S
                ):
                    fresh_pair_sequences.append(int(pair_sequence))
                    fresh_branch_counts[str(branch)] += 1
                    fresh_consensus_counts[str(attempt.get("measurement_yaw_consensus"))] += 1

                p1_yaw = as_float(attempt.get("measurement_yaw_p1_reference_deg"))
                p2_yaw = as_float(attempt.get("measurement_yaw_p2_reference_deg"))
                p1_reference_count += p1_yaw is not None
                p2_reference_count += p2_yaw is not None
                if p1_yaw is not None and p2_yaw is not None:
                    both_reference_count += 1
                    p1_minus = as_float(attempt.get("measurement_yaw_p1_error_minus90_deg"))
                    p1_plus = as_float(attempt.get("measurement_yaw_p1_error_plus90_deg"))
                    p2_minus = as_float(attempt.get("measurement_yaw_p2_error_minus90_deg"))
                    p2_plus = as_float(attempt.get("measurement_yaw_p2_error_plus90_deg"))
                    if None not in (p1_minus, p1_plus, p2_minus, p2_plus):
                        vote1 = p1_minus <= p1_plus  # type: ignore[operator]
                        vote2 = p2_minus <= p2_plus  # type: ignore[operator]
                        both_prefer_minus_count += vote1 and vote2
                        both_prefer_plus_count += (not vote1) and (not vote2)
                        reference_disagreement_count += vote1 != vote2

                baseline = attempt.get("baseline", {})
                gps_age1 = as_float(baseline.get("left_age_at_capture_s"))
                gps_age2 = as_float(baseline.get("right_age_at_capture_s"))
                for key, value in (("p1", gps_age1), ("p2", gps_age2)):
                    if value is not None:
                        gps_ages[key].append(value)
                if (pair_sequence is not None and gps_age1 is not None
                        and gps_age2 is not None
                        and 0 <= gps_age1 <= GPS_DEFAULT_MAXIMUM_AGE_S
                        and 0 <= gps_age2 <= GPS_DEFAULT_MAXIMUM_AGE_S):
                    fresh_gps_sequences.append(int(pair_sequence))
                fix_quality_counts[str(baseline.get("fix_quality", "missing"))] += 1
                gps_clock_domain_counts[str(baseline.get("gps_clock_domain", "missing"))] += 1
                baseline_length = as_float(baseline.get("baseline_m"))
                if baseline_length is not None:
                    baseline_lengths.append(baseline_length)
                skew = as_float(baseline.get("gps_pair_delta_s"))
                if skew is not None:
                    gnss_skews.append(abs(skew))
                left_gps = attempt.get("left_gps") or {}
                right_gps = attempt.get("right_gps") or {}
                acquisition_fields = (
                    "px4_timestamp_us",
                    "px4_timestamp_sample_us",
                    "gps_utc_us",
                    "gps_timestamp_time_relative_us",
                )
                paired_gps_acquisition_timestamp_count += any(
                    left_gps.get(field) not in (None, "")
                    and right_gps.get(field) not in (None, "")
                    for field in acquisition_fields
                )

                left_detection = attempt.get("left_detection", {})
                right_detection = attempt.get("right_detection", {})
                left_time = as_float(left_detection.get("app_receive_monotonic_s"))
                right_time = as_float(right_detection.get("app_receive_monotonic_s"))
                if left_time is not None and right_time is not None:
                    camera_pair_skews.append(abs(left_time - right_time))

                plus_score = as_float(attempt.get("measurement_yaw_score_plus90_deg"))
                minus_score = as_float(attempt.get("measurement_yaw_score_minus90_deg"))
                if plus_score is not None and minus_score is not None:
                    score_margins.append(abs(plus_score - minus_score))

    return {
        "gps_app_receive_age_s_at_attempt": {
            side: {**distribution(values), "above_1s": sum(v > GPS_DEFAULT_MAXIMUM_AGE_S for v in values)}
            for side, values in gps_ages.items()
        },
        "fresh_gps_pair_sequences": fresh_gps_sequences,
        "forward_depth_closest_gap_m": {
            method: distribution(values) for method, values in forward_gaps.items()
        },
        "pair_count": pair_count,
        "status_counts": dict(status_counts),
        "branch_counts_deg": dict(branch_counts),
        "consensus_counts": dict(consensus_counts),
        "p1_reference_count": p1_reference_count,
        "p2_reference_count": p2_reference_count,
        "both_reference_count": both_reference_count,
        "both_prefer_minus_90_count": both_prefer_minus_count,
        "both_prefer_plus_90_count": both_prefer_plus_count,
        "p1_p2_preference_disagreement_count": reference_disagreement_count,
        "low_margin_count": low_margin_count,
        "baseline_fix_quality_counts": dict(fix_quality_counts),
        "baseline_length_m": {
            "median": quantile(baseline_lengths, 0.50),
            "min": min(baseline_lengths) if baseline_lengths else None,
            "max": max(baseline_lengths) if baseline_lengths else None,
            "n": len(baseline_lengths),
        },
        "p1_p2_app_receive_separation_s": {
            "median": quantile(gnss_skews, 0.50),
            "p95": quantile(gnss_skews, 0.95),
            "max": max(gnss_skews) if gnss_skews else None,
            "within_50ms": sum(value <= TIMESTAMP_ADVISORY_S for value in gnss_skews),
            "n": len(gnss_skews),
        },
        "gps_clock_domain_counts": dict(gps_clock_domain_counts),
        "paired_gps_acquisition_timestamp_count": paired_gps_acquisition_timestamp_count,
        "camera_app_pair_skew_s": {
            "median": quantile(camera_pair_skews, 0.50),
            "p95": quantile(camera_pair_skews, 0.95),
            "max": max(camera_pair_skews) if camera_pair_skews else None,
            "n": len(camera_pair_skews),
        },
        "branch_score_margin_deg": {
            "median": quantile(score_margins, 0.50),
            "min": min(score_margins) if score_margins else None,
            "max": max(score_margins) if score_margins else None,
            "below_5_deg": sum(value < LOW_MARGIN_DEG for value in score_margins),
            "n": len(score_margins),
        },
        "yaw_reference_age_s_at_attempt": {
            "p1": {
                "median": quantile(p1_yaw_ages, 0.50),
                "p95": quantile(p1_yaw_ages, 0.95),
                "max": max(p1_yaw_ages) if p1_yaw_ages else None,
                "within_2s": sum(value <= ATTITUDE_STALE_ADVISORY_S for value in p1_yaw_ages),
                "n": len(p1_yaw_ages),
            },
            "p2": {
                "median": quantile(p2_yaw_ages, 0.50),
                "p95": quantile(p2_yaw_ages, 0.95),
                "max": max(p2_yaw_ages) if p2_yaw_ages else None,
                "within_2s": sum(value <= ATTITUDE_STALE_ADVISORY_S for value in p2_yaw_ages),
                "n": len(p2_yaw_ages),
            },
            "both_within_2s_count": len(fresh_pair_sequences),
            "both_within_2s_branch_counts_deg": dict(fresh_branch_counts),
            "both_within_2s_consensus_counts": dict(fresh_consensus_counts),
        },
        "fresh_pair_sequences": fresh_pair_sequences,
    }


def analyze_session(data_root: Path, session: dict[str, str]) -> dict[str, object]:
    relative_dir = Path("1배줌") / "101~300개 유효쌍" / session["session"]
    session_dir = data_root / relative_dir
    workbook_name = f"{session['stamp']}_measurement_recalc.xlsx"
    log_name = f"{session['stamp']}_method_evaluations.jsonl"
    workbook_path = session_dir / workbook_name
    log_path = session_dir / "raw" / log_name

    for source in (workbook_path, log_path):
        if not source.is_file():
            raise FileNotFoundError(f"required source is missing: {relative_dir / source.name}")

    summary_rows = read_sheet(workbook_path, "00_요약")
    comparison_rows = read_sheet(workbook_path, "01_거리비교")
    flat_rows = read_sheet(workbook_path, "90_Flat")
    calibration_rows = read_sheet(workbook_path, "03_Calibration")

    pairs = parse_pair_ranges(comparison_rows)
    main_status_counts, target_class_pairs = parse_method_statuses(flat_rows)
    method_depths = parse_method_depths(flat_rows)
    main_forward = {
        sequence
        for sequence, record in method_depths[MAIN_METHOD].items()
        if record["forward_depth"]
    }
    comparator_forward = {
        sequence
        for sequence, record in method_depths[COMPARATOR_METHOD].items()
        if record["forward_depth"]
    }
    both_forward = main_forward & comparator_forward
    method_log = analyze_method_log(log_path, both_forward)
    forward_pairs = [
        pair for pair in pairs if int(pair["pair_sequence"]) in both_forward
    ]
    fresh_sequences = set(method_log["fresh_pair_sequences"])
    fresh_forward_pairs = [
        pair
        for pair in forward_pairs
        if int(pair["pair_sequence"]) in fresh_sequences
    ]
    depth_outcomes = {}
    for method_id, records in method_depths.items():
        depth_outcomes[method_id] = {
            "n": len(records),
            "forward_depth": sum(bool(row["forward_depth"]) for row in records.values()),
            "both_nonpositive_depth": sum(
                bool(row["both_nonpositive_depth"]) for row in records.values()
            ),
            "mixed_depth_sign": sum(
                bool(row["mixed_depth_sign"]) for row in records.values()
            ),
        }
    fresh_sequences = set(method_log["fresh_pair_sequences"])
    fresh_pairs = [
        pair for pair in pairs if int(pair["pair_sequence"]) in fresh_sequences
    ]
    fresh_differences = [
        pair["gps_yaw_90_m"] - pair["pixhawk_rtk_m"] for pair in fresh_pairs
    ]
    fresh_absolute_differences = [abs(value) for value in fresh_differences]

    calibration_header = calibration_rows[0][1] if calibration_rows else {}
    calibration_values = []
    for _, row in calibration_rows[1:]:
        calibration_values.append(
            {
                "side": row.get("B", ""),
                "profile_sha256": row.get("C", ""),
                "image_width": row.get("E", ""),
                "image_height": row.get("F", ""),
                "fx_px": row.get("G", ""),
                "fy_px": row.get("K", ""),
                "cx_px": row.get("I", ""),
                "cy_px": row.get("L", ""),
                "image_count": row.get("AA", ""),
                "reprojection_error_px": row.get("Z", ""),
            }
        )

    return {
        "session": session["session"],
        "source_files": {
            "workbook": str(relative_dir / workbook_name),
            "method_evaluations": str(relative_dir / "raw" / log_name),
        },
        "source_sha256": {
            "workbook": sha256_file(workbook_path),
            "method_evaluations": sha256_file(log_path),
        },
        "workbook_summary": method_summary(summary_rows),
        "all_solver_output_pairs_m": summarize_paired_ranges(pairs),
        "depth_outcomes_by_method": depth_outcomes,
        "forward_depth_paired_output_pairs_m": summarize_paired_ranges(forward_pairs),
        "gps_age_within_1s_and_forward_depth_pairs_m": summarize_paired_ranges([
            pair for pair in forward_pairs
            if int(pair["pair_sequence"]) in set(method_log["fresh_gps_pair_sequences"])
        ]),
        "fresh_yaw_and_forward_depth_paired_output_pairs_m": summarize_paired_ranges(
            fresh_forward_pairs
        ),
        "both_yaw_references_within_2s_subset": {
            "n": len(fresh_pairs),
            "gps_yaw_90_median": (
                statistics.median(pair["gps_yaw_90_m"] for pair in fresh_pairs)
                if fresh_pairs
                else None
            ),
            "pixhawk_rtk_median": (
                statistics.median(pair["pixhawk_rtk_m"] for pair in fresh_pairs)
                if fresh_pairs
                else None
            ),
            "signed_difference_median": (
                statistics.median(fresh_differences) if fresh_differences else None
            ),
            "absolute_difference_q1": quantile(fresh_absolute_differences, 0.25),
            "absolute_difference_q3": quantile(fresh_absolute_differences, 0.75),
        },
        "gps_yaw_status_counts_from_90_Flat": dict(main_status_counts),
        "paired_target_class_counts": dict(target_class_pairs),
        "branch_and_timing": method_log,
        "calibration_profile_records": calibration_values,
        "calibration_columns": calibration_header,
    }


def compact_session(result: dict[str, object]) -> dict[str, object]:
    outputs = result["forward_depth_paired_output_pairs_m"]
    branch = result["branch_and_timing"]
    return {
        "session": result["session"],
        "total_recorded_pair_count": result["all_solver_output_pairs_m"]["n"],
        "forward_depth_pair_count": outputs["n"],
        "duration_s": result["workbook_summary"].get("측정 시간 (s)"),
        "source_storage_status": result["workbook_summary"].get("원본 저장 상태"),
        "analysis_filter": DEPTH_ELIGIBILITY_RULE,
        "depth_outcomes_by_method": result["depth_outcomes_by_method"],
        "all_solver_output_ranges_m": result["all_solver_output_pairs_m"],
        "gps_yaw_90_range_m": outputs["gps_yaw_90"],
        "pixhawk_rtk_range_m": outputs["pixhawk_rtk"],
        "gps_yaw_minus_pixhawk_range_difference_m": outputs["gps_yaw_minus_pixhawk"],
        "both_yaw_refs_fresh_and_forward_depth_subset": result[
            "fresh_yaw_and_forward_depth_paired_output_pairs_m"
        ],
        "gps_yaw_status_counts": result["gps_yaw_status_counts_from_90_Flat"],
        "target_class_pairs": result["paired_target_class_counts"],
        "branch_counts_deg": branch["branch_counts_deg"],
        "both_yaw_references": branch["both_reference_count"],
        "both_references_prefer_minus_90": branch["both_prefer_minus_90_count"],
        "reference_disagreements": branch["p1_p2_preference_disagreement_count"],
        "score_margin_deg": branch["branch_score_margin_deg"],
        "yaw_reference_age_s_at_attempt": branch["yaw_reference_age_s_at_attempt"],
        "gps_app_receive_age_s_at_attempt": branch["gps_app_receive_age_s_at_attempt"],
        "forward_depth_closest_gap_m": branch["forward_depth_closest_gap_m"],
        "both_gps_ages_within_1s_count": len(branch["fresh_gps_pair_sequences"]),
        "gps_age_within_1s_and_forward_depth_pairs_m": result["gps_age_within_1s_and_forward_depth_pairs_m"],
        "p1_p2_app_receive_separation_s": branch["p1_p2_app_receive_separation_s"],
        "gps_clock_domain_counts": branch["gps_clock_domain_counts"],
        "paired_gps_acquisition_timestamp_count": branch["paired_gps_acquisition_timestamp_count"],
        "baseline_fix_quality": branch["baseline_fix_quality_counts"],
        "baseline_length_m": branch["baseline_length_m"],
        "both_yaw_references_within_2s_subset": result["both_yaw_references_within_2s_subset"],
        "input_sha256": result["source_sha256"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-root",
        required=True,
        type=Path,
        help="root of the protected Goheung archive; files are read only",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help="print only manuscript-level results and source hashes",
    )
    args = parser.parse_args()
    data_root = args.data_root.expanduser()
    if not data_root.is_dir():
        parser.error("--data-root must be an existing directory")

    sessions = [analyze_session(data_root, session) for session in SESSIONS]
    result = {
        "analysis": "paired field characterization; not a ground-truth accuracy analysis",
        "data_root_stored_in_output": False,
        "protected_inputs_modified": False,
        "sessions": [compact_session(session) for session in sessions]
        if args.compact
        else sessions,
    }
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
