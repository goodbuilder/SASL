#!/usr/bin/env python3
"""Explicit future official-weight fetch and SHA256 receipt; no implicit download."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import urllib.request

from source import digest, write_json

URL = "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt"
ASSET_ID = 195719301
SIZE = 6549796


def receipt_path(weights):
    return weights.with_suffix(".pt.receipt.json")


def verify(weights, receipt):
    weights, receipt = Path(weights), Path(receipt)
    record = json.loads(receipt.read_text())
    if (record.get("source_url") != URL or record.get("asset_id") != ASSET_ID
            or record.get("bytes") != SIZE or weights.stat().st_size != SIZE
            or record.get("sha256") != digest(weights)):
        raise ValueError("Official weight SHA256 receipt/source/size mismatch")
    return record


def fetch(destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / ".gitignore").write_text("*\n")
    target = destination / "yolov8n.pt"
    if target.exists():
        return verify(target, receipt_path(target))
    partial = destination / "yolov8n.pt.partial"
    with urllib.request.urlopen(URL) as src, partial.open("wb") as dst:
        shutil.copyfileobj(src, dst)
    if partial.stat().st_size != SIZE:
        raise ValueError("Official asset size changed; review before use")
    record = {"source_url": URL, "asset_id": ASSET_ID, "bytes": SIZE,
              "sha256": digest(partial), "retrieved_utc": datetime.now(timezone.utc).isoformat(),
              "upstream_digest": None,
              "hash_basis": "local SHA256 receipt from official HTTPS source; upstream API digest was null on 2026-11-10"}
    partial.rename(target)
    write_json(receipt_path(target), record)
    return verify(target, receipt_path(target))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fetch", required=True, type=Path, help="explicit opt-in future fetch destination")
    print(json.dumps(fetch(p.parse_args().fetch), indent=2))
