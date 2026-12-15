"""Validate document hashes/contracts only; no flight modules are imported."""
import argparse
import hashlib
import json
import math
from pathlib import Path


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-live-sources',action='store_true')
    parser.add_argument('--record',action='store_true')
    args=parser.parse_args()
    root=Path(__file__).resolve().parent
    spec=json.loads((root/'03_experiment_spec_v2.json').read_text())
    manifest=json.loads((root/'04_run_manifest.json').read_text(encoding='utf-8-sig'))
    readiness=json.loads((root/'05_execution_readiness.json').read_text())
    expected={f'G0-{p}-R{r:02d}' for p in ['P0','P1','P2','P3','P4','V0'] for r in range(1,6)}
    expected|={f'G1-{p}-R{r:02d}' for p in ['P0','P4','V0'] for r in range(1,4)}
    rows=manifest['runs']
    assert manifest['total']==len(rows)==39
    assert {r['run_id'] for r in rows}==expected
    assert len({r['seed_requested'] for r in rows})==39
    assert [r['sequence'] for r in rows]==list(range(1,40))
    assert all(r['status']=='PLANNED' for r in rows)
    assert sha(root/'04_run_manifest.json')==spec['flights']['run_manifest_sha256']
    assert sum(r['role']=='calibration' for r in rows)==31
    assert sum(r['role']=='final_evaluation' for r in rows)==8
    assert spec['flights']['pilot_order']==['G0-P0-R01','G0-P4-R01','G0-V0-R01','G1-P4-R01']
    assert set(spec['flights']['pilot_order']).issubset(expected)
    assert spec['motion']['cruise_speed_3d_mps']==5
    assert spec['motion']['requested_MPC_Z_VEL_MAX_DN_mps']==2
    assert math.isclose(spec['motion']['straight_nominal_science_down_component_mps'],5*math.sin(math.radians(20)),abs_tol=1e-12)
    assert spec['motion']['straight_nominal_science_down_component_mps']<2
    assert spec['motion']['tracking_warning_is_hard_fail'] is False
    assert spec['motion']['tracking_warning_p95_m']==1
    assert set(spec['trajectories'])=={'P0','P1','P2','P3','P4','V0'}
    assert [spec['trajectories'][p]['east_amplitude_m'] for p in ['P0','P1','P2','P3','P4','V0']]==[0,3,6,3,6,0]
    assert all(spec['trajectories'][p]['north_start_m']==400 and spec['trajectories'][p]['north_end_m']==300 for p in ['P0','P1','P2','P3','P4'])
    assert spec['trajectories']['V0']['north_start_m']==600 and spec['trajectories']['V0']['north_end_m']==400
    assert spec['analysis']['primary_expected_result_slots']==31*100*3*2==18600
    assert spec['analysis']['manuscript_subset_result_slots']==31*20*3*2==3720
    assert spec['analysis']['G0_primary_slots']==25*100*6
    assert spec['analysis']['G1_primary_slots']==6*100*6
    assert spec['analysis']['group_count']==3*2*(5+2)
    assert spec['analysis']['sigma_six_level_extension']['with_G1_primary_slots']==93600
    assert spec['analysis']['sigma_six_level_extension']['default_enabled'] is False
    assert spec['camera']['primary_initial_heading_deg']['G1']=={'left':0,'right':0}
    assert spec['authoring_session_execution'] is False and readiness['runtime_ready'] is False
    assert all(r['status'] in ['IMPLEMENTATION_REQUIRED','PREPARATION_REQUIRED'] for r in readiness['gaps'])
    checksums=root/'SHA256SUMS'
    assert checksums.is_file(),'SHA256SUMS must be finalized after the PDF is built'
    checked=0
    for line in checksums.read_text().splitlines():
        expected_sha,name=line.split('  ',1);p=(root/name).resolve()
        assert p.is_relative_to(root) and sha(p)==expected_sha,name
        checked+=1
    from pypdf import PdfReader
    reader=PdfReader(root/'01_작업지시서_v2.pdf');pages=len(reader.pages)
    assert pages==8,f'Expected eight reviewed pages, got {pages}'
    content='\n'.join(page.extract_text() or '' for page in reader.pages)
    for term in ['base_link','18,600','39','2.0','5 m/s','G1']:
        assert term in content,term
    changed=[];source_count=0
    if args.check_live_sources:
        sim=(root/'../..').resolve()
        sources=json.loads((root/'06_source_manifest.json').read_text())['sources']
        for item in sources:
            p=(sim/item['path_from_simulation_root']).resolve()
            assert p.is_relative_to(sim)
            if not p.is_file() or sha(p)!=item['sha256']:changed.append(item['path_from_simulation_root'])
            source_count+=1
    result={'status':'PACKAGE_STATIC_PASS' if not changed else 'LIVE_SOURCES_CHANGED_REVIEW_REQUIRED',
            'document_version':'2.0','package_files_checked':checked,'pdf_pages':pages,
            'run_slots':39,'primary_result_slots':18600,'manuscript_subset_slots':3720,
            'source_files_checked':source_count,'changed_live_sources':changed,
            'runtime_ready':False,'flight_executed':False,'new_calibration_executed':False,
            'scope':'document and source inspection only; next-session implementation and live verification remain required'}
    if args.record:(root/'package_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(bool(changed))


if __name__=='__main__':main()
