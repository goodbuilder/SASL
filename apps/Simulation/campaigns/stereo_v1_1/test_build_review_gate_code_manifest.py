import json
from pathlib import Path

import pytest

from apps.Simulation.campaigns.stereo_v1_1.build_review_gate_code_manifest import (
    build_manifest,
    main,
)


def test_manifest_hashes_exact_source_and_uses_relative_paths(tmp_path):
    root = tmp_path / "repo"
    source = root / "apps" / "Simulation" / "sample.py"
    source.parent.mkdir(parents=True)
    source.write_text("value = 7\n", encoding="utf-8")
    output = root / "outputs" / "RUN-1" / "analysis" / "code_manifest.json"

    result = build_manifest(root, output, ["apps/Simulation/sample.py"])

    assert result["schema"] == "review-gate-code-manifest-v1"
    assert result["files"] == [{
        "path": "apps/Simulation/sample.py",
        "bytes": len(b"value = 7\n"),
        "sha256": "66c511a5a5e7f84ae5572f226a63b4066a14de6e19657ea2f3739a9e5cde7826",
    }]
    assert str(root) not in json.dumps(result)
    assert result["git"] == {"status": "UNAVAILABLE", "revision": None}


def test_manifest_fails_closed_for_missing_sources(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    with pytest.raises(FileNotFoundError, match="required source file is missing"):
        build_manifest(root, root / "manifest.json", ["missing.py"])


def test_external_manifest_output_does_not_persist_an_absolute_path(tmp_path):
    root = tmp_path / "repo"
    source = root / "src.py"
    root.mkdir()
    outside = tmp_path / "outside.json"
    source.write_text("value = 1\n", encoding="utf-8")

    assert main(["--root", str(root), "--output", str(outside)], source_files=["src.py"]) == 0

    receipt = outside.read_text(encoding="utf-8")
    assert str(tmp_path) not in receipt
    assert json.loads(receipt)["files"][0]["path"] == "src.py"


def test_cli_writes_manifest_under_requested_run_root(tmp_path):
    root = tmp_path / "repo"
    source = root / "src.py"
    source.parent.mkdir(parents=True)
    source.write_text("pass\n", encoding="utf-8")
    output = "outputs/RUN-2/analysis/code_manifest.json"

    assert main(["--root", str(root), "--output", output], source_files=["src.py"]) == 0

    receipt = json.loads((root / output).read_text(encoding="utf-8"))
    assert receipt["files"][0]["path"] == "src.py"
    assert receipt["git"]["status"] == "UNAVAILABLE"
