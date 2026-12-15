from __future__ import annotations

import json
import posixpath
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pytest


SIM_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM_ROOT))

from campaigns.stereo_v1_1.workbook_campaign import (
    DEFAULT_WORKBOOK,
    LEGACY_DEFAULT_WORKBOOK,
    build_workbook_plan,
    initialize_workbook_campaign,
    read_numeric_workbook,
    reference_from_parameters,
    scenario_environment,
    validate_supported_run,
)


NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def _truncate_to_runs(source: Path, destination: Path, run_count: int) -> None:
    with zipfile.ZipFile(source) as original:
        workbook = ET.fromstring(original.read("xl/workbook.xml"))
        relationships = ET.fromstring(original.read("xl/_rels/workbook.xml.rels"))
        targets = {item.attrib["Id"]: item.attrib["Target"] for item in relationships}
        sheet_members = {}
        for sheet in workbook.findall("m:sheets/m:sheet", NS):
            target = targets[sheet.attrib[f"{{{NS['r']}}}id"]]
            member = posixpath.normpath(target.lstrip("/") if target.startswith("/")
                                        else posixpath.join("xl", target))
            sheet_members[member] = sheet.attrib["name"]
        v3 = "Defaults" in sheet_members.values()
        with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as edited:
            for item in original.infolist():
                data = original.read(item.filename)
                if item.filename in sheet_members:
                    sheet_name = sheet_members[item.filename]
                    root = ET.fromstring(data)
                    sheet_data = root.find("m:sheetData", NS)
                    for row in list(sheet_data.findall("m:row", NS)):
                        if int(row.attrib["r"]) <= 1 or (v3 and sheet_name == "Defaults"):
                            continue
                        if sheet_name == "Runs" or not v3:
                            keep = int(row.attrib["r"]) <= run_count + 1
                        else:
                            sequence_cell = row.find("m:c[@r='A%d']/m:v" % int(row.attrib["r"]), NS)
                            keep = sequence_cell is not None and 1 <= int(float(sequence_cell.text)) <= run_count
                        if not keep:
                            sheet_data.remove(row)
                    dimension = root.find("m:dimension", NS)
                    if dimension is not None:
                        header = sheet_data.find("m:row", NS)
                        last_header_cell = header.findall("m:c", NS)[-1].attrib["r"]
                        end_column = "".join(char for char in last_header_cell if char.isalpha())
                        end_row = max(int(row.attrib["r"]) for row in sheet_data.findall("m:row", NS))
                        dimension.set("ref", f"A1:{end_column}{end_row}")
                    data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
                edited.writestr(item, data)


def _remove_v3_run(source: Path, destination: Path, sequence: int) -> None:
    with zipfile.ZipFile(source) as original:
        members = _sheet_member_map(original)
        with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as edited:
            for item in original.infolist():
                data = original.read(item.filename)
                name = next((sheet for sheet, member in members.items()
                             if member == item.filename), None)
                if name is not None and name != "Defaults":
                    root = ET.fromstring(data)
                    sheet_data = root.find("m:sheetData", NS)
                    for row in list(sheet_data.findall("m:row", NS)):
                        if int(row.attrib["r"]) == 1:
                            continue
                        cell = row.find("m:c[@r='A%d']/m:v" % int(row.attrib["r"]), NS)
                        if cell is not None and int(float(cell.text)) == sequence:
                            sheet_data.remove(row)
                    dimension = root.find("m:dimension", NS)
                    if dimension is not None:
                        header = sheet_data.find("m:row", NS)
                        end_cell = header.findall("m:c", NS)[-1].attrib["r"]
                        end_column = "".join(character for character in end_cell if character.isalpha())
                        end_row = max(int(row.attrib["r"]) for row in sheet_data.findall("m:row", NS))
                        dimension.set("ref", f"A1:{end_column}{end_row}")
                    data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
                edited.writestr(item, data)


def _sheet_member_map(archive: zipfile.ZipFile) -> dict[str, str]:
    workbook = ET.fromstring(archive.read("xl/workbook.xml"))
    relationships = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
    targets = {item.attrib["Id"]: item.attrib["Target"] for item in relationships}
    result = {}
    for sheet in workbook.findall("m:sheets/m:sheet", NS):
        target = targets[sheet.attrib[f"{{{NS['r']}}}id"]]
        result[sheet.attrib["name"]] = posixpath.normpath(
            target.lstrip("/") if target.startswith("/") else posixpath.join("xl", target)
        )
    return result


