"""Reconcile all denormalized projections and validate durable mirrors."""
from package import *

def finalize(dest):
 prefix=dest.name;raw=dest/'raw';manifest=json.loads((dest/'repair_manifest.json').read_text())
 source=(dest/manifest['source_relative_to_package']).resolve()
 bundles={b.pair_id:b for b in (MethodEvaluationBundle.from_mapping(r) for r in rows(raw/f'{prefix}_method_evaluations.jsonl'))}
 for name in ['measurements','measurement_journal']:
  p=raw/f'{prefix}_{name}.jsonl'; values=list(rows(p))
  for row in values:
   if name=='measurements':
    b=bundles.get(row.get('method_evaluation_pair_id',row.get('pair_id')))
    if b and ('m_yaw90_status' in row or row.get('measurement_yaw_fields_source')==METHOD):
     row.update(PROJ._bundle_flat_fields(b));row['measurement_yaw_reverse']='false'
    if b and 'method_evaluation_bundle_sha256' in row:row['method_evaluation_bundle_sha256']=b.canonical_sha256()
   elif row.get('kind')=='pair':
    payload=row['payload'];b=bundles[payload['snapshot_payload']['pair_id']]
    for o in b.outcomes:
     if o.method_id!=METHOD:continue
     e=payload['method_evidence'][METHOD]
     e['component_sources']=dict(o.attempt_payload['measurement_component_sources'])
     e['geometry_sha256']=o.geometry_sha256;e['source_identity_sha256']=o.geometry_sha256
  write(p,values)
 # Validate each CSV envelope exactly matches its JSONL, including unchanged raw.
 csv.field_size_limit(64*1024*1024);mirrors=0
 for p in raw.rglob('*.jsonl'):
  cp=p.with_suffix('.csv')
  if not cp.exists():continue
  with cp.open(newline='') as f:
   cr=list(csv.DictReader(f))
  jr=list(rows(p));assert len(cr)==len(jr),(p,'row count')
  assert all(json.loads(c['record_json'])==j for c,j in zip(cr,jr)),p
  mirrors+=1
 total=0
 for row in rows(raw/f'{prefix}_measurements.jsonl'):
  assert row.get('measurement_yaw_reverse') not in [True,'true'],row.get('_record_index')
  if 'm_yaw90_status' in row:
   b=bundles[row['method_evaluation_pair_id']]
   expected=PROJ._bundle_flat_fields(b)
   assert all(row.get(k)==v for k,v in expected.items()),'projection'
 for row in rows(raw/f'{prefix}_measurement_journal.jsonl'):
  if row.get('kind')=='outcome':
   o=row['payload'];b=bundles[o['pair_id']]
   match=next(v for v in b.outcomes if v.method_id==o['method_id'])
   assert MethodEvaluationOutcome.from_mapping(o).canonical_sha256()==match.canonical_sha256()
   if o['method_id']==METHOD:
    assert o['recorded_geometry']==json.loads(json.dumps(derive_method_result(o)))
    total+=1
 # Assert primary RTK outcome and every primary measurement field stayed unchanged.
 old_bundles={r['pair_id']:MethodEvaluationBundle.from_mapping(r) for r in rows(source/'raw'/f'{prefix}_method_evaluations.jsonl')}
 for key,b in bundles.items():
  for old,new in zip(old_bundles[key].outcomes,b.outcomes):
   if old.method_id!=METHOD:assert old.to_record()==new.to_record()
 for old,new in zip(rows(source/'raw'/f'{prefix}_measurements.jsonl'),rows(raw/f'{prefix}_measurements.jsonl')):
  for key,value in old.items():
   if key.startswith(('m_yaw90_','measurement_yaw_')) or key=='method_evaluation_bundle_sha256':continue
   assert new.get(key)==value,(prefix,key)
 assert total==manifest['affected_outcomes']
 assert all(digest(source/k)==v for k,v in manifest['original_raw_sha256'].items())
 manifest['raw_verification']={'affected_outcomes':total,'csv_jsonl_mirrors':mirrors,'original_hashes_unchanged':True,'primary_rtk_unchanged':True,'canonical_hashes':'PASS','projections':'PASS'}
 manifest['status']='RAW_VERIFIED_WORKBOOK_PENDING'
 (dest/'repair_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
 print(prefix,'RAW_VERIFIED',total,flush=True)

if __name__=='__main__':
 for m in sorted((REPO/'.local/workstation_data/recordings/수정_Reverse_false').glob('*/repair_manifest.json')):
  if json.loads(m.read_text()).get('status')=='RAW_COMPLETE_WORKBOOK_PENDING':finalize(m.parent)
