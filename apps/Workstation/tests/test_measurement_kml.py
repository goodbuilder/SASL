"""KML's external coordinate contract and the real background export workflow."""
from __future__ import annotations

import copy
import csv
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from dataclasses import replace
from functools import partial
from pathlib import Path

import pytest

from Workstation.workstation_core.geoid import GeoidUnavailable
from Workstation.workstation_core.measurement_kml import (
    KML_NAMESPACE, publish_measurement_kml, write_measurement_kml,
)
from Workstation.workstation_core.measurement_record import MeasurementRegistry, MethodResultRow, PairRow


NS = {"k": KML_NAMESPACE}


class KnownGeoid:
    metadata = {"model": "EGM96", "grid_sha256": "independent-test-oracle"}

    def undulation_m(self, latitude, longitude):
        assert (latitude, longitude) == (37.5665, 126.978)
        return 22.897472660827645


@pytest.fixture
def real_geoid():
    pytest.importorskip("pyproj")
    from Workstation.workstation_core.geoid import Egm96Geoid
    try:
        return Egm96Geoid()
    except GeoidUnavailable as exc:
        if "Local EGM96 grid missing" in str(exc):
            pytest.skip("optional real-grid integration requires setup_kml_geoid.py")
        raise


def row(sequence=1, *, method="pixhawk_rtk_live", status="VALID", **changes):
    result = MethodResultRow(
        pair_id=f"pair-{sequence}", pair_sequence=sequence, method_id=method,
        attempted=True, status=status, reason="",
        derived={"target_latitude_deg": 37.5665, "target_longitude_deg": 126.978,
                 "target_altitude_ellipsoid_m": 100.0, "target_altitude_msl_m": None,
                 "target_level_forward_m": 500.0, "target_level_down_m": -100.0},
    )
    return replace(result, **changes)


def snapshot(tmp_path, rows):
    registry = MeasurementRegistry(data_root_provider=lambda: tmp_path)
    record = registry.begin("kml-measurement", started_utc_ns=1_000_000_000, started_monotonic_ns=1)
    pairs = tuple(PairRow(
        pair_id=identifier, pair_sequence=sequence,
        created_unix_ns=1_000_000_000 + sequence, created_monotonic_ns=sequence,
        timestamp_basis="host_receive", time_delta_s=0.0,
        left_detection_id="L", right_detection_id="R", left_detection={},
        right_detection={}, capture_sync={},
    ) for identifier, sequence in sorted({(r.pair_id, r.pair_sequence) for r in rows}))
    return replace(record.snapshot(), method_results=tuple(rows), pairs=pairs, state="STOPPED", revision=7)


def fields(element):
    return {item.attrib["name"]: item.findtext("k:value", namespaces=NS) for item in element.findall("k:ExtendedData/k:Data", NS)}


def test_external_kml_axes_absolute_height_and_source_fields_are_preserved(tmp_path):
    source = snapshot(tmp_path, [row(status="ESTIMATED", reason="attitude reused <test> & stale")])
    before = copy.deepcopy(source.method_results[0].derived)
    path = tmp_path / "targets.kml"
    report = write_measurement_kml(source, path, geoid=KnownGeoid())
    root = ET.parse(path).getroot()
    assert root.tag == f"{{{KML_NAMESPACE}}}kml"
    point = root.find(".//k:Point", NS)
    assert point.findtext("k:altitudeMode", namespaces=NS) == "absolute"
    lon, lat, altitude = map(float, point.findtext("k:coordinates", namespaces=NS).split(","))
    assert lon == 126.978 and lat == 37.5665
    assert altitude == pytest.approx(77.10252733917235, abs=0.000001)
    placemark = root.find(".//k:Placemark", NS)
    data = fields(placemark)
    assert data["status"] == "ESTIMATED"
    assert data["reason"] == "attitude reused <test> & stale"
    assert float(data["target_level_forward_m"]) == 500.0
    assert float(data["target_altitude_ellipsoid_m"]) == 100.0
    assert "recorded_target_altitude_msl_m" not in data
    assert placemark.findtext("k:TimeStamp/k:when", namespaces=NS) == "1970-01-01T00:00:01.000000001Z"
    assert data["created_unix_ns"] == "1000000001"
    assert source.method_results[0].derived == before
    assert report["points"] == 1 and report["state"] == "READY"
    assert report["path"] == "targets.kml"


