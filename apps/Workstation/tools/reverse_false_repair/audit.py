"""Final completion gate: reread durable packages, not in-memory intentions."""
from package import *
import collections

def main():
 root=REPO/'.local/workstation_data/recordings/수정_Reverse_false'
 manifests=sorted(root.glob('*/repair_manifest.json'));assert len(manifests)==17
 summaries=[];negative=[]
 csv.field_size_limit(64*1024*1024)
 for mp in manifests:
  dest=mp.parent;prefix=dest.name;m=json.loads(mp.read_text())
  source=(dest/m['source_relative_to_package']).resolve();raw=dest/'raw'
  w=json.loads((dest/'workbook_verification.json').read_text());assert w['status']=='PASS'
  assert w['journal_sha256']==digest(raw/f'{prefix}_measurement_journal.jsonl')
  assert w['workbook_sha256']==digest(dest/f'{prefix}_measurement.xlsx')
  assert w['affected_yaw90']==m['affected_outcomes']
  assert w['outcomes']==w['decimal_reproduced']==w['exact_reproduced']==w['exact_bit_equal']==2*m['affected_outcomes']
  assert all(digest(source/k)==v for k,v in m['original_raw_sha256'].items())
  bundles={b.pair_id:b for b in (MethodEvaluationBundle.from_mapping(v) for v in rows(raw/f'{prefix}_method_evaluations.jsonl'))}
  assert len(bundles)==m['affected_outcomes']
  mirror_count=0
  for p in raw.rglob('*.jsonl'):
   cp=p.with_suffix('.csv')
   if cp.exists():
    with cp.open(newline='') as f:cs=list(csv.DictReader(f))
    js=list(rows(p));assert len(js)==len(cs)
    assert all(json.loads(c['record_json'])==j for c,j in zip(cs,js)),p.name
    mirror_count+=1
  for r in rows(raw/f'{prefix}_method_results.jsonl'):
   b=bundles[r['pair_id']];o=next(o for o in b.outcomes if o.method_id==r['method_id'])
   expected=PROJ._method_result_row(b,o)
   assert all(r.get(k)==v for k,v in expected.items()),'thin result'
  projected=0
  for r in rows(raw/f'{prefix}_measurements.jsonl'):
   assert r.get('measurement_yaw_reverse') not in (True,'true')
   if 'm_yaw90_status' in r:
    expected=PROJ._bundle_flat_fields(bundles[r['method_evaluation_pair_id']])
    assert all(r.get(k)==v for k,v in expected.items()),'flat result'
    projected+=1
   for side in ['left','right']:
    name=r.get(side+'_video_path')
    if name:assert not Path(name).is_absolute() and (dest/name).is_file()
  for b in bundles.values():
   for o in b.outcomes:
    if o.method_id!=METHOD:continue
    a=MeasurementAttempt.from_canonical_payload(o.attempt_payload)
    assert not a.measurement_yaw_reverse and a.measurement_yaw_selection_mode=='auto'
    assert a.canonical_sha256()==o.attempt_sha256
    d=derive_method_result(o.to_record())
    if d['left_depth_m']<0 or d['right_depth_m']<0:
     negative.append({'session':prefix,'pair_sequence':o.pair_sequence,'left_depth_m':d['left_depth_m'],'right_depth_m':d['right_depth_m'],'warnings':list(o.warnings)})
  m['status']='COMPLETE';m['final_raw_csv_mirrors']=mirror_count
  m['output_sha256']={str(p.relative_to(dest)):digest(p) for p in dest.rglob('*') if p.is_file() and p.name!='repair_manifest.json'}
  mp.write_text(json.dumps(m,ensure_ascii=False,indent=2))
  summaries.append({'session':prefix,'yaw90_corrected':m['affected_outcomes'],'workbook_reproduced':w['outcomes'],'flat_projection_rows':projected,'csv_jsonl_mirrors':mirror_count})
  print(prefix,'FINAL_PASS',flush=True)
 assert sum(s['yaw90_corrected'] for s in summaries)==3228
 explain=root/'20261103_142928_675860414+0900'/'explain_verification.json'
 assert json.loads(explain.read_text())['state']=='PASS'
 summary={'status':'PASS','session_count':17,'corrected_yaw90_outcomes':3228,'all_workbook_outcomes':sum(s['workbook_reproduced'] for s in summaries),'original_raw_preserved':True,'sessions':summaries,'remaining_negative_depth':negative,'scope':'Offline Reverse=false recalculation; sensor and detection quality is not newly validated','portability':'relative media paths PASS; scoped source path scanner PASS; repository-wide Git-based check unavailable because pre-existing worktree metadata is missing'}
 (root/'검증결과.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
 text='Baseline Yaw90 Reverse=false 수정본\n\n17개 세션, 3,228개 Yaw90 결과를 저장된 입력으로 재계산했습니다.\n각 세션의 raw JSONL/CSV와 measurement.xlsx가 서로 일치합니다. 원본 세션은 보존했습니다.\nExplain 파일은 14:29:28 세션에 있으며 FALSE 기본값과 612항목을 재검증했습니다.\n\n사용: 이 폴더 안 세션별 Excel을 여세요. 영상/프레임은 원본을 상대 경로로 참조하므로 recordings 전체를 함께 옮기세요.\n수정본만 따로 복사하면 원본 영상 연결은 끊어집니다.\n\n좌표: 기준선 NED[m], 자세 FRD→NED[wxyz], 광학 RDF, 결과 기준선 중심 FRD[m].\n기존 센서/동기화 경고는 유지했으며 정확도 검증을 통과했다는 뜻은 아닙니다.\n15:44:49 세션 pair 70은 Reverse=false에서도 음의 깊이가 남습니다. 오래된 자세/GPS 및 4.31초 GNSS 시차 경고가 있습니다.\n\n수정 방법/실행 코드: 저장소 apps/Workstation/tools/reverse_false_repair/verification.md 참조.\n검증 상세: 검증결과.json 및 각 세션의 repair_manifest.json, workbook_verification.json.\n'
 (root/'수정내용.txt').write_text(text)
 print('ALL_COMPLETE',summary['all_workbook_outcomes'],flush=True)

if __name__=='__main__':main()
