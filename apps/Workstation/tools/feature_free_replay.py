#!/usr/bin/env python3
"""Portable offline recording replay and YOLO-size experiment entry point.

Run with the repository Python and -s -B. Never launches the Workstation GUI,
connects to a device, changes app settings, trains, or downloads model weights.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SASL_ROOT = Path(__file__).resolve().parents[3]
for path in (SASL_ROOT / "apps", SASL_ROOT / "common" / "python"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
sys.dont_write_bytecode = True

from Workstation.tools.feature_free_replay_data import build_index, load_index, protect_output
from Workstation.tools.feature_free_replay_geometry import replay_index
from Workstation.tools.feature_free_replay_benchmark import benchmark, source_roots, verify_sources


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    default_root = SASL_ROOT / ".local" / "workstation_data" / "recordings"
    for name in ("index", "replay", "benchmark", "verify"):
        command = sub.add_parser(name)
        command.add_argument("--data-root", type=Path, default=default_root)
        command.add_argument("--variant-root", type=Path, help="Explicit Reverse-repair derivative; never counted as new observations")
        if name != "index":
            command.add_argument("--index", type=Path, required=True)
        if name != "verify":
            command.add_argument("--output", type=Path, required=True)
        if name == "replay":
            command.add_argument("--abs-tol", type=float, default=1e-6)
            command.add_argument("--rel-tol", type=float, default=1e-10)
        if name == "benchmark":
            command.add_argument("--weights", type=Path, required=True)
            command.add_argument("--device", default="0", help="CUDA index or cpu; no silent fallback")
            command.add_argument("--sizes", type=int, nargs="+", default=[416, 640, 960, 1280])
            command.add_argument("--confidence", type=float, default=.01)
            command.add_argument("--iou", type=float, default=.45)
            command.add_argument("--warmup", type=int, default=3)
            command.add_argument("--pairs-per-session", type=int, default=0, help="0=all; >0=deterministic size-stratified pilot")
            command.add_argument("--resume", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command != "verify":
            protect_output(args.output, [args.data_root] + ([args.variant_root] if args.variant_root else []))
        if args.command == "index":
            result = build_index(args.data_root, args.output, variant_root=args.variant_root)
            print(json.dumps({"counts": result["counts"], "sessions": len(result["sessions"]), "issues": result["issues"]}, ensure_ascii=False))
        elif args.command == "replay":
            if args.abs_tol < 0 or args.rel_tol < 0:
                raise ValueError("replay tolerances must be nonnegative")
            result = replay_index(args.index, args.output, abs_tol=args.abs_tol, rel_tol=args.rel_tol)
            print(json.dumps(result, ensure_ascii=False))
            return 0 if result["all_recorded_results_close"] else 1
        elif args.command == "verify":
            manifest, _pairs = load_index(args.index)
            checked = verify_sources(manifest, source_roots(args.data_root, args.variant_root), images=True)
            print(json.dumps({"protected_sources_checked": checked, "unchanged": True}))
        else:
            result = benchmark(args.index, args.data_root, args.output, weights=args.weights,
                               variant_root=args.variant_root, sizes=args.sizes, device=args.device,
                               confidence=args.confidence, iou=args.iou, warmup=args.warmup,
                               per_session=args.pairs_per_session, resume=args.resume)
            print(json.dumps({key: result[key] for key in ("pairs", "sizes", "unique_images", "raw_predictions", "predict_wall_ms", "source_bytes_unchanged")}, ensure_ascii=False))
        return 0
    except (ValueError, FileNotFoundError, FileExistsError, RuntimeError) as exc:
        print(json.dumps({"error": str(exc), "command": args.command}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