def _shared_strings(archive: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in archive.namelist():
        return []
    root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
    return ["".join(text.text or "" for text in item.findall(".//m:t", NS))
            for item in root.findall("m:si", NS)]


def _cell_text(cell: ET.Element | None, shared: list[str]) -> str | None:
    if cell is None:
        return None
    if cell.attrib.get("t") == "s":
        return shared[int(cell.findtext("m:v", namespaces=NS))]
    if cell.attrib.get("t") == "inlineStr":
        return "".join(text.text or "" for text in cell.findall(".//m:t", NS))
    return cell.findtext("m:v", namespaces=NS)


def _column_number(reference: str) -> int:
    number = 0
    for character in reference:
        if character.isalpha():
            number = number * 26 + ord(character.upper()) - ord("A") + 1
    return number


def _set_numeric_cell(root: ET.Element, reference: str, value: float) -> None:
    row_number = int("".join(character for character in reference if character.isdigit()))
    data = root.find("m:sheetData", NS)
    row = next((item for item in data.findall("m:row", NS)
                if int(item.attrib["r"]) == row_number), None)
    if row is None:
        row = ET.Element(f"{{{NS['m']}}}row", {"r": str(row_number)})
        data.append(row)
    cell = next((item for item in row.findall("m:c", NS)
                 if item.attrib.get("r") == reference), None)
    if cell is None:
        cell = ET.Element(f"{{{NS['m']}}}c", {"r": reference, "t": "n"})
        row.append(cell)
    else:
        cell.attrib.pop("t", None)
    value_node = cell.find("m:v", NS)
    if value_node is None:
        value_node = ET.SubElement(cell, f"{{{NS['m']}}}v")
    value_node.text = str(value)
    row[:] = sorted(row, key=lambda item: _column_number(item.attrib.get("r", "A1")))


def _edit_manifest_sheet(source: Path, destination: Path, sheet_name: str, editor) -> None:
    with zipfile.ZipFile(source) as original:
        members = _sheet_member_map(original)
        strings = _shared_strings(original)
        root = ET.fromstring(original.read(members[sheet_name]))
        editor(root, strings)
        sheet_data = root.find("m:sheetData", NS)
        dimension = root.find("m:dimension", NS)
        header = sheet_data.find("m:row", NS)
        last_header_cell = max(header.findall("m:c", NS), key=lambda cell: _column_number(cell.attrib["r"]))
        end_column = "".join(char for char in last_header_cell.attrib["r"] if char.isalpha())
        end_row = max(int(row.attrib["r"]) for row in sheet_data.findall("m:row", NS))
        if dimension is not None:
            dimension.set("ref", f"A1:{end_column}{end_row}")
        member = members[sheet_name]
        edited_sheet = ET.tostring(root, encoding="utf-8", xml_declaration=True)
        with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as edited:
            for item in original.infolist():
                edited.writestr(item, edited_sheet if item.filename == member else original.read(item.filename))


def _set_text_cell(root: ET.Element, reference: str, value: str) -> None:
    row_number = int("".join(char for char in reference if char.isdigit()))
    data = root.find("m:sheetData", NS)
    row = next(item for item in data.findall("m:row", NS) if int(item.attrib["r"]) == row_number)
    cell = next(item for item in row.findall("m:c", NS) if item.attrib.get("r") == reference)
    cell.attrib["t"] = "inlineStr"
    value_node = cell.find("m:v", NS)
    if value_node is not None:
        cell.remove(value_node)
    inline = cell.find("m:is", NS)
    if inline is None:
        inline = ET.SubElement(cell, f"{{{NS['m']}}}is")
    else:
        inline.clear()
    text_node = ET.SubElement(inline, f"{{{NS['m']}}}t")
    text_node.text = value


def _edit_v3_workbook(source: Path, destination: Path, *, shared_speed=None,
                      motion_override=None, motion_override_sequence=1,
                      remove_motion_override=False, path_bow_zero=False) -> None:
    with zipfile.ZipFile(source) as original:
        members = _sheet_member_map(original)
        strings = _shared_strings(original)
        modified = {}
        for name, member in members.items():
            if name not in {"Defaults", "Motion", "Path"}:
                continue
            root = ET.fromstring(original.read(member))
            if name == "Defaults" and shared_speed is not None:
                for row in root.findall("m:sheetData/m:row", NS):
                    category = _cell_text(row.find("m:c[@r='A%d']" % int(row.attrib["r"]), NS), strings)
                    parameter = _cell_text(row.find("m:c[@r='B%d']" % int(row.attrib["r"]), NS), strings)
                    if category == "Motion" and parameter and parameter.startswith("Cruise speed v along 3D path arc length"):
                        _set_numeric_cell(root, f"C{row.attrib['r']}", shared_speed)
                        break
                else:
                    raise AssertionError("Motion cruise-speed default was not found")
            if name == "Motion" and motion_override is not None:
                _set_numeric_cell(root, "A2", motion_override_sequence)
                _set_numeric_cell(root, "E2", motion_override)
            if name == "Motion" and remove_motion_override:
                data = root.find("m:sheetData", NS)
                for row in list(data.findall("m:row", NS)):
                    if int(row.attrib["r"]) == 1:
                        continue
                    sequence = row.find("m:c[@r='A%d']/m:v" % int(row.attrib["r"]), NS)
                    if sequence is not None and int(float(sequence.text)) == 1:
                        data.remove(row)
            if name == "Path" and path_bow_zero:
                for row in root.findall("m:sheetData/m:row", NS):
                    if int(row.attrib["r"]) == 1:
                        continue
                    sequence = row.find("m:c[@r='A%d']/m:v" % int(row.attrib["r"]), NS)
                    if sequence is not None and int(float(sequence.text)) == 2:
                        _set_numeric_cell(root, f"D{row.attrib['r']}", 0)
                        break
                else:
                    raise AssertionError("Path run 2 override was not found")
            modified[member] = ET.tostring(root, encoding="utf-8", xml_declaration=True)

        with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as edited:
            for item in original.infolist():
                edited.writestr(item, modified.get(item.filename, original.read(item.filename)))


def test_default_manifest_workbook_compiles_exact_order_seeds_scopes_and_references():
    plan = build_workbook_plan(DEFAULT_WORKBOOK)
    assert plan["planned_run_count"] == 39
    assert [row["sequence"] for row in plan["planned_runs"]] == list(range(1, 40))
    assert [row["run_id"] for row in plan["planned_runs"][:3]] == [
        "G0-P0-R01", "G0-P1-R01", "G0-P2-R01",
    ]
    assert [row["seed_requested"] for row in plan["planned_runs"]] == list(range(2026100501, 2026100540))
    assert plan["seed_policy"] == "manifest_required"
    assert all(row["attempt_id"] == "a01" for row in plan["planned_runs"])
    assert all(row["data_split"] == "development_calibration" for row in plan["planned_runs"]
               if row["role"] == "calibration")
    assert all(row["data_split"] == "locked_final_test" for row in plan["planned_runs"]
               if row["role"] == "final_evaluation")
    assert plan["planned_runs"][5]["reference_preview"]["minimum_camera_edge_margin_px"] >= 32

    parameters = plan["planned_runs"][0]["parameters"]
    reference = reference_from_parameters(parameters)
    assert reference["reference_update_hz"] == 50
    assert reference["samples"][0]["t_science_s"] == 0
    assert reference["samples"][0]["heading_deg_clockwise_from_north"] == 180
    environment = scenario_environment(parameters, 1)
    assert environment["CAMERA_CLIP_FAR_M"] == "1000.0"
    assert environment["CAM_L_OPTICAL_PITCH_DEG"] == "20.0"
    assert plan["workbook_schema_version"] == "sweep_manifest_v2"
    contract = plan["environment_contract"]
    assert {row["setting_id"] for row in contract} == {
        "source_world_asset", "installed_world_asset", "world_name",
        "lighting_background", "weather", "wind_setting",
    }
    assert all(row["scope"] == "campaign_fixed" and row["applies_to"] == "all_runs"
               for row in contract)
    assert plan["planned_runs"][0]["environment_contract"] == contract
    assert parameters["Vehicle"]["model_id"] == "x500_2m"
    assert parameters["Vehicle"]["reference_link"] == "vehicle_reference_link"
    model_catalog = {row["parameter_id"]: row for row in read_numeric_workbook(DEFAULT_WORKBOOK)["catalog"]}
    assert model_catalog["Vehicle.model_id"]["data_type"] == "text"
    assert model_catalog["Vehicle.model_id"]["per_run_allowed"] is False
    assert model_catalog["Vehicle.reference_link"]["per_run_allowed"] is False
    assert plan["planned_runs"][0]["parameter_sources"]["Vehicle"]["reference_link"] == "campaign_fixed"
    assert plan["planned_runs"][0]["parameter_sources"]["Vehicle"]["model_id"] == "campaign_fixed"
    assert plan["planned_runs"][0]["parameter_sources"]["Motion"]["cruise_speed_mps"] == "campaign_fixed"
    assert plan["planned_runs"][0]["parameter_sources"]["Vehicle"]["model_id"] == "campaign_fixed"
    assert plan["planned_runs"][1]["parameter_sources"]["Path"]["bow_amplitude_m"] == "run_variable"
    assert {row["status"] for row in plan["requirement_evaluations"]
            if row["stage"] == "plan"} == {"PASS"}


def test_environment_contract_rejects_unbound_per_run_world_changes(tmp_path: Path):
    modified = tmp_path / "run_specific_world_contract.xlsx"
    _edit_manifest_sheet(
        DEFAULT_WORKBOOK, modified, "EnvironmentContract",
        lambda root, strings: _set_text_cell(root, "B2", "run_variable"),
    )

    with pytest.raises(ValueError, match="campaign_fixed/all_runs only"):
        build_workbook_plan(modified)


def test_manifest_workbook_rejects_missing_or_fixed_run_values(tmp_path: Path):
    missing = tmp_path / "missing_run_parameter.xlsx"
    def remove_required_value(root, strings):
        data = root.find("m:sheetData", NS)
        for row in list(data.findall("m:row", NS)):
            if int(row.attrib["r"]) == 1:
                continue
            number = int(row.attrib["r"])
            run_id = _cell_text(row.find(f"m:c[@r='A{number}']", NS), strings)
            parameter_id = _cell_text(row.find(f"m:c[@r='B{number}']", NS), strings)
            if run_id == "G0-P0-R01" and parameter_id == "Path.bow_amplitude_m":
                data.remove(row)
                return
        raise AssertionError("expected RunParameters row was not found")
    _edit_manifest_sheet(DEFAULT_WORKBOOK, missing, "RunParameters", remove_required_value)
    with pytest.raises(ValueError, match="RunParameters for G0-P0-R01 is incomplete"):
        build_workbook_plan(missing)

    fixed_override = tmp_path / "fixed_parameter_override.xlsx"
    _edit_manifest_sheet(
        DEFAULT_WORKBOOK, fixed_override, "RunParameters",
        lambda root, strings: _set_text_cell(root, "B2", "Motion.cruise_speed_mps"),
    )
    with pytest.raises(ValueError, match="overrides campaign_fixed Motion.cruise_speed_mps"):
        build_workbook_plan(fixed_override)


def test_manifest_workbook_rejects_duplicate_requested_seeds(tmp_path: Path):
    edited = tmp_path / "duplicate_seed.xlsx"
    _edit_manifest_sheet(
        DEFAULT_WORKBOOK, edited, "RunManifest",
        lambda root, strings: _set_numeric_cell(root, "M3", 2026100501),
    )
    with pytest.raises(ValueError, match="manifest_required seeds must be nonnegative and unique"):
        build_workbook_plan(edited)


def test_workbook_declares_vehicle_model_and_rejects_unsupported_model(tmp_path: Path):
    edited = tmp_path / "unsupported_model.xlsx"
    def replace_model(root, strings):
        data = root.find("m:sheetData", NS)
        for row in data.findall("m:row", NS):
            if int(row.attrib["r"]) == 1:
                continue
            number = int(row.attrib["r"])
            parameter_id = _cell_text(row.find(f"m:c[@r='A{number}']", NS), strings)
            if parameter_id == "Vehicle.model_id":
                _set_text_cell(root, f"C{number}", "x500_2m_unavailable")
                return
        raise AssertionError("Vehicle.model_id parameter row was not found")
    _edit_manifest_sheet(DEFAULT_WORKBOOK, edited, "Parameters", replace_model)
    with pytest.raises(ValueError, match="Vehicle.model_id|REQ-VEHICLE-MODEL failed"):
        build_workbook_plan(edited)

    unsupported_reference = tmp_path / "unsupported_reference_link.xlsx"
    def replace_reference(root, strings):
        data = root.find("m:sheetData", NS)
        for row in data.findall("m:row", NS):
            if int(row.attrib["r"]) == 1:
                continue
            number = int(row.attrib["r"])
            parameter_id = _cell_text(row.find(f"m:c[@r='A{number}']", NS), strings)
            if parameter_id == "Vehicle.reference_link":
                _set_text_cell(root, f"C{number}", "base_link")
                return
        raise AssertionError("Vehicle.reference_link parameter row was not found")
    _edit_manifest_sheet(DEFAULT_WORKBOOK, unsupported_reference, "Parameters", replace_reference)
    with pytest.raises(ValueError, match="Vehicle.reference_link|REQ-VEHICLE-REFERENCE failed"):
        build_workbook_plan(unsupported_reference)


def test_shared_to_run_specific_parameter_edit_keeps_one_default_location(tmp_path: Path):
    edited = tmp_path / "shared_to_run_specific.xlsx"
    _edit_v3_workbook(LEGACY_DEFAULT_WORKBOOK, edited, shared_speed=4, motion_override=5)
    plan = build_workbook_plan(edited)
    first, second = plan["planned_runs"][:2]
    assert first["parameters"]["Motion"]["cruise_speed_mps"] == 5
    assert second["parameters"]["Motion"]["cruise_speed_mps"] == 4
    assert first["parameter_sources"]["Motion"]["cruise_speed_mps"] == "run_override"
    assert second["parameter_sources"]["Motion"]["cruise_speed_mps"] == "shared_default"


def test_run_specific_override_can_be_cleared_to_make_parameter_shared(tmp_path: Path):
    individual = tmp_path / "individual.xlsx"
    _edit_v3_workbook(LEGACY_DEFAULT_WORKBOOK, individual, shared_speed=4, motion_override=5)
    common_again = tmp_path / "common_again.xlsx"
    _edit_v3_workbook(individual, common_again, shared_speed=5, remove_motion_override=True)

    plan = build_workbook_plan(common_again)
    for row in plan["planned_runs"][:2]:
        assert row["parameters"]["Motion"]["cruise_speed_mps"] == 5
        assert row["parameter_sources"]["Motion"]["cruise_speed_mps"] == "shared_default"


def test_override_sequence_must_exist_in_runs_list(tmp_path: Path):
    edited = tmp_path / "unknown_override_sequence.xlsx"
    _edit_v3_workbook(LEGACY_DEFAULT_WORKBOOK, edited, motion_override=5,
                      motion_override_sequence=40)
    with pytest.raises(ValueError, match="override sequence 40 is not listed in Runs"):
        build_workbook_plan(edited)


def test_numeric_zero_in_override_is_not_treated_as_inherit(tmp_path: Path):
    edited = tmp_path / "explicit_zero_override.xlsx"
    _edit_v3_workbook(LEGACY_DEFAULT_WORKBOOK, edited, path_bow_zero=True)
    plan = build_workbook_plan(edited)
    second = plan["planned_runs"][1]
    assert second["parameters"]["Path"]["bow_amplitude_m"] == 0
    assert second["parameter_sources"]["Path"]["bow_amplitude_m"] == "run_override"
    assert second["shape"] == "straight"


def test_legacy_v2_workbook_remains_readable_with_identical_effective_parameters():
    legacy_path = SIM_ROOT / "config/campaign/v1_1/multi_flight_parameters_v1_1_numeric_v2.xlsx"
    legacy = read_numeric_workbook(legacy_path)
    current = read_numeric_workbook(LEGACY_DEFAULT_WORKBOOK)
    assert legacy["schema_version"] == "stereo_v1_1_numeric_v2"
    assert current["schema_version"] == "stereo_v1_1_numeric_v3"
    assert legacy["sequences"] == current["sequences"]
    for name in legacy["sheets"]:
        assert legacy["sheets"][name] == current["sheets"][name]


def test_run_count_comes_from_runs_list_and_parameter_tabs_may_be_sparse(tmp_path: Path):
    one_run = tmp_path / "one_run.xlsx"
    _truncate_to_runs(LEGACY_DEFAULT_WORKBOOK, one_run, 1)
    workbook = read_numeric_workbook(one_run)
    assert workbook["sequences"] == [1]
    plan = build_workbook_plan(one_run)
    assert plan["planned_run_count"] == 1
    assert plan["planned_runs"][0]["run_id"] == "XLSX-R0001"

    output = tmp_path / "campaign"
    summary = initialize_workbook_campaign(output, one_run)
    status = json.loads((output / "run_status.json").read_text(encoding="utf-8"))
    assert summary["planned_run_count"] == 1
    assert status["planned_run_count"] == 1
    assert status["schema_version"] == "stereo_v1_1_workbook_run_status_v1"
    changes = (output / "changes_log.jsonl").read_text(encoding="utf-8")
    assert '"source": "numeric_xlsx_workbook"' in changes
    assert status["run_slots"][0]["parameters"] == plan["planned_runs"][0]["parameters"]
    assert (output / "frozen_protocol" / "input_parameters.xlsx").is_file()
    assert status["workbook_sha256"] == plan["workbook_sha256"]


def test_removing_a_middle_run_preserves_other_numeric_ids(tmp_path: Path):
    edited = tmp_path / "without_run_2.xlsx"
    _remove_v3_run(LEGACY_DEFAULT_WORKBOOK, edited, 2)
    plan = build_workbook_plan(edited)
    assert plan["planned_run_count"] == 38
    assert [row["sequence"] for row in plan["planned_runs"][:3]] == [1, 3, 4]
    assert [row["run_id"] for row in plan["planned_runs"][:3]] == [
        "XLSX-R0001", "XLSX-R0003", "XLSX-R0004",
    ]


def test_workbook_attempt_persists_shared_and_override_sources(tmp_path: Path):
    from campaigns.stereo_v1_1 import campaign_run

    one_run = tmp_path / "one_run.xlsx"
    _truncate_to_runs(LEGACY_DEFAULT_WORKBOOK, one_run, 1)
    plan = build_workbook_plan(one_run)
    output = tmp_path / "campaign"
    initialize_workbook_campaign(output, one_run)

    attempt_id, attempt_dir, run_id = campaign_run._prepare_attempt(
        output, plan["planned_runs"][0], development=False,
    )

    sources = json.loads((attempt_dir / "workbook_parameter_sources.json").read_text(encoding="utf-8"))
    manifest = json.loads((attempt_dir / "run_manifest.json").read_text(encoding="utf-8"))
    assert run_id == "XLSX-R0001"
    assert sources["Motion"]["cruise_speed_mps"] == "shared_default"
    assert manifest["workbook_schema_version"] == "stereo_v1_1_numeric_v3"
    assert manifest["workbook_parameter_sources_file"] == "workbook_parameter_sources.json"
    assert "status" not in manifest
    assert manifest["attempt_id"] == attempt_id


def test_workbook_campaign_executes_rows_in_sequence_and_commits_each_slot(tmp_path, monkeypatch):
    from campaigns.stereo_v1_1 import campaign_run
    from campaigns.stereo_v1_1.campaign_status import begin_attempt, finish_attempt
    from campaigns.stereo_v1_1.workbook_campaign import execute_campaign

    two_runs = tmp_path / "two_runs.xlsx"
    _truncate_to_runs(LEGACY_DEFAULT_WORKBOOK, two_runs, 2)
    plan = build_workbook_plan(two_runs)
    output = tmp_path / "campaign"
    output.mkdir()
    (output / "environment_report.json").write_text(
        json.dumps({"status": "PREFLIGHT_PASS", "workbook_sha256": plan["workbook_sha256"]}),
        encoding="utf-8",
    )
    executed = []

    def fake_run_one(output_root, source):
        executed.append(source["sequence"])
        attempt, _ = begin_attempt(output_root, source["run_id"])
        qc = {"run_id": source["run_id"], "attempt_id": attempt["attempt_id"],
              "status": "VALID", "infrastructure_errors": [], "protocol_errors": [],
              "warnings": [], "evidence": {"controller_status": "science_completed"}}
        finish_attempt(output_root, source["run_id"], attempt["attempt_id"], qc)
        return qc

    monkeypatch.setattr(campaign_run, "_run_one", fake_run_one)
    monkeypatch.setattr(campaign_run, "_existing_sitl_processes", lambda: [])
    monkeypatch.setattr(campaign_run, "_audit_valid", lambda root: {"planned": 2, "valid_readback": 2})

    result = execute_campaign("run", two_runs, output)

    status = json.loads((output / "run_status.json").read_text(encoding="utf-8"))
    assert executed == [1, 2]
    assert result["status"] == "WORKBOOK_CAMPAIGN_COMPLETE"
    assert [row["status"] for row in status["run_slots"]] == ["VALID", "VALID"]


def test_unsupported_parameter_combination_is_rejected_before_flight():
    plan = build_workbook_plan(DEFAULT_WORKBOOK)
    parameters = json.loads(json.dumps(plan["planned_runs"][0]["parameters"]))
    parameters["Motion"]["intermediate_hold_s"] = 2
    with pytest.raises(ValueError, match="specifies where along s"):
        validate_supported_run(parameters)


def test_parameter_workbook_contains_no_seed_input():
    workbook = read_numeric_workbook(DEFAULT_WORKBOOK)
    assert workbook["campaign"]["seed_policy"] == "manifest_required"
    assert [row["seed_requested"] for row in workbook["run_manifest"]] == list(range(2026100501, 2026100540))


def test_requested_seed_policy_is_applied_and_legacy_environment_seed_is_cleared():
    from campaigns.stereo_v1_1.campaign_run import _apply_requested_seed

    seeded = {"SIM_GAZEBO_SEED": "stale"}
    _apply_requested_seed(seeded, {
        "seed_policy": "manifest_required", "seed_requested": 2026100501,
    }, workbook_source=True)
    assert seeded["SIM_GAZEBO_SEED"] == "2026100501"

    unseeded = {"SIM_GAZEBO_SEED": "stale"}
    _apply_requested_seed(unseeded, {
        "seed_policy": "none", "seed_requested": None,
    }, workbook_source=True)
    assert "SIM_GAZEBO_SEED" not in unseeded

    legacy = {"SIM_GAZEBO_SEED": "stale"}
    _apply_requested_seed(legacy, {"seed_requested": 123}, workbook_source=False)
    assert legacy["SIM_GAZEBO_SEED"] == "123"


def test_workbook_does_not_open_external_protocol_manifest(monkeypatch):
    original = Path.read_text
    def guarded(path, *args, **kwargs):
        if path.name == "04_run_manifest.json":
            raise AssertionError("external manifest must remain provenance only")
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, "read_text", guarded)
    plan = build_workbook_plan(DEFAULT_WORKBOOK)
    assert {run["protocol_version"] for run in plan["planned_runs"]} == {"1.2"}
    environment = scenario_environment(plan["planned_runs"][0]["parameters"], 1)
    for kind in ("COMMON", "RELATIVE"):
        for axis in ("ROLL", "PITCH", "YAW"):
            assert environment[f"{kind}_OPTICAL_{axis}_ERROR_DEG"] == "0.0"


