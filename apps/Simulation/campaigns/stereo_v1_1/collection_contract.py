"""Explicit opt-in contract for collection-only work; None preserves legacy."""
from __future__ import annotations

import json
import math
from pathlib import Path


EXPECTED_COLLECTION_CONTRACT = {
    "contract_id": "raw_stereo_collection",
    "schema_version": "1.0",
    "pipeline_mode": "raw_only",
    "px4_scope": "all_three",
    "required_descent_limit_mps": 2.0,
}


def validate_collection_contract(value: dict | None) -> dict | None:
    """Fail closed on unsupported versions; retain the 1.0 contract."""
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError("CollectionContract must be a dictionary or None")
    if set(value) != set(EXPECTED_COLLECTION_CONTRACT):
        missing = sorted(set(EXPECTED_COLLECTION_CONTRACT) - set(value))
        extra = sorted(set(value) - set(EXPECTED_COLLECTION_CONTRACT), key=str)
        raise ValueError(f"CollectionContract fields differ: missing={missing}, unsupported={extra}")
    expected_contract = dict(EXPECTED_COLLECTION_CONTRACT)
    if value.get("schema_version") == "1.1":
        expected_contract["schema_version"] = "1.1"
    for field, expected in expected_contract.items():
        actual = value[field]
        if field == "required_descent_limit_mps":
            valid = (isinstance(actual, (int, float)) and not isinstance(actual, bool)
                     and math.isfinite(actual) and actual == expected)
        else:
            valid = isinstance(actual, str) and actual == expected
        if not valid:
            raise ValueError(f"CollectionContract {field} must be {expected!r}")
    return dict(expected_contract)


def load_collection_contract(path: Path | str | None) -> dict | None:
    if path is None:
        return None
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if value is None:
        raise ValueError("CollectionContract JSON must contain the explicit contract, not null")
    return validate_collection_contract(value)
