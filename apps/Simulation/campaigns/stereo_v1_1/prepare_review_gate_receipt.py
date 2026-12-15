#!/usr/bin/env python3
"""Prepare a SHA-bound evidence inventory without approving reviewer gates."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath

try:  # Support both direct CLI execution and package-style test imports.
    from .check_review_gate_acceptance import EXPECTED_GATE_IDS
except ImportError:  # pragma: no cover - exercised by the direct CLI
    from check_review_gate_acceptance import EXPECTED_GATE_IDS


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_evidence_files(value: str) -> list[str]:
    value = value.strip()
    try:
        parsed = json.loads(value) if value.startswith("[") else [
            item.strip() for item in value.split(";") if item.strip()
        ]
    except json.JSONDecodeError as error:
        raise ValueError("matrix evidence_files is not valid JSON or semicolon-separated text") from error
    if not isinstance(parsed, list) or not parsed or not all(isinstance(item, str) for item in parsed):
        raise ValueError("each matrix row requires a nonempty list of evidence paths")
    return parsed


def safe_evidence_path(root: Path, value: str) -> Path:
    if not value.strip() or "\\" in value or ":" in value:
        raise ValueError(f"evidence path must be a relative POSIX path: {value!r}")
    relative = PurePosixPath(value)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"evidence path escapes the run root: {value!r}")
    path = (root / value).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"evidence path escapes the run root: {value!r}")
    if not path.is_file():
        raise FileNotFoundError(f"required evidence file is missing: {value}")
    return path


def prepare_receipt(matrix: Path, evidence_root: Path) -> dict[str, object]:
    matrix = Path(matrix).resolve()
    root = Path(evidence_root).resolve()
    with matrix.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or "gate_id" not in reader.fieldnames or "evidence_files" not in reader.fieldnames:
            raise ValueError("matrix requires gate_id and evidence_files columns")
        rows = list(reader)
    ids = [str(row.get("gate_id") or "").strip() for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("matrix contains duplicate gate IDs")
    if set(ids) != set(EXPECTED_GATE_IDS):
        missing = sorted(set(EXPECTED_GATE_IDS) - set(ids))
        extra = sorted(set(ids) - set(EXPECTED_GATE_IDS))
        raise ValueError(f"matrix gate IDs differ from the frozen 25-gate set; missing={missing}, extra={extra}")

    gates: dict[str, object] = {}
    missing_files: list[str] = []
    for row in rows:
        gate_id = row["gate_id"].strip()
        entries = []
        for value in parse_evidence_files(row["evidence_files"]):
            try:
                path = safe_evidence_path(root, value)
            except FileNotFoundError as error:
                missing_files.append(str(error))
                continue
            entries.append({"path": value, "sha256": sha256_file(path)})
        if not entries:
            missing_files.append(f"{gate_id}: no evidence files were available")
        gates[gate_id] = {"review_status": "NOT_REVIEWED", "evidence": entries}
    if missing_files:
        raise FileNotFoundError("\n".join(missing_files))

    return {
        "schema_version": 1,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "review_status": "NOT_REVIEWED",
        "matrix_sha256": sha256_file(matrix),
        "gates": gates,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", required=True, type=Path)
    parser.add_argument("--evidence-root", required=True, type=Path)
    parser.add_argument("--output", type=Path,
                        help="defaults to <evidence-root>/review_gate_receipt.json")
    args = parser.parse_args(argv)
    root = args.evidence_root.resolve()
    output = args.output or (root / "review_gate_receipt.json")
    if not output.is_absolute():
        output = root / output
    output = output.resolve()
    if not output.is_relative_to(root):
        parser.error("receipt output must be inside the evidence root")
    if output.exists():
        parser.error(f"refusing to overwrite existing receipt: {output.name}")
    payload = prepare_receipt(args.matrix, root)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "EVIDENCE_INVENTORY_READY_NOT_REVIEWED",
                      "gate_count": len(payload["gates"]), "output": output.relative_to(root).as_posix()},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
