"""Replace replay video paths in derivatives with package-relative references."""
from package import *
for m in sorted((REPO/'.local/workstation_data/recordings/수정_Reverse_false').glob('*/repair_manifest.json')):
 dest=m.parent;manifest=json.loads(m.read_text());p=dest/'raw'/f'{dest.name}_measurements.jsonl'
 values=list(rows(p));changes=0
 for row in values:
  for side in ['left','right']:
   key=side+'_video_path';old=row.get(key)
   if old:
    rel=Path('media')/Path(old).name
    assert (dest/rel).is_file(),rel
    if old!=str(rel):row[key]=str(rel);changes+=1
 if changes:write(p,values)
 manifest['media_path_repair']={'fields':['left_video_path','right_video_path'],'contract':'relative to package root; original path provenance retained in source raw','updated_values':changes}
 m.write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
 print(dest.name,changes,flush=True)
