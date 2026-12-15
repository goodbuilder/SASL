#!/usr/bin/env python3
"""Export a saved Measurement journal/run directory as Google Earth 3D KML."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common" / "python"))

from Workstation.workstation_core.geoid import Egm96Geoid
from Workstation.workstation_core.measurement_journal import load_measurement_record
from Workstation.workstation_core.measurement_kml import publish_measurement_kml


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Measurement directory or *_measurement_journal.jsonl/.csv")
    parser.add_argument("--output", type=Path, help="Default: beside the original Measurement workbook")
    parser.add_argument("--geoid-grid", type=Path, help="Explicit verified EGM96 GTX grid (session-only path)")
    args = parser.parse_args(argv)
    source = args.source.expanduser().resolve()
    if source.is_dir():
        source = source / "raw" / f"{source.name}_measurement_journal.jsonl"
    try:
        record = load_measurement_record(source)
        output = args.output or record.workbook_path.with_suffix(".kml")
        if output.suffix.lower() != ".kml":
            raise ValueError("output filename must end in .kml")
        geoid = None if args.geoid_grid is None else Egm96Geoid(args.geoid_grid)
        result = publish_measurement_kml(record.snapshot(), output, geoid=geoid)
    except Exception as exc:
        parser.exit(1, f"KML export failed: {type(exc).__name__}: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return 1 if result["state"] == "FAILED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
