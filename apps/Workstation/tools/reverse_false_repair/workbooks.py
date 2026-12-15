"""Rebuild app-format derivative workbooks and verify every captured outcome.

This invokes the existing application exporter, not an independently authored
spreadsheet. Frames: R,t maps left optical RDF to right optical RDF; public
Forward/Right/Down are baseline-center FRD metres. Geolocation uses left RDF.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import sys
from types import MappingProxyType

APP = Path(__file__).resolve().parents[2]
REPO = APP.parents[1]
sys.path[:0] = [str(APP.parent), str(REPO / 'common/python')]
from Workstation.workstation_core.measurement_journal import load_measurement_record
from Workstation.workstation_core.measurement_workbook import write_measurement_workbook
from Workstation.workstation_core.measurement_reproduce import (
    reproduce_workbook, reproduce_workbook_exact, reproduce_target_coordinates_exact,
)
from Workstation.workstation_core import measurement_reproduce as reproduction
from Workstation.workstation_core.measurement_xlsx_read import read_workbook, table_rows_with_parts
from Workstation.workstation_core.target_coordinates import TARGET_COORDINATE_FIELDS
from Workstation.workstation_core.target_level_coordinates import LEVEL_OUTPUT_FIELDS

METHOD = 'pixhawk_rp_gps_baseline_yaw'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def outcomes(path):
    result = {}
    for line in path.open():
        item = json.loads(line)
        if item.get('kind') == 'outcome':
            value = item['payload']
            key = (value['pair_id'], value['method_id'])
            assert key not in result, ('duplicate outcome', key)
            result[key] = value
    return result


def equal(actual, expected, context):
    if expected is None:
        assert actual in (None, '', 'N/A'), (context, actual, expected)
    elif isinstance(expected, (float, int)) and not isinstance(expected, bool):
        assert isinstance(actual, (float, int)) and math.isclose(
            actual, expected, rel_tol=1e-9, abs_tol=1e-9
        ), (context, actual, expected)
    else:
        assert actual == expected, (context, actual, expected)


def build(session):
    session = session.resolve()
    manifest = json.loads((session / 'repair_manifest.json').read_text())
    assert manifest.get('status') != 'RAW_COMPLETE_WORKBOOK_PENDING', 'raw finalization has not completed'
    prefix = session.name
    journal = session / 'raw' / f'{prefix}_measurement_journal.jsonl'
    original = (session / manifest['source_relative_to_package']).resolve()
    old = outcomes(original / 'raw' / journal.name)
    new = outcomes(journal)
    assert new.keys() == old.keys(), 'outcome coverage differs from original'
    affected = [key for key in new if key[1] == METHOD]
    assert len(affected) == manifest['affected_outcomes']
    for key, value in new.items():
        if key[1] != METHOD:
            assert value == old[key], ('unrelated outcome changed', key)
        else:
            # Canonical attempts omit default-valued fields (False included).
            assert value['attempt_payload'].get('measurement_yaw_reverse', False) is False
            assert value['attempt_payload']['measurement_yaw_selection_mode'] == 'auto'
    target = session / f'{prefix}_measurement.xlsx'
    evidence = session / 'workbook_verification.json'
    journal_hash = digest(journal)
    if evidence.exists():
        prior = json.loads(evidence.read_text())
        if (prior.get('status') == 'PASS' and prior.get('journal_sha256') == journal_hash
                and target.exists() and prior.get('workbook_sha256') == digest(target)):
            print(prefix, 'SKIP_VERIFIED', flush=True)
            return prior
        raise ValueError(f'{prefix}: existing verification no longer matches; investigate before rebuilding')
    record = load_measurement_record(journal)
    snapshot = record.snapshot()
    assert snapshot.storage.get('state') == 'READY', snapshot.storage
    actual_results = {(r.pair_id, r.method_id): r for r in snapshot.method_results if r.outcome}
    assert actual_results.keys() == new.keys(), 'journal rebuild dropped outcomes'
    if not target.exists():
        write_measurement_workbook(snapshot, target)
    print(prefix, 'WORKBOOK_WRITTEN', flush=True)
    # One actual disk readback; immutable grids are shared only by the three
    # independent reproduction algorithms below. No computed result is cached.
    sheets = MappingProxyType({
        name: tuple(tuple(row) for row in grid)
        for name, grid in read_workbook(target).items()
    })
    flat = {(str(r['pair_id']), str(r['method_id'])): r
            for r in table_rows_with_parts(sheets, '90_Flat') if r.get('Attempted') == 'YES'}
    assert flat.keys() == new.keys(), '90_Flat does not cover all outcomes'
    field_map = {'Forward': 'forward_m', 'Right': 'right_m', 'Down': 'down_m', 'Range': 'range_m',
                 **{k: k for k in (*TARGET_COORDINATE_FIELDS, *LEVEL_OUTPUT_FIELDS,
                                   'ray_gap_m', 'ray_angle_deg', 'left_depth_m', 'right_depth_m')}}
    for key, value in new.items():
        row = flat[key]
        assert row['Status'] == value['status'], ('status', key)
        derived = value['recorded_geometry']
        for column, field in field_map.items():
            equal(row.get(column), derived.get(field), (key, column))
    print(prefix, 'FLAT_VERIFIED', len(new), flush=True)
    original_reader = reproduction.read_workbook

    def cached_read(path):
        assert Path(path).resolve() == target, 'unexpected workbook in scoped readback'
        return sheets

    reproduction.read_workbook = cached_read
    try:
        decimal = reproduce_workbook(target)
        print(prefix, 'DECIMAL_REPLAYED', len(decimal), flush=True)
        exact = reproduce_workbook_exact(target)
        print(prefix, 'EXACT_REPLAYED', len(exact), flush=True)
        geo = reproduce_target_coordinates_exact(target)
    finally:
        reproduction.read_workbook = original_reader
    del sheets
    for name, results in [('decimal', decimal), ('exact', exact)]:
        assert len(results) == len(new), (name, 'count', len(results), len(new))
        assert {(r.pair_id, r.method_id) for r in results} == new.keys(), (name, 'keys')
        assert all(r.reason != 'missing_input' for r in results), (name, 'missing input')
        failures = [(r.pair_id, r.method_id, r.stored, r.reproduced, r.reason)
                    for r in results if not r.close()]
        assert not failures, (name, failures[:3])
    expected_geo = {key for key, value in new.items()
                    if any(value['result'].get(k) is not None for k in TARGET_COORDINATE_FIELDS)}
    assert {(r['pair_id'], r['method_id']) for r in geo} == expected_geo
    for item in geo:
        for name in TARGET_COORDINATE_FIELDS:
            equal(item['reproduced'].get(name), item['stored'].get(name),
                  ('geolocation replay', item['pair_id'], item['method_id'], name))
    result = {'status': 'PASS', 'journal_sha256': journal_hash, 'workbook_sha256': digest(target),
              'outcomes': len(new), 'affected_yaw90': len(affected),
              'unchanged_other_outcomes': len(new) - len(affected),
              'decimal_reproduced': len(decimal), 'exact_reproduced': len(exact),
              'exact_bit_equal': sum(r.bit_equal for r in exact), 'geolocation_reproduced': len(geo),
              'numeric_tolerance': {'relative': 1e-9, 'absolute': 1e-9},
              'checks': ['original unrelated outcomes identical', 'journal complete and READY',
                         'all outcomes in 90_Flat with matching status/results',
                         'all FRD/range reproduced from workbook inputs',
                         'all available WGS84 fields reproduced from exact workbook inputs'],
              'visual_review': 'NOT_RUN; production application exporter layout preserved'}
    evidence.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(prefix, json.dumps(result), flush=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--session', type=Path)
    args = parser.parse_args()
    destination = REPO / '.local/workstation_data/recordings/수정_Reverse_false'
    sessions = [args.session] if args.session else sorted(
        p.parent for p in destination.glob('*/repair_manifest.json')
        if json.loads(p.read_text()).get('status') != 'RAW_COMPLETE_WORKBOOK_PENDING'
    )
    for session in sessions:
        build(session)
