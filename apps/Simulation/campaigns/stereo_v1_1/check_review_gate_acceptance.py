#!/usr/bin/env python3
"""Fail closed unless all reviewer gates have PASS statuses and hash-bound evidence."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path, PurePosixPath
import re
from typing import Any

EXPECTED_GATE_IDS = tuple(
    f"G-R{reviewer}-{number}"
    for reviewer, count in ((1, 9), (2, 9), (3, 7))
    for number in range(1, count + 1)
)


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate receipt key: {key}")
        result[key] = value
    return result


def _evidence_path(root: Path, value: Any) -> Path:
    if not isinstance(value, str) or not value.strip() or "\\" in value:
        raise ValueError("evidence path must be a nonempty relative POSIX path")
    relative = PurePosixPath(value)
    if relative.is_absolute() or ".." in relative.parts or ":" in value:
        raise ValueError(f"evidence path must stay within evidence root: {value}")
    path = (root / value).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"evidence path escapes evidence root: {value}")
    return path


def check_acceptance(matrix: Path, receipt: Path, evidence_root: Path) -> dict[str, Any]:
    """Return every open gate and input error; never infer scientific PASS from a hash."""
    errors: list[str] = []
    gate_errors: dict[str, list[str]] = {gate: [] for gate in EXPECTED_GATE_IDS}
    rows: list[dict[str, str]] = []
    gates: dict[str, Any] = {}
    has_evidence_column = False
    try:
        with matrix.open(newline="", encoding="utf-8-sig") as stream:
            reader = csv.DictReader(stream)
            headers = reader.fieldnames or []
            required = {"gate_id", "future_simulation_gate_status"}
            if not required.issubset(headers) or len(headers) != len(set(headers)):
                errors.append("matrix requires unique gate_id and future_simulation_gate_status headers")
            has_evidence_column = "evidence_files" in headers
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as exc:
        errors.append(f"cannot read matrix: {exc}")
    try:
        payload = json.loads(receipt.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)
        if not isinstance(payload, dict) or payload.get("schema_version") != 1:
            raise ValueError("receipt schema_version must be 1")
        if not isinstance(payload.get("gates"), dict):
            raise ValueError("receipt gates must be an object")
        gates = payload["gates"]
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append(f"cannot read receipt: {exc}")

    ids = [(row.get("gate_id") or "").strip() for row in rows]
    counts = Counter(ids)
    for gate in sorted(set(ids) - set(EXPECTED_GATE_IDS)):
        errors.append(f"unexpected matrix gate ID: {gate!r}")
    for gate in sorted(set(gates) - set(EXPECTED_GATE_IDS)):
        errors.append(f"unexpected receipt gate ID: {gate!r}")
    evidence_root = evidence_root.resolve()
    for gate in EXPECTED_GATE_IDS:
        problems = gate_errors[gate]
        if counts[gate] != 1:
            problems.append(f"expected exactly one matrix row; found {counts[gate]}")
        matching_rows = [row for row, row_id in zip(rows, ids) if row_id == gate]
        for row in matching_rows:
            status = (row.get("future_simulation_gate_status") or "").strip()
            if status != "PASS":
                problems.append(f"future_simulation_gate_status={status!r}; requires PASS")
        gate_receipt = gates.get(gate)
        if not isinstance(gate_receipt, dict) or gate_receipt.get("review_status") != "PASS":
            problems.append("receipt review_status must be PASS after scientific criterion review")
        entries = gate_receipt.get("evidence") if isinstance(gate_receipt, dict) else None
        if not isinstance(entries, list) or not entries:
            problems.append("receipt requires a nonempty evidence list")
            continue
        listed_paths: list[str] = []
        for entry in entries:
            if not isinstance(entry, dict):
                problems.append("evidence entry must be an object with path and sha256")
                continue
            value = entry.get("path")
            try:
                path = _evidence_path(evidence_root, value)
            except ValueError as exc:
                problems.append(str(exc))
                continue
            listed_paths.append(value)
            expected_hash = entry.get("sha256")
            if not isinstance(expected_hash, str) or re.fullmatch(r"[0-9a-fA-F]{64}", expected_hash) is None:
                problems.append(f"invalid SHA-256 receipt: {value}")
                continue
            try:
                digest = hashlib.sha256()
                with path.open("rb") as stream:
                    for block in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(block)
                if digest.hexdigest() != expected_hash.lower():
                    problems.append(f"SHA-256 mismatch: {value}")
            except OSError as exc:
                problems.append(f"missing or unreadable evidence {value}: {exc}")
        if len(listed_paths) != len(set(listed_paths)):
            problems.append("duplicate evidence paths in receipt")
        if has_evidence_column:
            for row in matching_rows:
                raw = (row.get("evidence_files") or "").strip()
                try:
                    declared = json.loads(raw) if raw.startswith("[") else [p.strip() for p in raw.split(";") if p.strip()]
                    if not isinstance(declared, list) or not all(isinstance(p, str) for p in declared):
                        raise ValueError("expected a list of paths")
                    if sorted(declared) != sorted(listed_paths):
                        problems.append("matrix evidence_files differs from receipt evidence paths")
                except ValueError as exc:
                    problems.append(f"invalid matrix evidence_files: {exc}")
    open_gates = {gate: problems for gate, problems in gate_errors.items() if problems}
    return {
        "status": "PASS" if not errors and not open_gates else "FAIL",
        "expected_gate_count": len(EXPECTED_GATE_IDS),
        "accepted_gate_count": len(EXPECTED_GATE_IDS) - len(open_gates),
        "errors": errors,
        "open_gates": open_gates,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument("--matrix", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--evidence-root", type=Path, help="defaults to project root")
    args = parser.parse_args(argv)
    root = args.project_root.resolve()

    def resolve(path: Path) -> Path:
        return path if path.is_absolute() else root / path

    result = check_acceptance(resolve(args.matrix), resolve(args.receipt), resolve(args.evidence_root) if args.evidence_root else root)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