@pytest.mark.parametrize("field,value", [
    ("CameraModel.far_clip_m", 700), ("Motion.setpoint_hz", 20),
    ("CameraPX4Mount.left_mount_pitch_deg", 8),
    ("CameraGeometry.left_up_m", 1), ("Capture.yolo_target_hz", 5),
])
def test_v1_2_rejects_scientific_parameter_drift(tmp_path, field, value):
    edited = tmp_path / "drift.xlsx"
    def replace(root, strings):
        for row in root.findall("m:sheetData/m:row", NS)[1:]:
            number = int(row.attrib["r"])
            if _cell_text(row.find(f"m:c[@r='A{number}']", NS), strings) == field:
                _set_numeric_cell(root, f"C{number}", value)
                return
        raise AssertionError(field)
    _edit_manifest_sheet(DEFAULT_WORKBOOK, edited, "Parameters", replace)
    with pytest.raises(ValueError, match=field):
        build_workbook_plan(edited)


@pytest.mark.parametrize("cell,value", [("D2", "unknown_protocol"),])
def test_unknown_protocol_cannot_bypass_contract(tmp_path, cell, value):
    edited = tmp_path / "unknown.xlsx"
    _edit_manifest_sheet(DEFAULT_WORKBOOK, edited, "Campaign",
                         lambda root, strings: _set_text_cell(root, cell, value))
    with pytest.raises(ValueError, match="unsupported campaign protocol_id"):
        build_workbook_plan(edited)


