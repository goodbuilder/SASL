"""Check document contracts/hashes only. Never import flight or simulation code."""
import argparse
import ast
import hashlib
import json
import math
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def workbook_cells(path):
    ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(path) as z:
        strings=[''.join(n.itertext()) for n in ET.fromstring(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in z.namelist() else []
        sheets=[s.attrib['name'] for s in ET.fromstring(z.read('xl/workbook.xml')).find('m:sheets',ns)]
        result={}
        for i,sheet in enumerate(sheets,1):
            result[sheet]={}
            for c in ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')).findall('.//m:c',ns):
                value=c.find('m:v',ns);inline=c.find('m:is',ns)
                text=value.text if value is not None else ''.join(inline.itertext()) if inline is not None else ''
                if c.get('t')=='s': text=strings[int(text)]
                result[sheet][c.get('r')]=(text,c.get('t'))
    return sheets,result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-live-sources',action='store_true')
    parser.add_argument('--seal',action='store_true',help='write checksums for this generated package')
    parser.add_argument('--record',action='store_true')
    args=parser.parse_args()
    root=Path(__file__).resolve().parent; sim=root.parent.parent
    spec=json.loads((root/'03_experiment_spec_v2_1.json').read_text())
    readiness=json.loads((root/'05_execution_readiness.json').read_text())
    manifest=json.loads((root/'04_run_manifest.json').read_text(encoding='utf-8-sig'));rows=manifest['runs']
    expected={f'G0-{p}-R{r:02}' for p in ['P0','P1','P2','P3','P4','V0'] for r in range(1,6)}
    expected|={f'G1-{p}-R{r:02}' for p in ['P0','P4','V0'] for r in range(1,4)}
    assert manifest['total']==len(rows)==39 and {r['run_id'] for r in rows}==expected
    assert [r['sequence'] for r in rows]==list(range(1,40))
    assert len({r['seed_requested'] for r in rows})==39
    assert all(r['status']=='PLANNED' for r in rows)
    assert (root/'04_run_manifest.json').read_bytes()==(sim/'작업지시서/stereo_calibration_39run_package_v2/04_run_manifest.json').read_bytes()
    assert sum(r['role']=='calibration' for r in rows)==31 and sum(r['role']=='final_evaluation' for r in rows)==8
    assert spec['flights']['pilot_order']==['G0-P0-R01','G0-P4-R01','G0-V0-R01','G1-P4-R01']
    assert spec['collection_contract']=={'contract_id':'raw_stereo_collection','schema_version':'1.0','pipeline_mode':'raw_only','px4_scope':'all_three','required_descent_limit_mps':2.0}
    assert spec['motion']['cruise_speed_3d_mps']==5 and spec['motion']['requested_MPC_Z_VEL_MAX_DN_mps']==2
    assert math.isclose(spec['motion']['straight_nominal_science_down_component_mps'],5*math.sin(math.radians(20)),abs_tol=1e-12)
    assert not any(spec['analysis'].values())
    assert spec['collection_qc']['ready_status']=='RAW_DATA_READY'
    assert spec['parameter_snapshots']['descent_limit_gate_role']=='target'
    assert spec['parameter_snapshots']['scope']=='all_three'
    assert readiness['runtime_ready'] is False and readiness['campaign_actual_status']=='UNVERIFIED'
    assert readiness['collected_run_count'] is None and readiness['authoring_session_flight_execution'] is False
    workbook=sim/spec['workbook_path_from_simulation_root']
    assert sha(workbook)==spec['workbook_sha256']
    sheets,cells=workbook_cells(workbook)
    assert len(sheets)==13 and sheets[-1]=='CollectionContract'
    assert cells['Campaign']['A2'][0]=='sweep_manifest_v3'
    assert cells['Campaign']['B2'][0]=='paper1_raw39_v2_1' and cells['Campaign']['C2'][0]=='1'
    assert [cells['CollectionContract'][k][0] for k in ['A2','B2','C2','D2']]==['raw_stereo_collection','1.0','raw_only','all_three']
    assert cells['CollectionContract']['B2'][1] in ['s','inlineStr','str']
    assert float(cells['CollectionContract']['E2'][0])==2
    artifact_cells=cells['ArtifactContract']
    artifact_rows={}
    for row in range(2,1+max(int(''.join(filter(str.isdigit,k))) for k in artifact_cells)):
        if f'A{row}' not in artifact_cells: continue
        fields=[artifact_cells.get(f'{col}{row}',('',None))[0] for col in 'ABCDEFGH']
        artifact_rows[fields[1]]=fields
    qc_tree=ast.parse((sim/'campaigns/stereo_v1_1/collection_qc.py').read_text())
    qc_required=next(ast.literal_eval(node.value) for node in qc_tree.body if isinstance(node,ast.Assign)
                     and any(isinstance(t,ast.Name) and t.id=='REQUIRED_FILES' for t in node.targets))
    for name in qc_required:
        assert name in artifact_rows and float(artifact_rows[name][4])==1 and artifact_rows[name][6]=='collection_qc',name
    for name in ['observations_left.jsonl','observations_right.jsonl','paired_observations.jsonl',
                 'analysis_versions/<analysis_id>/analysis_freeze.json','요약_결과/summary_data.json','요약_결과/전체_실험_요약.xlsx']:
        assert float(artifact_rows[name][4])==0 and artifact_rows[name][6]=='deferred_analysis',name
    for name in ['dataset_manifest.json','qc_report.json']:
        assert float(artifact_rows[name][4])==1 and artifact_rows[name][6]=='collection_qc_output',name
    from pypdf import PdfReader
    pdf=PdfReader(root/'01_작업지시서_v2_1.pdf')
    assert len(pdf.pages)==6,f'Expected six reviewed pages, got {len(pdf.pages)}'
    text='\n'.join(p.extract_text() or '' for p in pdf.pages)
    for term in ['raw_only','all_three','2.0','39','base_link','RAW_DATA_READY','PX4_DIR']:
        assert term in text,term
    excluded={'SHA256SUMS','package_validation.json'}
    files=sorted(p for p in root.rglob('*') if p.is_file() and p.name not in excluded and '__pycache__' not in p.parts)
    if args.seal:
        (root/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.relative_to(root).as_posix()}\n' for p in files))
    checksums=root/'SHA256SUMS'; assert checksums.is_file(),'Seal only after PDF QA'
    checked=0
    for line in checksums.read_text().splitlines():
        digest,name=line.split('  ',1);p=(root/name).resolve()
        assert p.is_relative_to(root) and sha(p)==digest,name
        checked+=1
    assert checked==len(files)
    changed=[];source_count=0
    if args.check_live_sources:
        for item in json.loads((root/'06_source_manifest.json').read_text())['sources']:
            p=(sim/item['path_from_simulation_root']).resolve();assert p.is_relative_to(sim)
            if not p.is_file() or sha(p)!=item['sha256']:changed.append(item['path_from_simulation_root'])
            source_count+=1
    result={'status':'PACKAGE_STATIC_PASS' if not changed else 'LIVE_SOURCES_CHANGED_REVIEW_REQUIRED',
            'document_version':'2.1','package_files_checked':checked,'pdf_pages':len(pdf.pages),'planned_run_slots':39,
            'source_files_checked':source_count,'changed_live_sources':changed,'runtime_ready':False,
            'campaign_actual_status':'UNVERIFIED','collected_run_count':None,'authoring_session_flight_execution':False,
            'analysis_executed':False,'scope':'static document/workbook inspection; no SITL/preflight/flight/readback verification'}
    if args.record:(root/'package_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(bool(changed))

if __name__=='__main__':main()
