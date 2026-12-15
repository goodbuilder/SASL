#!/usr/bin/env python3
"""Install the pinned EGM96 grid under the portable Workstation data root."""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from Workstation.runtime_paths import WORKSTATION_DATA_ROOT
from Workstation.workstation_core.geoid import (
    EGM96_GRID_BYTES, EGM96_GRID_NAME, EGM96_GRID_URL, validate_egm96_grid,
)
from Workstation.workstation_core.strict_jsonl import fsync_directory


def install_grid(data_root: Path, source: Path | None = None) -> Path:
    """Explicit setup only: bounded download/copy, hash check, atomic install."""
    destination = Path(data_root).expanduser().resolve() / "geoids" / EGM96_GRID_NAME
    if destination.exists():
        return validate_egm96_grid(destination)
    if source is not None:
        source = validate_egm96_grid(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".egm96-", suffix=".tmp", dir=destination.parent)
    temporary = Path(temporary)
    try:
        with os.fdopen(descriptor, "wb") as output:
            if source is not None:
                with source.open("rb") as handle:
                    shutil.copyfileobj(handle, output)
            else:
                with urllib.request.urlopen(EGM96_GRID_URL, timeout=30) as response:
                    total = 0
                    while chunk := response.read(1024 * 1024):
                        total += len(chunk)
                        if total > EGM96_GRID_BYTES:
                            raise ValueError("EGM96 download exceeded the expected grid size")
                        output.write(chunk)
            output.flush()
            os.fsync(output.fileno())
        validate_egm96_grid(temporary)
        os.replace(temporary, destination)
        fsync_directory(destination.parent)
        return destination
    finally:
        temporary.unlink(missing_ok=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=WORKSTATION_DATA_ROOT)
    parser.add_argument("--source", type=Path, help="Copy an existing verified grid instead of downloading")
    args = parser.parse_args(argv)
    try:
        destination = install_grid(args.data_root, args.source)
    except Exception as exc:
        parser.exit(1, f"EGM96 setup failed: {type(exc).__name__}: {exc}\n")
    print(f"Verified EGM96 grid installed: {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