@pytest.mark.parametrize("cell,value", [("F2", "P4"), ("I2", "locked_final_test")])
def test_workbook_rejects_slot_semantic_drift(tmp_path, cell, value):
    edited = tmp_path / "slot.xlsx"
    _edit_manifest_sheet(DEFAULT_WORKBOOK, edited, "RunManifest",
                         lambda root, strings: _set_text_cell(root, cell, value))
    with pytest.raises(ValueError, match="differs from the v1.2 instruction"):
        build_workbook_plan(edited)


def test_v1_2_executes_four_pilot_slots_before_remaining_runs(tmp_path, monkeypatch):
    from campaigns.stereo_v1_1 import campaign_run
    from campaigns.stereo_v1_1.campaign_status import begin_attempt, finish_attempt
    from campaigns.stereo_v1_1.workbook_campaign import execute_campaign

    output = tmp_path / "campaign"
    output.mkdir()
    (output / "environment_report.json").write_text(json.dumps({"status": "PREFLIGHT_PASS"}))
    executed = []
    def fake_run_one(output_root, source):
        executed.append(source["run_id"])
        attempt, _ = begin_attempt(output_root, source["run_id"])
        qc = dict(run_id=source["run_id"], attempt_id=attempt["attempt_id"], status="VALID",
                  infrastructure_errors=[], protocol_errors=[], warnings=[], evidence={})
        finish_attempt(output_root, source["run_id"], attempt["attempt_id"], qc)
        return qc
    monkeypatch.setattr(campaign_run, "_run_one", fake_run_one)
    monkeypatch.setattr(campaign_run, "_existing_sitl_processes", lambda: [])
    monkeypatch.setattr(campaign_run, "_audit_valid", lambda root: {"planned": 39, "valid_readback": 39})
    assert execute_campaign("run", DEFAULT_WORKBOOK, output)["status"] == "WORKBOOK_CAMPAIGN_COMPLETE"
    assert executed[:4] == list(campaign_run.PILOT_IDS)
    assert len(executed) == len(set(executed)) == 39
    frozen = json.loads((output / "workbook_campaign_plan.json").read_text())
    assert [run["sequence"] for run in frozen["planned_runs"]] == list(range(1, 40))


