# Reviewer gate acceptance checker

Method: `check_review_gate_acceptance.py` performs offline, fail-closed acceptance
of the 25 reviewer gates `G-R1-1` through `G-R1-9`, `G-R2-1` through `G-R2-9`,
and `G-R3-1` through `G-R3-7`. It does not run Simulation or modify source data.

The matrix must contain `gate_id` and `future_simulation_gate_status` columns.
Other existing columns, including `required_source_data_files` and
`source_package_readiness`, remain descriptive and cannot establish acceptance.
Every expected gate must occur exactly once, with status exactly `PASS` after
trimming surrounding whitespace. Unexpected gate IDs fail acceptance.
The matching receipt entry for every gate must also have
`review_status: "PASS"`; a prepared evidence inventory marked
`NOT_REVIEWED` cannot pass, even if someone changed the matrix status alone.

Each gate needs a nonempty evidence list in a separate JSON receipt:

```json
{
  "schema_version": 1,
  "gates": {
    "G-R1-1": {
      "review_status": "PASS",
      "evidence": [
        {"path": "runs/final/result.json", "sha256": "<64 hexadecimal characters>"}
      ]
    }
  }
}
```

This abbreviated example is not a passing receipt: all 25 gate IDs are required.
Each listed file must exist and match its receipt SHA-256. The same artifact may
support several gates when the gate's criterion warrants that relationship.
Receipt keys and per-gate evidence paths must be unique. Evidence paths use POSIX
relative notation within the evidence root; absolute paths, traversal, and symlink
escapes fail. `prepare_review_gate_receipt.py` can stage the 25 evidence hashes
after every listed artifact exists. It writes `review_status: "NOT_REVIEWED"`
and never promotes a gate. Review each row's criterion against final results,
then update both that matrix row and the matching receipt entry to `PASS`. Hash
agreement establishes artifact identity, not scientific performance. Source
readiness alone is insufficient.

The optional matrix column `evidence_files` may contain a JSON array of relative
paths or semicolon-separated relative paths. If present, it must match the full
receipt evidence list for every gate. Without this column the receipt is the
authoritative evidence inventory. `required_source_data_files` is a source-input
description, not a final-output inventory.

```bash
RUN_ROOT=apps/Simulation/outputs/reviewer_gate_runs/<RUN_ID>
MATRIX="$MDPI_PROJECT/revision_20261110_reviewer_resolution/review_gate_matrix.csv"
python3 apps/Simulation/campaigns/stereo_v1_1/prepare_review_gate_receipt.py \
  --matrix "$MATRIX" --evidence-root "$RUN_ROOT"
python3 apps/Simulation/campaigns/stereo_v1_1/check_review_gate_acceptance.py \
  --project-root "$SASL_ROOT" \
  --matrix "$MATRIX" --receipt "$RUN_ROOT/review_gate_receipt.json" \
  --evidence-root "$RUN_ROOT"
```

`--matrix` and `--receipt` are required and can point outside the checkout.
Relative CLI paths resolve under `--project-root`, whose default is the current
directory. `--evidence-root` defaults to the project root. No machine path is
stored or inferred. The checker prints a JSON report with input errors and all
open gates. Exit code 0 means all 25 gates pass status, inventory, and integrity
checks, including the receipt's per-gate `review_status`; exit code 1 means
acceptance failed. CLI usage errors return code 2. The checker does not emit a
receipt or promote pending statuses.

Coordinate contract review: evidence bytes are opaque; no NED, ENU, body FRD,
camera optical RDF, stereo-center, left/right-camera, GPS/RTK, or ULog values,
axes, units, or orientations are interpreted or converted. The checker makes no
coordinate-validity or measurement-accuracy claim. Input ground truth is not
used by this acceptance procedure; offline scientific evidence may contain it.

Focused synthetic tests (no full Simulation run):

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q \
  apps/Simulation/campaigns/stereo_v1_1/test_review_gate_acceptance.py
python3 tools/check_portable_paths.py
```

The full-PASS fixture is synthetic and verifies checker behavior only. It is not
evidence that the live matrix's gates have passed.
These stdlib-only checker tests require pytest in the selected Python environment;
they do not import Simulation, ROS, or GUI components.
