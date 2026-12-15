"""Compare saved XLSX caches with report values, including an independent engine copy."""
import argparse
import hashlib
import json
import math
import posixpath
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

S = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def values(path):
    with ZipFile(path) as z:
        shared = []
        if 'xl/sharedStrings.xml' in z.namelist():
            shared = [''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        rels = {r.attrib['Id']: r.attrib['Target'] for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        result = {}
        workbook = ET.fromstring(z.read('xl/workbook.xml'))
        for sheet in workbook.find(S+'sheets'):
            target = rels[sheet.attrib[R+'id']]
            member = target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
            if sheet.attrib['name'] not in {'위치오차 요약', '실제 자세오차', '비행별 평균'}:
                continue
            cells = {}
            for cell in ET.fromstring(z.read(member)).iter(S+'c'):
                v = cell.find(S+'v')
                kind = cell.attrib.get('t')
                if kind == 'e':
                    raise ValueError(f"Formula error in {sheet.attrib['name']}!{cell.attrib['r']}")
                if kind == 'inlineStr':
                    value = ''.join(cell.find(S+'is').itertext())
                elif v is None or v.text is None:
                    value = None
                elif kind == 's':
                    value = shared[int(v.text)]
                elif kind == 'str':
                    value = v.text
                else:
                    value = float(v.text)
                cells[cell.attrib['r']] = value
            result[sheet.attrib['name']] = cells
        for name in z.namelist():
            if (name.startswith('xl/worksheets/') and name.endswith('.xml')
                    and re.search(rb'\bt=[\"\x27]e[\"\x27]', z.read(name))):
                raise ValueError(f'Formula error in saved worksheet {name}')
    return result


def verify(report, path):
    sheets = values(path)
    checked = 0
    largest = 0.0

    def check(sheet, cell, expected):
        nonlocal checked, largest
        actual = sheets[sheet].get(cell)
        if expected is None:
            if actual not in (None, ''):
                raise ValueError(f'Missing value became numeric: {sheet}!{cell}')
        else:
            tolerance = max(1e-9, 32*math.ulp(1.0)*abs(expected))
            if not isinstance(actual, (float, int)) or abs(actual-expected) > tolerance:
                raise ValueError(f'Mismatch {sheet}!{cell}: {actual} vs {expected}')
            largest = max(largest, abs(actual-expected))
        checked += 1

    for pidx, pop in enumerate(['MC100','paper_MC20']):
        for gidx, g in enumerate(report['populations'][pop]['groups']):
            row = 9 + pidx*30 + gidx
            entries = {'G':g['finite_rmse_run_count'], 'H':g['rmse_m']['mean'],
                       'I':g['between_flight_mean_sample_sd_m'], 'J':g['rmse_m']['median'], 'K':g['rmse_m']['q95'],
                       'L':g['mean_valid_reconstruction_fraction_failure_inclusive'],
                       'M':next(x['fraction'] for x in g['target_attainment'] if x['target_m']==2),
                       'N':g['zero_valid_reconstruction_run_count'], 'O':g['converged_run_count']}
            for column, expected in entries.items():
                check('위치오차 요약', f'{column}{row}', expected)
            fields = ['left_yaw_heading_deg','right_yaw_heading_deg','common_yaw_error_deg','differential_yaw_error_deg']
            for i,field in enumerate(fields):
                check('실제 자세오차', f'{chr(69+2*i)}{row}', g['angle_errors_deg'][field]['mean'])
                check('실제 자세오차', f'{chr(70+2*i)}{row}', g['angle_errors_deg'][field]['rmse'])
            check('실제 자세오차', f'M{row}', g['angle_errors_deg']['differential_yaw_error_deg']['q95_absolute'])
            check('실제 자세오차', f'N{row}', g['angle_errors_deg']['common_yaw_error_deg']['count'])
            for col,field in [('O','left_roll_optical_deg'),('P','right_roll_optical_deg'),('Q','left_pitch_correction_deg'),('R','right_pitch_correction_deg')]:
                check('실제 자세오차',f'{col}{row}',g['angle_errors_deg'][field]['rmse'])
            for i, flight in enumerate(g['flight_means']):
                check('비행별 평균', f'F{7+pidx*150+gidx*5+i}', flight['mean_rmse_m'])
    return {'status':'PASS', 'checked_outputs':checked, 'max_absolute_difference':largest,
            'tolerance':'max(1e-9,32*machine_epsilon*abs(reference))',
            'xlsx_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--xlsx', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    args = parser.parse_args()
    result = verify(json.loads(args.report.read_text()), args.xlsx)
    with args.receipt.open('x') as stream:
        json.dump(result,stream,indent=2)
        stream.write('\n')
    print(json.dumps(result))


if __name__=='__main__':
    main()