def test_declared_v1_1_keeps_slot_contract_without_external_file(tmp_path):
    edited = tmp_path / "v1_1.xlsx"
    _edit_manifest_sheet(DEFAULT_WORKBOOK, edited, "Campaign",
                         lambda root, strings: _set_text_cell(root, "D2", "stereo_calibration_campaign_v1_1"))
    assert len(read_numeric_workbook(edited)["run_manifest"]) == 39
    corrupt = tmp_path / "v1_1_bad_seed.xlsx"
    _edit_manifest_sheet(edited, corrupt, "RunManifest",
                         lambda root, strings: _set_numeric_cell(root, "M2", 42))
    with pytest.raises(ValueError, match="seed_requested differs from the v1.1 instruction"):
        read_numeric_workbook(corrupt)


def _write_collection_manifest(destination: Path, *, rows=None, headers=None,
                               include_contract=True) -> None:
    """Append an independently authored v3 table to the unchanged v2 fixture."""
    headers = headers or (
        "contract_id", "schema_version", "pipeline_mode", "px4_scope",
        "required_descent_limit_mps",
    )
    if rows is None:
        rows = [("raw_stereo_collection", "1.0", "raw_only", "all_three", 2.0)]
    with zipfile.ZipFile(DEFAULT_WORKBOOK) as original:
        members = _sheet_member_map(original)
        workbook = ET.fromstring(original.read("xl/workbook.xml"))
        relationships = ET.fromstring(original.read("xl/_rels/workbook.xml.rels"))
        content_types = ET.fromstring(original.read("[Content_Types].xml"))
        campaign = ET.fromstring(original.read(members["Campaign"]))
        _set_text_cell(campaign, "A2", "sweep_manifest_v3")
        modified = {members["Campaign"]: ET.tostring(campaign)}
        if include_contract:
            sheets = workbook.find("m:sheets", NS)
            sheet_id = max(int(sheet.attrib["sheetId"]) for sheet in sheets) + 1
            relationship_id = f"rIdCollectionContract{sheet_id}"
            sheet_member = "xl/worksheets/collection_contract.xml"
            ET.SubElement(sheets, f"{{{NS['m']}}}sheet", {
                "name": "CollectionContract", "sheetId": str(sheet_id),
                f"{{{NS['r']}}}id": relationship_id,
            })
            ET.SubElement(relationships, "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship", {
                "Id": relationship_id,
                "Type": f"{NS['r']}/worksheet",
                "Target": "worksheets/collection_contract.xml",
            })
            ET.SubElement(content_types, "{http://schemas.openxmlformats.org/package/2006/content-types}Override", {
                "PartName": f"/{sheet_member}",
                "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml",
            })
            worksheet = ET.Element(f"{{{NS['m']}}}worksheet")
            data = ET.SubElement(worksheet, f"{{{NS['m']}}}sheetData")
            for row_number, values in enumerate([headers, *rows], start=1):
                row = ET.SubElement(data, f"{{{NS['m']}}}row", {"r": str(row_number)})
                for column_number, value in enumerate(values, start=1):
                    if value is None:
                        continue
                    cell = ET.SubElement(row, f"{{{NS['m']}}}c", {
                        "r": f"{chr(64 + column_number)}{row_number}",
                    })
                    if isinstance(value, str):
                        cell.attrib["t"] = "inlineStr"
                        inline = ET.SubElement(cell, f"{{{NS['m']}}}is")
                        ET.SubElement(inline, f"{{{NS['m']}}}t").text = value
                    else:
                        cell.attrib["t"] = "b" if isinstance(value, bool) else "n"
                        ET.SubElement(cell, f"{{{NS['m']}}}v").text = (
                            str(int(value)) if isinstance(value, bool) else str(value)
                        )
            modified.update({
                "xl/workbook.xml": ET.tostring(workbook),
                "xl/_rels/workbook.xml.rels": ET.tostring(relationships),
                "[Content_Types].xml": ET.tostring(content_types),
                sheet_member: ET.tostring(worksheet),
            })
        with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as edited:
            for item in original.infolist():
                edited.writestr(item, modified.pop(item.filename, original.read(item.filename)))
            for member, contents in modified.items():
                edited.writestr(member, contents)