def test_height_is_evaluated_at_each_target_not_a_constant_origin(tmp_path):
    class VariableGeoid:
        metadata = {"model": "independent varying oracle"}
        def undulation_m(self, lat, lon):
            return {(37.0, 127.0): 25.0, (38.0, 128.0): -5.0}[(lat, lon)]
    rows = [row(1, derived={"target_latitude_deg": 37, "target_longitude_deg": 127, "target_altitude_ellipsoid_m": 100}),
            row(2, derived={"target_latitude_deg": 38, "target_longitude_deg": 128, "target_altitude_ellipsoid_m": 100})]
    path = tmp_path / "variable.kml"
    write_measurement_kml(snapshot(tmp_path, rows), path, geoid=VariableGeoid())
    coordinates = [p.findtext("k:coordinates", namespaces=NS) for p in ET.parse(path).findall(".//k:Point", NS)]
    assert [tuple(map(float, text.split(","))) for text in coordinates] == [(127, 37, 75), (128, 38, 105)]


def test_trajectories_split_on_blocked_rows_missing_sequences_and_solver_runs(tmp_path):
    rows = [row(1), row(2, status="FAILED"), row(3), row(4), row(6),
            row(7, solver_id="DLT", solver_config_id="a", solver_run_id="run-a"),
            row(8, solver_id="DLT", solver_config_id="a", solver_run_id="run-b"),
            row(8, method="mountain_gnss")]
    path = tmp_path / "groups.kml"
    report = write_measurement_kml(snapshot(tmp_path, rows), path, geoid=KnownGeoid())
    root = ET.parse(path)
    assert len(root.findall(".//k:Folder", NS)) == 4
    assert len(root.findall(".//k:Point", NS)) == 7
    lines = root.findall(".//k:LineString", NS)
    assert len(lines) == 1
    assert len(lines[0].findtext("k:coordinates", namespaces=NS).split()) == 2
    assert lines[0].findtext("k:altitudeMode", namespaces=NS) == "absolute"
    assert report["skipped"] == {"unavailable_result": 1}


@pytest.mark.parametrize("changes", (
    {"target_latitude_deg": None}, {"target_latitude_deg": 91},
    {"target_longitude_deg": 181}, {"target_longitude_deg": float("inf")},
    {"target_altitude_ellipsoid_m": float("nan")}, {"target_latitude_deg": True},
    {"target_altitude_ellipsoid_m": None, "target_altitude_msl_m": 70},
))
def test_invalid_or_missing_saved_geographic_values_are_omitted_not_grounded(tmp_path, changes, monkeypatch):
    import Workstation.workstation_core.measurement_kml as module
    monkeypatch.setattr(module, "Egm96Geoid", lambda: pytest.fail("missing coordinates must not invent a height"))
    result_row = row()
    result_row.derived.update(changes)
    path = tmp_path / "empty.kml"
    report = write_measurement_kml(snapshot(tmp_path, [result_row]), path)
    assert report["state"] == "EMPTY"
    assert report["points"] == 0
    assert report["skipped"] == {"missing_or_invalid_geographic_coordinate": 1}
    assert not ET.parse(path).findall(".//k:Point", NS)


def test_missing_geoid_preserves_previous_xml_and_records_failure_then_recovery(tmp_path, monkeypatch):
    import Workstation.workstation_core.measurement_kml as module
    source = snapshot(tmp_path, [row()])
    path = tmp_path / "targets.kml"
    path.write_bytes(b"previous verified output")
    def missing_grid():
        raise GeoidUnavailable("test: no verified grid")
    monkeypatch.setattr(module, "Egm96Geoid", missing_grid)
    report = publish_measurement_kml(source, path)
    assert report["state"] == "FAILED" and report["stale_output_preserved"]
    assert path.read_bytes() == b"previous verified output"
    assert json.loads(path.with_suffix(".kml.json").read_text())["state"] == "FAILED"
    recovered = publish_measurement_kml(source, path, geoid=KnownGeoid())
    assert recovered["state"] == "READY"
    assert json.loads(path.with_suffix(".kml.json").read_text())["revision"] == source.revision
    assert not list(tmp_path.glob(".*.tmp"))


def test_atomic_replace_failure_leaves_previous_file_and_cleans_temporary(tmp_path, monkeypatch):
    import Workstation.workstation_core.measurement_kml as module
    source = snapshot(tmp_path, [row()])
    path = tmp_path / "atomic.kml"
    path.write_bytes(b"previous")
    monkeypatch.setattr(module.os, "replace", lambda *a: (_ for _ in ()).throw(OSError("disk probe")))
    with pytest.raises(OSError, match="disk probe"):
        write_measurement_kml(source, path, geoid=KnownGeoid())
    assert path.read_bytes() == b"previous"
    assert not list(tmp_path.glob(".*.tmp"))


