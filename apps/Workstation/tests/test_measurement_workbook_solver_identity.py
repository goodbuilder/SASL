"""Reopen exported workbooks to verify solver siblings never share identity."""
from dataclasses import replace

from Workstation.workstation_core.measurement_workbook import (
    write_measurement_workbook, _flat_rows, SECTION_A, SECTION_B, SECTION_C, SECTION_D, SECTION_E,
)
from Workstation.workstation_core.measurement_report import rt_id
from Workstation.workstation_core.measurement_record import METHOD_SHEET_NAMES
from Workstation.workstation_core.measurement_xlsx_read import read_workbook, table_rows, find_marker_row
from Workstation.workstation_core.method_evaluation import METHOD_EVALUATION_SCHEMA_V2
from Workstation.tests.test_measurement_record_solver_identity import setup_record
from Workstation.tests.measurement_fixtures import outcome_for


def populated_solver_record():
    record, attempt, snapshot, first = setup_record()
    requests = (
        replace(first, pose_solution_id="pose-a", batch_id="batch"),
        replace(first, solver_id="EPNP", solver_config_id="config-b", solver_run_id="run-b", pose_solution_id="pose-b", batch_id="batch"),
        replace(first, solver_id="IPPE", solver_config_id="config-c", solver_run_id="run-c", pose_solution_id="pose-c", batch_id="batch"),
    )
    record.register_pair(snapshot.canonical_payload(), submitted_method_ids=(first.method_id,),
                         submitted_requests=tuple(request.to_mapping() for request in requests),
                         not_attempted={}, method_evidence={first.method_id: {"input": "shared"}})
    base = outcome_for(attempt, snapshot)
    for index, request in enumerate(requests[:2]):
        values = {name: getattr(request, name) for name in ("solver_id", "solver_config_id", "solver_run_id", "observation_set_id", "pose_solution_id", "batch_id")}
        outcome = replace(base, schema=METHOD_EVALUATION_SCHEMA_V2, **values)
        if index == 1:
            outcome = replace(outcome, status="FAILED", result={}, reasons=("bad fit",))
        record.note_outcome(outcome.to_record())
    record.set_selected_solver(method_id=first.method_id, solver_id=first.solver_id, solver_config_id=first.solver_config_id)
    return record, first.method_id


def test_solver_identity_survives_export_reopen_sections_flat_and_exact(tmp_path):
    record, method = populated_solver_record()
    snapshot = record.snapshot()
    output = write_measurement_workbook(snapshot, tmp_path / "solvers.xlsx", write_utc_ns=123)
    sheets = read_workbook(output)
    method_grid = sheets[METHOD_SHEET_NAMES[method]]
    for marker in (SECTION_A, SECTION_B, SECTION_C, SECTION_E):
        rows = table_rows(method_grid, find_marker_row(method_grid, marker) + 1)
        assert {row["solver_run_id"] for row in rows} == {"run-a", "run-b", "run-c"}
        assert all(row["observation_set_id"] == "obs" for row in rows)
        assert all(row["batch_id"] == "batch" for row in rows)
    evidence = table_rows(method_grid, find_marker_row(method_grid, SECTION_D) + 1)
    assert {row["solver_run_id"] for row in evidence} == {"run-a", "run-b", "run-c"}
    flat = [row for row in table_rows(sheets["90_Flat"]) if row["method_id"] == method]
    projected = [row for row in _flat_rows(snapshot) if row["method_id"] == method]
    assert [(row["solver_run_id"], row["Status"]) for row in flat] == [(row["solver_run_id"], row["Status"]) for row in projected]
    assert len({row["rt_id"] for row in table_rows(method_grid, find_marker_row(method_grid, SECTION_A) + 1)}) == 3
    exact = [row for row in table_rows(sheets["91_Exact"]) if row["method_id"] == method]
    # Failed solves still retain exact input rays/K,D; pending work has none.
    assert exact and {row["solver_run_id"] for row in exact} == {"run-a", "run-b"}


def test_front_comparison_rt_links_and_representative_are_solver_specific(tmp_path):
    record, method = populated_solver_record()
    snapshot = record.snapshot()
    sheets = read_workbook(write_measurement_workbook(snapshot, tmp_path / "front.xlsx"))
    compare = table_rows(sheets["01_거리비교"], 4)
    assert len(compare) == 1
    assert any("SQPNP" in key for key in compare[0])
    assert any("EPNP" in key for key in compare[0])
    assert any("IPPE" in key for key in compare[0])
    coordinates = [row for row in table_rows(sheets["02_좌표결과"], 4) if row["solver_id"] in {"SQPNP", "EPNP", "IPPE"}]
    assert len(coordinates) == 3
    assert {row["solver_run_id"] for row in coordinates if row["Representative"] == "YES"} == {"run-a"}
    results = snapshot.method_results_for(method)
    assert len({rt_id(row) for row in results}) == 3
    assert set(row["R,t 번호"] for row in coordinates) == {rt_id(row) for row in results}


def test_repeated_run_same_configuration_is_explicit_in_compare(tmp_path):
    record, method = populated_solver_record()
    snapshot = record.snapshot()
    original = snapshot.method_results_for(method)[0]
    repeated = replace(original, solver_run_id="run-repeat")
    snapshot = replace(snapshot, method_results=(*snapshot.method_results, repeated))
    sheets = read_workbook(write_measurement_workbook(snapshot, tmp_path / "repeated.xlsx"))
    row = table_rows(sheets["01_거리비교"], 4)[0]
    sqp_value = next(value for key, value in row.items() if "SQPNP" in key)
    assert sqp_value == "다중 실행 (2)"