def test_manifest_v3_preserves_catalog_geometry_native_protocol_and_all_39_rows(tmp_path):
    source = tmp_path / "raw_collection.xlsx"
    _write_collection_manifest(source)
    expected_contract = {
        "contract_id": "raw_stereo_collection", "schema_version": "1.0",
        "pipeline_mode": "raw_only", "px4_scope": "all_three",
        "required_descent_limit_mps": 2.0,
    }
    old_workbook = read_numeric_workbook(DEFAULT_WORKBOOK)
    workbook = read_numeric_workbook(source)
    assert workbook["schema_version"] == "sweep_manifest_v3"
    assert workbook["collection_contract"] == expected_contract
    assert workbook["catalog"] == old_workbook["catalog"]
    assert workbook["sheets"] == old_workbook["sheets"]
    assert workbook["environment_contract"] == old_workbook["environment_contract"]
    assert "collection_contract" not in old_workbook
    with zipfile.ZipFile(source) as archive:
        assert tuple(_sheet_member_map(archive))[-2:] == ("EnvironmentContract", "CollectionContract")
    plan = build_workbook_plan(source)
    assert plan["collection_contract"] == expected_contract
    assert plan["planned_run_count"] == 39
    assert [row["run_id"] for row in plan["planned_runs"][:4]] == [
        "G0-P0-R01", "G0-P1-R01", "G0-P2-R01", "G0-P3-R01",
    ]
    assert {row["protocol_version"] for row in plan["planned_runs"]} == {"1.2"}
    assert all(row["collection_contract"] == expected_contract for row in plan["planned_runs"])
    assert [row["seed_requested"] for row in plan["planned_runs"]] == list(range(2026100501, 2026100540))
    assert plan["execution_enabled"] is False
    assert plan["flight_results_present"] is False
    assert plan["planned_runs"][0]["parameters"]["CameraGeometry"]["left_east_m"] == -12.5
    assert plan["planned_runs"][0]["parameters"]["CameraGeometry"]["left_up_m"] == 0.1