def test_export_status_is_owned_and_repeated_failures_do_not_loop(tmp_path):
    record = MeasurementRegistry(data_root_provider=lambda: tmp_path).begin("status", started_utc_ns=1, started_monotonic_ns=1)
    failure = {"state": "FAILED", "error": "no grid", "skipped": {"bad": 1}}
    record.note_kml_result(failure)
    revision = record.revision
    record.note_kml_result(failure)
    assert record.revision == revision
    failure["skipped"]["bad"] = 10
    returned = record.storage_snapshot()
    returned["kml"]["skipped"]["bad"] = 20
    assert record.storage_snapshot()["kml"]["skipped"] == {"bad": 1}
    record.note_kml_result({"state": "READY", "error": "", "path": "targets.kml"})
    assert [e.event_type for e in record.snapshot().events if e.event_type.startswith("KML_")] == ["KML_EXPORT_FAILURE", "KML_EXPORT_RECOVERED"]


def test_real_worker_keeps_original_workbook_ready_when_companion_fails(tmp_path):
    from Workstation.workstation_core.measurement_workbook import MeasurementWorkbookWriter
    from Workstation.workstation_core.measurement_xlsx_read import read_workbook
    record = MeasurementRegistry(data_root_provider=lambda: tmp_path).begin("worker", started_utc_ns=1, started_monotonic_ns=1)
    def unavailable(*args):
        raise GeoidUnavailable("grid unavailable")
    writer = MeasurementWorkbookWriter(checkpoint_interval_s=0.0, kml_writer=unavailable)
    try:
        assert writer.write_now(record, reason="stop", timeout_s=5)
        assert record.storage_snapshot()["state"] == "READY"
        assert record.storage_snapshot()["kml"]["state"] == "FAILED"
        assert "00_요약" in read_workbook(record.workbook_path)
        assert writer.snapshot()["failure_count"] == 0
        writer._write_kml = partial(publish_measurement_kml, geoid=KnownGeoid())
        record.add_event("EXPORT_RETRY")
        assert writer.write_now(record, reason="stop", timeout_s=5)
        assert record.storage_snapshot()["kml"]["state"] == "EMPTY"
        assert record.workbook_path.with_suffix(".kml").is_file()
    finally:
        assert writer.close(timeout_s=5)


def saved_record(tmp_path, *, pending_second=False):
    """Real journal/record lifecycle with explicitly synthetic saved geolocation."""
    from Workstation.tests.measurement_fixtures import MEASUREMENT_ID, pixhawk_attempt, frozen_snapshot, outcome_for
    entries = []
    registry = MeasurementRegistry(data_root_provider=lambda: tmp_path, per_run_storage=True,
                                   journal_sink=lambda value: entries.append(value) or True)
    record = registry.begin(MEASUREMENT_ID, started_utc_ns=1_000_000_000, started_monotonic_ns=1)
    outcomes = []
    for sequence in range(1, 3 if pending_second else 2):
        attempt = pixhawk_attempt(sequence)
        frozen = frozen_snapshot(attempt)
        record.register_pair(frozen.canonical_payload(), submitted_method_ids=("pixhawk_rtk_live",), not_attempted={})
        payload = outcome_for(attempt, frozen).to_record()
        payload["status"] = "VALID"
        payload["recorded_geometry"] = dict(row(sequence).derived)
        outcomes.append(payload)
    record.note_outcome(outcomes[0])
    registry.stop(MEASUREMENT_ID, stopped_utc_ns=3_000_000_000, stopped_monotonic_ns=3_000_000_000)
    path = registry.context_for(MEASUREMENT_ID).stream_path("measurement_journal")
    path.parent.mkdir(exist_ok=True)
    path.write_text("".join(json.dumps(value) + "\n" for value in entries))
    return record, path, outcomes


