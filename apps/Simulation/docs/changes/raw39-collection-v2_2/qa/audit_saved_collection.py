"""Read saved pilot evidence and verify bytes; never modifies capture/state."""
from pathlib import Path
import argparse
import hashlib,json,sys
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--campaign-root',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
root=args.campaign_root.resolve()
slots=json.loads((root/'run_status.json').read_text())['run_slots']
report={'scope':'saved 39-slot evidence, frozen identity and checksum readback; no analysis','runs':[],'errors':[]}
plan=json.loads((root/'workbook_campaign_plan.json').read_text())
planned={row['run_id']:row for row in plan['planned_runs']}
execution_ids=[];code_cohorts={}
for run_id in planned:
 slot=next(row for row in slots if row['run_id']==run_id)
 if slot['status']!='RAW_DATA_READY':report['errors'].append(run_id+':not_ready');continue
 attempt=slot['attempts'][-1];directory=root/attempt['recording_path']
 manifest=json.loads((directory/'run_manifest.json').read_text())
 if any(manifest.get(key)!=planned[run_id].get(key) for key in ('run_id','sequence','seed_requested','workbook_sha256')):report['errors'].append(run_id+':frozen_identity_mismatch')
 inventory_sha=hashlib.sha256((directory/'collector_code_snapshot.json').read_bytes()).hexdigest()
 code_cohorts.setdefault(inventory_sha,[]).append(run_id)
 qc=json.loads((directory/'qc_report.json').read_text());dataset=json.loads((directory/'dataset_manifest.json').read_text())
 item={'run_id':run_id,'attempt_id':attempt['attempt_id'],'collection_status':dataset['collection_status'],'flight_status':dataset['flight_status'],'analysis_status':dataset['analysis_status'],'science_window':dataset['evidence']['science_window'],'camera_coverage':dataset['evidence']['time_coverage']['cameras'],'gt_coverage':dataset['evidence']['time_coverage']['state']['/simulation/ground_truth/vehicle_reference_link'],'runtime_identity':dataset['evidence']['runtime']['identity'],'camera_entity_identity':dataset['evidence']['runtime']['camera_entity_identity'],'infrastructure_errors':qc['infrastructure_errors'],'protocol_errors':qc['protocol_errors'],'warnings':qc['warnings'],'snapshots':{},'checksum_mismatches':[]}
 window=item['science_window']
 pairs=[json.loads(line) for line in (directory/'pair_index.jsonl').read_text().splitlines()]
 science_pairs=[pair for pair in pairs if pair['simulation_epoch']==window['simulation_epoch'] and window['start_simulation_ns']<=pair['pair_midpoint_timestamp_ns']<=window['end_simulation_ns']]
 item['science_stereo_pairs']={'count':len(science_pairs),'max_abs_delta_ns':max((abs(pair['pair_delta_ns']) for pair in science_pairs),default=None)}
 for phase in ['pre','post']:
  value=json.loads((directory/f'px4_parameters_{phase}.json').read_text());item['snapshots'][phase]={'status':value['status'],'roles':{role:{'status':entry['status'],'parameter_count':len(entry['parameters']),'identity':[entry.get(key) for key in ['instance','target_system','target_component']],'MPC_Z_VEL_MAX_DN':entry['parameters']['MPC_Z_VEL_MAX_DN']['value']} for role,entry in value['instances'].items()}}
  if value['status']!='COMPLETE' or set(value['instances'])!={'target','left','right'}:report['errors'].append(run_id+':snapshot_incomplete:'+phase)
  if value['instances']['target']['parameters']['MPC_Z_VEL_MAX_DN']['value']!=2.:report['errors'].append(run_id+':target_descent:'+phase)
 for line in (directory/'checksums.sha256').read_text().splitlines():
  expected,name=line.split('  ',1)
  if hashlib.sha256((directory/name).read_bytes()).hexdigest()!=expected:item['checksum_mismatches'].append(name)
 if item['checksum_mismatches'] or item['infrastructure_errors'] or item['protocol_errors'] or item['analysis_status']!='NOT_RUN':report['errors'].append(run_id+':invalid_capture_evidence')
 item['physical_landing_verified']=json.loads((directory/'controller_result.json').read_text()).get('physical_landing_verified')
 execution_ids.append(item['runtime_identity']['execution_id'])
 if item['runtime_identity']['workbook_sha256']!=plan['workbook_sha256'] or item['runtime_identity']['run_id']!=run_id or item['runtime_identity']['attempt_id']!=attempt['attempt_id']:report['errors'].append(run_id+':runtime_identity_mismatch')
 if any((directory/name).exists() for name in ('observations_left.jsonl','observations_right.jsonl','paired_observations.jsonl','analysis_versions')):report['errors'].append(run_id+':unexpected_analysis_output')
 report['runs'].append(item)
if len(set(execution_ids))!=len(execution_ids):report['errors'].append('duplicate_execution_id')
report['code_snapshot_cohorts']={key:len(values) for key,values in code_cohorts.items()}
report['physical_landing_verified_count']=sum(row['physical_landing_verified'] is True for row in report['runs'])
report['science_completed_count']=sum(row['flight_status']=='science_completed' for row in report['runs'])
report['failed_prefix_count']=sum(row['science_window']['scope']=='recorded_science_prefix' for row in report['runs'])
report['total_attempt_count']=sum(len(row['attempts']) for row in slots)
report['historical_incomplete_attempts']=[{'run_id':row['run_id'],'attempt_id':a['attempt_id']} for row in slots for a in row['attempts'] if a['status']=='RAW_DATA_INCOMPLETE']
report['passed']=not report['errors'] and len(report['runs'])==39
output=args.output.resolve()
with output.open('x',encoding='utf-8') as handle:handle.write(json.dumps(report,indent=2)+'\n')
print(json.dumps({'passed':report['passed'],'runs_checked':len(report['runs']),'errors':report['errors'],'report':str(output)},indent=2))
raise SystemExit(0 if report['passed'] else 1)