def test_manifest_v3_contract_survives_frozen_plan_and_status_without_flight(tmp_path):
    source = tmp_path / "raw_collection.xlsx"
    _write_collection_manifest(source)
    output = tmp_path / "raw_plan"
    initialize_workbook_campaign(output, source)
    frozen_plan = json.loads((output / "workbook_campaign_plan.json").read_text())
    status = json.loads((output / "run_status.json").read_text())
    frozen_workbook = read_numeric_workbook(output / "frozen_protocol/input_parameters.xlsx")
    assert frozen_plan["collection_contract"] == frozen_workbook["collection_contract"]
    assert all(row["collection_contract"] == frozen_plan["collection_contract"]
               for row in status["run_slots"])
    assert all(row["status"] == "PLANNED" and not row["attempts"] for row in status["run_slots"])
    assert not (output / "원본_실행별").exists()


@pytest.mark.parametrize("column,value", [
    (0, "unrecognized_collection"), (1, "2.0"), (1, 1.0),
    (2, "capture_and_analysis"), (3, "vehicle_only"),
    (4, 1.5), (4, -2.0), (4, "2.0"), (4, True), (4, float("nan")),
    (4, float("inf")), (4, None),
])
def test_manifest_v3_rejects_unsupported_or_malformed_collection_contract(tmp_path, column, value):
    source = tmp_path / "invalid_collection.xlsx"
    row = ["raw_stereo_collection", "1.0", "raw_only", "all_three", 2.0]
    row[column] = value
    _write_collection_manifest(source, rows=[row])
    with pytest.raises(ValueError, match="CollectionContract"):
        read_numeric_workbook(source)