@pytest.mark.parametrize("source_format", ("jsonl", "csv"))
def test_offline_cli_reuses_saved_geographic_results_and_never_recalculates(tmp_path, monkeypatch, capsys, source_format, real_geoid):
    from Workstation.tools.export_measurement_kml import main
    import Workstation.workstation_core.measurement_record as record_module
    record, journal, _ = saved_record(tmp_path)
    if source_format == "csv":
        csv_path = journal.with_suffix(".csv")
        with csv_path.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["record_json"])
            writer.writeheader()
            writer.writerows({"record_json": line} for line in journal.read_text().splitlines())
        journal.unlink()
        journal = csv_path
    original = journal.read_bytes()
    monkeypatch.setattr(record_module, "derive_method_result", lambda *_: pytest.fail("export recalculated geometry"))
    output = tmp_path / "offline 3D.kml"
    assert main([str(record.workbook_path.parent), "--output", str(output)]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["state"] == "READY" and report["points"] == 1
    coordinates = ET.parse(output).findtext(".//k:Point/k:coordinates", namespaces=NS)
    assert tuple(map(float, coordinates.split(","))) == pytest.approx((126.978, 37.5665, 77.102527), abs=0.000001)
    assert report["geoid"]["model"] == "EGM96"
    assert journal.read_bytes() == original


def test_automatic_companion_refreshes_after_stop_and_late_outcome(tmp_path):
    from Workstation.workstation_core.measurement_workbook import MeasurementWorkbookWriter
    record, _, outcomes = saved_record(tmp_path, pending_second=True)
    assert record.state == "STOPPED_DRAINING"
    writer = MeasurementWorkbookWriter(checkpoint_interval_s=0.0,
        kml_writer=partial(publish_measurement_kml, geoid=KnownGeoid()))
    try:
        assert writer.write_now(record, reason="stop", timeout_s=5)
        output = record.workbook_path.with_suffix(".kml")
        assert len(ET.parse(output).findall(".//k:Point", NS)) == 1
        record.note_outcome(outcomes[1])
        assert record.state == "STOPPED"
        assert writer.write_now(record, reason="outcome", timeout_s=5)
        assert len(ET.parse(output).findall(".//k:Point", NS)) == 2
        report = json.loads(output.with_suffix(".kml.json").read_text())
        assert report["measurement_id"] == record.measurement_id
        assert report["measurement_state"] == "STOPPED"
        assert report["revision"] == record.written_revision
    finally:
        assert writer.close(timeout_s=5)


def test_status_publication_failure_is_reported_separately(tmp_path, monkeypatch):
    import Workstation.workstation_core.measurement_kml as module
    original_write = module._atomic_bytes
    def fail_status(path, payload):
        if path.suffix == ".json":
            raise OSError("status volume unavailable")
        original_write(path, payload)
    monkeypatch.setattr(module, "_atomic_bytes", fail_status)
    output = tmp_path / "status-failed.kml"
    report = publish_measurement_kml(snapshot(tmp_path, [row()]), output, geoid=KnownGeoid())
    assert output.is_file()
    assert report["state"] == "FAILED" and "KML status write failed" in report["error"]


def test_real_cli_subprocess_bootstraps_shared_package_without_pythonpath(tmp_path, real_geoid):
    record, journal, _ = saved_record(tmp_path)
    tool = Path(__file__).resolve().parents[1] / "tools" / "export_measurement_kml.py"
    output = tmp_path / "subprocess.kml"
    completed = subprocess.run([sys.executable, "-B", str(tool), str(journal), "--output", str(output)],
                               cwd=tmp_path, capture_output=True, text=True, timeout=10)
    assert completed.returncode == 0, completed.stderr
    assert json.loads(completed.stdout)["points"] == 1
    assert len(ET.parse(output).findall(".//k:Point", NS)) == 1


def test_blocked_kml_destination_does_not_cause_rewrite_or_event_loop(tmp_path):
    from Workstation.workstation_core.measurement_workbook import MeasurementWorkbookWriter
    registry = MeasurementRegistry(data_root_provider=lambda: tmp_path)
    record = registry.begin("blocked", started_utc_ns=1, started_monotonic_ns=1)
    registry.stop("blocked", stopped_utc_ns=2, stopped_monotonic_ns=2)
    output = record.workbook_path.with_suffix(".kml")
    output.mkdir()  # os.replace includes a DIFFERENT temporary filename each attempt.
    writer = MeasurementWorkbookWriter(checkpoint_interval_s=0.0)
    try:
        assert writer.write_now(record, reason="stop", timeout_s=5)
        assert record.storage_snapshot()["state"] == "READY"
        assert record.storage_snapshot()["kml"]["state"] == "FAILED"
        assert writer.snapshot()["write_count"] <= 2  # source snapshot plus one failure event
        assert len([e for e in record.snapshot().events if e.event_type == "KML_EXPORT_FAILURE"]) == 1
    finally:
        # A regression must still let the daemon drain/close instead of leaking
        # the intentionally failing writer into subsequent test cases.
        writer._write_kml = lambda *args: {"state": "EMPTY", "error": ""}
        assert writer.close(timeout_s=5)
