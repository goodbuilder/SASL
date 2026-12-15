"""Validate v2.2 document/workbook contracts and hashes; never import flight code."""
import argparse
import ast
import hashlib
import json
import math
import zipfile
from decimal import Decimal, InvalidOperation
from pathlib import Path
from xml.etree import ElementTree as ET

CONTRACT={'contract_id':'raw_stereo_collection','schema_version':'1.1','pipeline_mode':'raw_only','px4_scope':'all_three','required_descent_limit_mps':2.0}
RUNTIME_FILES=('runtime_request.json','runtime_evidence.json','runtime_admission.json')
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def workbook_cells(path):
    result={};features={}
    def canonical(element):
        return (element.tag,tuple(sorted(element.attrib.items())),(element.text or '').strip(),tuple(canonical(child) for child in element))
    with zipfile.ZipFile(path) as z:
        strings=[''.join(n.itertext()) for n in ET.fromstring(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in z.namelist() else []
        workbook=ET.fromstring(z.read('xl/workbook.xml'))
        sheets=[s.attrib['name'] for s in workbook.find('m:sheets',NS)]
        features['_defined_names']=[canonical(node) for node in workbook.findall('m:definedNames',NS)]
        for i,name in enumerate(sheets,1):
            root=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'));result[name]={}
            for c in root.findall('.//m:sheetData/m:row/m:c',NS):
                value=c.find('m:v',NS);inline=c.find('m:is',NS);formula=c.find('m:f',NS)
                text=value.text if value is not None else ''.join(inline.itertext()) if inline is not None else ''
                if c.get('t')=='s':text=strings[int(text)]
                if text in (None,'') and formula is None:continue
                is_text=c.get('t') in ('s','str','inlineStr')
                normalized=text
                if not is_text and text not in (None,''):
                    try:normalized=str(Decimal(text).normalize())
                    except InvalidOperation:pass
                result[name][c.get('r')]=(normalized,'text' if is_text else c.get('t'),formula.text if formula is not None else None)
            features[name]={tag:[canonical(node) for node in root.findall(f'.//m:{tag}',NS)]
                            for tag in ('dataValidation','conditionalFormatting','autoFilter','tablePart','mergeCell','pane')}
        features['_tables']={name:canonical(ET.fromstring(z.read(name))) for name in z.namelist() if name.startswith('xl/tables/') and name.endswith('.xml')}
    return sheets,result,features

def validate_preservation(original,new):
    old_names,old,old_features=workbook_cells(original);names,cells,features=workbook_cells(new)
    assert names==old_names,'Sheet names/order changed'
    allowed={'Campaign','Guide','ArtifactContract','CollectionContract'}
    changed=[name for name in names if old[name]!=cells[name]]
    assert set(changed)<=allowed,changed
    assert old_features==features,'Native feature definitions changed'
    for cell in set(old['Campaign'])|set(cells['Campaign']):
        if cell not in ('B2','E2'):assert old['Campaign'].get(cell)==cells['Campaign'].get(cell),cell
    for cell in set(old['CollectionContract'])|set(cells['CollectionContract']):
        if cell!='B2':assert old['CollectionContract'].get(cell)==cells['CollectionContract'].get(cell),cell
    assert len(names)==13 and names[-1]=='CollectionContract'
    return {'status':'PASS','changed_sheets':changed,'unchanged_scientific_sheets':[n for n in names if n not in allowed],
            'native_features_preserved':True,'native_feature_check':'canonical XML definitions, ranges, formulas and counts; workbook defined names',
            'original_sha256':sha(original),'new_sha256':sha(new)},cells

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--simulation-root',type=Path)
    ap.add_argument('--source-overlay',type=Path,help='authoring-only staged source directory')
    ap.add_argument('--check-live-sources',action='store_true')
    ap.add_argument('--seal',action='store_true')
    ap.add_argument('--record',action='store_true')
    args=ap.parse_args();root=Path(__file__).resolve().parent
    sim=(args.simulation_root or root.parent.parent).resolve()
    def source(name):
        if Path(name).is_absolute() or '..' in Path(name).parts:raise ValueError('Source path must be relative')
        staged=args.source_overlay/name if args.source_overlay else None
        return staged if staged is not None and staged.is_file() else sim/name
    spec=json.loads((root/'03_experiment_spec_v2_2.json').read_text())
    readiness=json.loads((root/'05_execution_readiness.json').read_text())
    manifest=json.loads((root/'04_run_manifest.json').read_text(encoding='utf-8-sig'));rows=manifest['runs']
    expected={f'G0-{p}-R{r:02}' for p in ['P0','P1','P2','P3','P4','V0'] for r in range(1,6)}
    expected|={f'G1-{p}-R{r:02}' for p in ['P0','P4','V0'] for r in range(1,4)}
    assert manifest['total']==len(rows)==39 and {r['run_id'] for r in rows}==expected
    assert [r['sequence'] for r in rows]==list(range(1,40)) and len({r['seed_requested'] for r in rows})==39
    assert all(r['status']=='PLANNED' for r in rows)
    assert sum(r['role']=='calibration' for r in rows)==31 and sum(r['role']=='final_evaluation' for r in rows)==8
    assert (root/'04_run_manifest.json').read_bytes()==(sim/'작업지시서/stereo_calibration_39run_package_v2_1/04_run_manifest.json').read_bytes()
    assert spec['document_version']=='2.2' and spec['collection_contract']==CONTRACT
    assert spec['flights']['pilot_order']==['G0-P0-R01','G0-P4-R01','G0-V0-R01','G1-P4-R01']
    assert spec['motion']['cruise_speed_3d_mps']==5 and spec['motion']['requested_MPC_Z_VEL_MAX_DN_mps']==2
    assert math.isclose(spec['motion']['straight_nominal_science_down_component_mps'],5*math.sin(math.radians(20)),abs_tol=1e-12)
    assert not any(spec['analysis'].values())
    assert spec['camera']['required_trace_scope'].startswith('deferred_analysis;')
    assert spec['runtime_evidence']['required_files']==list(RUNTIME_FILES)
    assert spec['manual_recovery']['automatic_recovery'] is False and spec['manual_recovery']['status_promotion'] is False
    assert readiness['runtime_ready'] is False and readiness['campaign_actual_status']=='UNVERIFIED'
    assert readiness['collected_run_count'] is None and readiness['authoring_session_flight_execution'] is False
    workbook=source(spec['workbook_path_from_simulation_root']);assert sha(workbook)==spec['workbook_sha256']
    preservation,cells=validate_preservation(sim/'config/campaign/raw39_v2_1/collection_manifest_v3.xlsx',workbook)
    assert cells['Campaign']['A2'][0]=='sweep_manifest_v3'
    assert cells['Campaign']['B2'][0]=='paper1_raw39_v2_2' and cells['Campaign']['C2'][0]=='1'
    assert [cells['CollectionContract'][k][0] for k in ['A2','B2','C2','D2']]==['raw_stereo_collection','1.1','raw_only','all_three']
    assert cells['CollectionContract']['B2'][1]=='text' and float(cells['CollectionContract']['E2'][0])==2
    artifact_cells=cells['ArtifactContract'];artifact_rows={}
    for row in range(2,1+max(int(''.join(filter(str.isdigit,k))) for k in artifact_cells)):
        if f'A{row}' not in artifact_cells:continue
        fields=[artifact_cells.get(f'{col}{row}',('',None,None))[0] for col in 'ABCDEFGH'];artifact_rows[fields[1]]=fields
    tree=ast.parse(source('campaigns/stereo_v1_1/collection_qc.py').read_text())
    assignments={target.id:node.value for node in tree.body if isinstance(node,ast.Assign) for target in node.targets if isinstance(target,ast.Name)}
    required=ast.literal_eval(assignments['REQUIRED_FILES'])+ast.literal_eval(assignments['RUNTIME_REQUIRED_FILES'])
    assert tuple(ast.literal_eval(assignments['RUNTIME_REQUIRED_FILES']))==RUNTIME_FILES
    runtime_tree=ast.parse(source('campaigns/stereo_v1_1/runtime_evidence.py').read_text())
    runtime_constants={target.id:ast.literal_eval(node.value) for node in runtime_tree.body if isinstance(node,ast.Assign)
                       for target in node.targets if isinstance(target,ast.Name) and target.id in ('SCHEMAS','IDENTITY_FIELDS')}
    assert spec['runtime_evidence']['schemas']==runtime_constants['SCHEMAS']
    assert spec['runtime_evidence']['identities']==list(runtime_constants['IDENTITY_FIELDS'])
    for kind,filename in zip(('request','evidence','admission'),RUNTIME_FILES):
        assert artifact_rows[filename][3]==runtime_constants['SCHEMAS'][kind]
    for name in (*required,'runtime_assets/**/*'):
        assert name in artifact_rows and float(artifact_rows[name][4])==1 and artifact_rows[name][6]=='collection_qc',name
    for name in ['observations_left.jsonl','observations_right.jsonl','paired_observations.jsonl','analysis_versions/<analysis_id>/analysis_freeze.json','요약_결과/summary_data.json','요약_결과/전체_실험_요약.xlsx']:
        assert float(artifact_rows[name][4])==0 and artifact_rows[name][6]=='deferred_analysis',name
    for name in ['dataset_manifest.json','qc_report.json']:
        assert float(artifact_rows[name][4])==1 and artifact_rows[name][6]=='collection_qc_output',name
    for name in ('10_후속_분석_요구사항.txt','11_논문_작성_요구사항.txt'):
        assert '수집 완료 gate가 아님' in (root/name).read_text()
    from pypdf import PdfReader
    pdf=PdfReader(root/'01_작업지시서_v2_2.pdf');doc=json.loads((root/'09_document_source.json').read_text())
    assert len(pdf.pages)==len(doc['pages']),'Every explicit source page must render to exactly one reviewed page'
    text='\n'.join(p.extract_text() or '' for p in pdf.pages)
    for term in ['raw_only','all_three','2.0','39','base_link','RAW_DATA_READY','PX4_DIR','runtime_request.json','runtime_evidence.json','runtime_admission.json','1.1']:
        assert term in text,term
    excluded={'SHA256SUMS','package_validation.json'}
    files=sorted(p for p in root.rglob('*') if p.is_file() and p.name not in excluded and '__pycache__' not in p.parts)
    if args.seal:(root/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.relative_to(root).as_posix()}\n' for p in files))
    listed=set()
    for line in (root/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split('  ',1);path=(root/name).resolve()
        assert path.is_relative_to(root) and name not in listed and sha(path)==digest,name
        listed.add(name)
    assert listed=={p.relative_to(root).as_posix() for p in files}
    sources=json.loads((root/'06_source_manifest.json').read_text());assert not sources['missing_sources']
    changed=[]
    if args.check_live_sources:
        for item in sources['sources']:
            path=source(item['path_from_simulation_root'])
            if not path.is_file() or sha(path)!=item['sha256']:changed.append(item['path_from_simulation_root'])
    result={'status':'PACKAGE_STATIC_PASS' if not changed else 'LIVE_SOURCES_CHANGED_REVIEW_REQUIRED','document_version':'2.2',
            'package_files_checked':len(files),'pdf_pages':len(pdf.pages),'planned_run_slots':39,
            'source_files_checked':len(sources['sources']) if args.check_live_sources else 0,'changed_live_sources':changed,
            'workbook_preservation':preservation,'runtime_ready':False,'campaign_actual_status':'UNVERIFIED',
            'collected_run_count':None,'authoring_session_flight_execution':False,'analysis_executed':False,
            'source_mode':'staged_authoring_overlay' if args.source_overlay else 'published_sources',
            'scope':'static package/workbook/source validation; no SITL/preflight/flight/readback qualification'}
    if args.record:(root/'package_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(bool(changed))

if __name__=='__main__':main()