@pytest.mark.parametrize("row_count", [0, 2])
def test_manifest_v3_requires_exactly_one_collection_contract_row(tmp_path, row_count):
    source = tmp_path / "wrong_contract_count.xlsx"
    row = ("raw_stereo_collection", "1.0", "raw_only", "all_three", 2.0)
    _write_collection_manifest(source, rows=[row] * row_count)
    with pytest.raises(ValueError, match="CollectionContract must contain exactly one"):
        read_numeric_workbook(source)


def test_manifest_v3_requires_contract_table_and_exact_header(tmp_path):
    missing = tmp_path / "missing_contract.xlsx"
    _write_collection_manifest(missing, include_contract=False)
    with pytest.raises(ValueError, match="unsupported campaign schema"):
        read_numeric_workbook(missing)
    wrong_header = tmp_path / "wrong_contract_header.xlsx"
    _write_collection_manifest(wrong_header, headers=(
        "contract_id", "schema_version", "pipeline_mode", "px4_scope", "descent_limit_mps",
    ))
    with pytest.raises(ValueError, match="CollectionContract headers"):
        read_numeric_workbook(wrong_header)


def test_manifest_v3_keeps_environment_contract_validation(tmp_path):
    source = tmp_path / "raw_collection.xlsx"
    _write_collection_manifest(source)
    modified = tmp_path / "invalid_environment.xlsx"
    _edit_manifest_sheet(source, modified, "EnvironmentContract",
                         lambda root, strings: _set_text_cell(root, "B2", "run_variable"))
    with pytest.raises(ValueError, match="campaign_fixed/all_runs only"):
        read_numeric_workbook(modified)


def test_manifest_v3_does_not_downgrade_native_runtime_protocol(tmp_path):
    source = tmp_path / "raw_collection.xlsx"
    _write_collection_manifest(source)
    modified = tmp_path / "wrong_protocol.xlsx"
    _edit_manifest_sheet(source, modified, "Campaign",
                         lambda root, strings: _set_text_cell(root, "D2", "stereo_calibration_campaign_v1_1"))
    with pytest.raises(ValueError, match="CollectionContract requires campaign protocol_id"):
        read_numeric_workbook(modified)


def test_collection_contract_absence_preserves_legacy_plan_shape():
    for source in (DEFAULT_WORKBOOK, LEGACY_DEFAULT_WORKBOOK):
        plan = build_workbook_plan(source)
        assert "collection_contract" not in plan
        assert all("collection_contract" not in row for row in plan["planned_runs"])


def test_manifest_v3_plan_cli_exposes_contract_without_enabling_execution(tmp_path, monkeypatch, capsys):
    from campaigns.stereo_v1_1.workbook_campaign import main
    source = tmp_path / "raw_collection.xlsx"
    _write_collection_manifest(source)
    monkeypatch.setattr(sys, "argv", ["workbook_campaign.py", "plan", "--workbook", str(source)])
    assert main() == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["collection_contract"]["pipeline_mode"] == "raw_only"
    assert payload["collection_contract"]["required_descent_limit_mps"] == 2.0
    assert payload["planned_run_count"] == 39
    assert payload["execution_enabled"] is False
