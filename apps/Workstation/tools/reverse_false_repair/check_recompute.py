from pathlib import Path
import json,collections,math
from recompute import repair_outcome, METHOD, REPO, APP
root=REPO/'.local/workstation_data/recordings'; report=[]
for p in sorted(root.rglob('*_measurement_journal.jsonl')):
 if '수정_Reverse_false' in p.parts: continue
 n=0; statuses=collections.Counter()
 for line in p.open():
  row=json.loads(line)
  if row.get('kind')!='outcome' or row['payload'].get('method_id')!=METHOD:continue
  old=row['payload']; new=repair_outcome(old); a=new['attempt_payload']
  assert a.get('measurement_yaw_reverse',False) is False
  assert a['measurement_yaw_selection_mode']=='auto'
  north,east,_=a['baseline']['ned_right_from_left_m']
  expected=(math.degrees(math.atan2(east,north))-90)%360
  assert abs(a['measurement_yaw_selected_deg']-expected)<1e-8
  assert abs((a['measurement_yaw_selected_deg']-old['attempt_payload']['measurement_yaw_selected_deg'])%360-180)<1e-8
  n+=1;statuses[new['status']]+=1
 report.append({'session':p.parent.parent.name,'outcomes':n,'statuses':dict(statuses)})
 print(report[-1],flush=True)
Path(__file__).with_name('recompute_check.json').write_text(json.dumps(report,indent=2))
assert len(report)==17 and sum(r['outcomes'] for r in report)==3228
print('PASS 17 sessions / 3228 outcomes')
