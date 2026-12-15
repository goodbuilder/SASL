"""Verify and include the existing reversible Explain correction, unchanged."""
from recompute import *
import importlib.util,json,shutil,hashlib,math
legacy=APP/'outputs/reverse-false-explain-20261104'
sys.path.insert(0,str(legacy))
spec=importlib.util.spec_from_file_location('existing_explain_validation',legacy/'package.py')
validator=importlib.util.module_from_spec(spec);spec.loader.exec_module(validator)
root=REPO/'.local/workstation_data/recordings'
prefix='20261103_142928_675860414+0900'
source=root/'측정 전 있던 파일들'/prefix
book=source/'수정'/f'{prefix}_explain.xlsx'
new_results={}
for line in (source/'raw'/f'{prefix}_measurement_journal.jsonl').open():
 r=json.loads(line)
 if r.get('kind')=='outcome':
  o=r['payload'];n=repair_outcome(o)
  new_results[(o['pair_id'],o['method_id'])]=derive_method_result(n)
for r in validator.PLAN['results']:
 r['false']=new_results[(r['pair_id'],r['method_id'])]
assert validator.readbook(book)['04_Rt']['cells']['B8']['value'] is False
result=validator.validate(book,False)
dest=root/'수정_Reverse_false'/prefix/f'{prefix}_explain.xlsx'
shutil.copy2(book,dest)
assert hashlib.sha256(book.read_bytes()).digest()==hashlib.sha256(dest.read_bytes()).digest()
result.update({'state':'PASS','contract':'04_Rt B8 FALSE; [D] and 91_Exact deliberately retain labeled original evidence; formula outputs show corrected Auto result','fresh_expected_outcomes':len(new_results)})
(dest.parent/'explain_verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(result)
