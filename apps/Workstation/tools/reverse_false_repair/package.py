"""Build portable derivative raw packages; original sessions are read-only."""
from recompute import *
import argparse, csv, hashlib, json, shutil, os
from Workstation.workstation_core.method_evaluation import MethodEvaluationBundle
from Workstation.measurement.projection import ResultProjectionService
from Workstation.workstation_core.measurement_data_store import MeasurementDataStore, CSV_FIELDNAMES

PROJ=object.__new__(ResultProjectionService)

def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def rows(p):
 with p.open() as f:
  for line in f:yield json.loads(line)

def write(p,values):
 with p.open('w') as j,p.with_suffix('.csv').open('w',newline='') as c:
  w=csv.DictWriter(c,fieldnames=CSV_FIELDNAMES,lineterminator='\n');w.writeheader()
  for v in values:
   data=json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n'
   j.write(data);w.writerow(MeasurementDataStore._csv_row_from_payload(data.encode()))

def package(source,destination):
 prefix=source.name; dest=destination/prefix
 if dest.exists():raise FileExistsError(dest)
 dest.mkdir(parents=True);(dest/'raw').mkdir()
 src=source/'raw'; raw=dest/'raw'
 source_hashes={str(p.relative_to(source)):digest(p) for p in src.rglob('*') if p.is_file()}
 bundles={};outcomes={};count=0
 ep=src/f'{prefix}_method_evaluations.jsonl'
 rewritten=[]
 for row in rows(ep):
  b=MethodEvaluationBundle.from_mapping(row)
  new_outcomes=[]
  for o in b.outcomes:
   changed=repair_outcome(o.to_record())
   new=MethodEvaluationOutcome.from_mapping(changed)
   new_outcomes.append(new)
   outcomes[(o.pair_id,o.method_id)]=changed
   count+=o.method_id==METHOD
  nb=replace(b,outcomes=tuple(new_outcomes));bundles[b.pair_id]=nb
  updated=dict(row);updated.update(nb.to_record());rewritten.append(updated)
 write(raw/ep.name,rewritten)
 for name in ['measurement_journal','method_results','measurements']:
  p=src/f'{prefix}_{name}.jsonl'
  def transform():
   for row in rows(p):
    if name=='measurement_journal' and row.get('kind')=='outcome':
     old=row['payload'];new=outcomes[(old['pair_id'],old['method_id'])]
     if old['method_id']==METHOD:
      row['payload']=dict(old,**new)
      row['payload']['recorded_geometry']=derive_method_result(new)
    elif name=='method_results':
     b=bundles[row['pair_id']];o=next(o for o in b.outcomes if o.method_id==row['method_id'])
     row.update(PROJ._method_result_row(b,o))
    elif name=='measurements':
     b=bundles.get(row.get('method_evaluation_pair_id',row.get('pair_id')))
     # Only rows with method comparison fields carry the Yaw90 projection.
     if b and ('m_yaw90_status' in row or row.get('measurement_yaw_fields_source')==METHOD):
      projected=PROJ._bundle_flat_fields(b)
      projected['measurement_yaw_reverse']='false'
      row.update(projected)
     if b and 'method_evaluation_bundle_sha256' in row:
      row['method_evaluation_bundle_sha256']=b.canonical_sha256()
    yield row
  write(raw/p.name,transform())
 changed={f'{prefix}_{n}{ext}' for n in ['method_evaluations','measurement_journal','method_results','measurements'] for ext in ['.jsonl','.csv']}
 for p in src.rglob('*'):
  if p.is_file() and str(p.relative_to(src)) not in changed:
   target=raw/p.relative_to(src);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
 for name in ['frames','media']:
  if (source/name).exists():(dest/name).symlink_to(os.path.relpath(source/name,dest),target_is_directory=True)
 manifest={'method':'Baseline Yaw90 Auto / Reverse=false offline replay','source_relative_to_package':os.path.relpath(source,dest),
  'affected_outcomes':count,'original_raw_sha256':source_hashes,'inputs':'captured inputs only; no ground truth',
  'time_contract':'original capture/worker timestamps retained as historical provenance; this is an offline derivative',
  'media_contract':'relative links to immutable source under the same recordings data root',
  'status':'RAW_COMPLETE_WORKBOOK_PENDING'}
 (dest/'repair_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
 assert all(digest(source/k)==v for k,v in source_hashes.items())
 print(prefix,count,'RAW_COMPLETE',flush=True)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path);args=parser.parse_args()
 root=REPO/'.local/workstation_data/recordings';destination=root/'수정_Reverse_false'
 sources=[args.source] if args.source else sorted(p.parent.parent for p in root.rglob('*_measurement_journal.jsonl') if destination not in p.parents)
 for source in sources:package(source,destination)
