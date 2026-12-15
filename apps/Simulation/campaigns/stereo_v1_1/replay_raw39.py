"""Freeze supplemental raw inputs and replay pinned detector; no calibration or V0 errors."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys,time
SIM=Path(__file__).resolve().parents[2]
CONFIG={'model_sha256':'8a2204bf2ed7c09b9dbabeaa1c1e984ab482c10325e2387150e23d8daa3cb777','ultralytics_version':'8.4.127','confidence':.1,'nms_iou':.7,'imgsz':736,'target_hz':20.,'max_det':1,'class_id':0,'class_name':'UAV','device':'cuda:0'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def freeze(raw,output,model,protocol):
 if sha(model)!=CONFIG['model_sha256']:raise ValueError('weights hash mismatch')
 if sha(protocol)!='301a50071ed48d8e866ac45f5fb65236a07066fcad852187928ab293d8ec0029':raise ValueError('scientific parent mismatch')
 sys.path.insert(0,str(SIM))
 from campaigns.stereo_v1_1.analysis_inputs import raw_source_slots
 status,slots=raw_source_slots(raw,fresh_qc=True)
 selected=[]
 for slot in slots:
  attempt=slot['attempts'][-1];directory=raw/attempt['recording_path']
  controller=read(directory/'controller_result.json')
  if controller['controller_status']!='science_completed':raise ValueError('incomplete science input')
  names=['checksums.sha256','dataset_manifest.json','run_manifest.json','camera_truth.json','ground_truth.jsonl','image_index.jsonl','pair_index.jsonl','image_index_summary.json','controller_result.json','events.jsonl','workbook_parameters.json']
  selected.append({'run_id':slot['run_id'],'attempt_id':attempt['attempt_id'],'recording_path':attempt['recording_path'],'rig_group':slot['rig_group'],'path_id':slot['path_id'],'repetition':slot['repetition'],'seed_requested':slot['seed_requested'],'source_sha256':{name:sha(directory/name) for name in names},'frame_count':read(directory/'image_index_summary.json')['left']['frame_count']+read(directory/'image_index_summary.json')['right']['frame_count']})
 output.mkdir(parents=True,exist_ok=True);frozen=output/'frozen_inputs';frozen.mkdir(exist_ok=True)
 for name,source in [('parent_spec_v1_2.json',protocol),('model_manifest.json',SIM/'campaigns/stereo_v1_1/model_manifest.json'),('postprocess_detections.py',SIM/'campaigns/stereo_v1_1/postprocess_detections.py')]:
  with (frozen/name).open('xb') as f:f.write(source.read_bytes())
 value={'schema_version':'raw39_supplemental_replay_input_freeze_v1','purpose':'supplemental_validation_only','replace_paper_primary_results':False,'raw_root_from_analysis_root':os.path.relpath(raw,output),'source_campaign_status_sha256':sha(raw/'run_status.json'),'workbook_sha256':status['workbook_sha256'],'selected_runs':selected,'selected_count':len(selected),'calibration_runs':sum(s['path_id']!='V0' for s in selected),'validation_runs':sum(s['path_id']=='V0' for s in selected),'total_source_frames':sum(s['frame_count'] for s in selected),'detector':CONFIG,'postprocessor_sha256':sha(SIM/'campaigns/stereo_v1_1/postprocess_detections.py'),'parent_protocol_sha256':sha(protocol),'analysis_status':'NOT_RUN','v0_position_errors_read':False,'mc100_ids':list(range(100)),'manuscript_mc20_ids':list(range(0,100,5)),'calibration_pair_policy':'200 unique time-stratified synchronized both-detected science pairs','validation_pair_policy':'ALL synchronized both-detected science pairs; never 200-pair V0 subsampling','optional_extensions_enabled':False,'old_analysis_results_reused_as_new':False,'created_utc_ns':time.time_ns()}
 write(output/'replay_input_freeze.json',value)
 print(json.dumps({'status':'REPLAY_INPUT_FROZEN','selected_runs':len(selected),'total_source_frames':value['total_source_frames'],'freeze_sha256':sha(output/'replay_input_freeze.json')},ensure_ascii=False),flush=True)

def replay(raw,output,model,pilot):
 freeze=read(output/'replay_input_freeze.json')
 if freeze['detector']!=CONFIG or sha(raw/'run_status.json')!=freeze['source_campaign_status_sha256']:raise ValueError('frozen replay identity changed')
 if sha(SIM/'campaigns/stereo_v1_1/postprocess_detections.py')!=freeze['postprocessor_sha256']:raise ValueError('postprocessor source changed')
 sys.path.insert(0,str(SIM))
 from campaigns.stereo_v1_1 import postprocess_detections as post
 import ultralytics,torch,numpy as np
 from ultralytics import YOLO
 if ultralytics.__version__!=CONFIG['ultralytics_version']:raise ValueError('detector version mismatch')
 rows=freeze['selected_runs'][:1] if pilot else freeze['selected_runs']
 for row in rows:
  source=raw/row['recording_path'];dest=output/'preprocessing/observations'/row['run_id']/row['attempt_id']
  if any(sha(source/name)!=expected for name,expected in row['source_sha256'].items()):raise ValueError('raw source changed')
  if dest.exists():
   receipt=read(dest/'replay_admission.json')
   required={'observations_left.jsonl','observations_right.jsonl','paired_observations.jsonl','observation_summary.json'}
   if (receipt.get('status')!='REPLAY_COMPLETE_NO_INFERENCE_ERRORS' or receipt.get('run_id')!=row['run_id']
       or receipt.get('attempt_id')!=row['attempt_id'] or receipt.get('source_sha256')!=row['source_sha256']
       or not required.issubset(receipt.get('output_sha256',{}))
       or receipt.get('input_freeze_sha256')!=sha(output/'replay_input_freeze.json')
       or any(sha(dest/name)!=digest for name,digest in receipt['output_sha256'].items())):raise ValueError('existing derived outputs changed')
   if any(v.get('inference_error',0) for v in read(dest/'observation_summary.json')['counts'].values()):raise ValueError('existing inference infrastructure failure')
   print('REPLAY_ALREADY_COMPLETE',row['run_id'],flush=True);continue
  print('REPLAY_START',row['run_id'],row['attempt_id'],row['frame_count'],flush=True)
  if not (output/'preprocessing/cuda_probe.json').exists():
   ref,received,image=next(post._source_frames(source,'left'))
   index=next(json.loads(line) for line in (source/'image_index.jsonl').read_text().splitlines() if json.loads(line)['original_image_reference']==ref)
   pixels=bytes(image.data)
   if hashlib.sha256(pixels).hexdigest()!=index['image_pixels_sha256']:raise ValueError('probe pixel identity mismatch')
   frame=np.frombuffer(pixels,dtype=np.uint8).reshape(image.height,image.width,3);prepared,_=post.letterbox_rgb_to_bgr(frame,CONFIG['imgsz'])
   loaded=YOLO(str(model))
   if loaded.names.get(0)!='UAV':raise ValueError('class mismatch')
   prediction=loaded.predict(prepared,conf=.1,iou=.7,imgsz=736,max_det=1,classes=[0],device='cuda:0',rect=False,verbose=False)[0]
   torch.cuda.synchronize();actual=str(next(loaded.model.parameters()).device);predictor=str(loaded.predictor.device)
   if actual!='cuda:0' or predictor!='cuda:0':raise ValueError('actual prediction not on requested CUDA device')
   write(output/'preprocessing/cuda_probe.json',{'source_run_id':row['run_id'],'source_frame_id':index['frame_id'],'image_pixels_sha256':index['image_pixels_sha256'],'model_sha256':sha(model),'torch_version':torch.__version__,'cuda_build':torch.version.cuda,'actual_parameter_device':actual,'actual_predictor_device':predictor,'gpu_name':torch.cuda.get_device_name(0),'real_source_prediction_completed':True,'boxes_count':len(prediction.boxes) if prediction.boxes is not None else 0})
   del loaded,prediction;torch.cuda.empty_cache()
  summary=post.process(source,dest,model,'cuda:0',confidence=.1,nms_iou=.7,inference_imgsz_px=736,target_hz=20.,parameter_source='raw39_supplemental_replay_input_freeze_v1')
  if summary['status']!='COMPLETE' or any(counts['inference_error'] for counts in summary['counts'].values()):raise ValueError('detector infrastructure errors; preserve partial output, do not admit')
  for side in ('left','right'):
   for line in (dest/f'observations_{side}.jsonl').read_text().splitlines():
    observation=json.loads(line)
    if observation['detection_status']=='INFERENCE_ERROR':raise ValueError('per-frame inference error')
  names=['observations_left.jsonl','observations_right.jsonl','paired_observations.jsonl','observation_summary.json']
  write(dest/'replay_admission.json',{'status':'REPLAY_COMPLETE_NO_INFERENCE_ERRORS','run_id':row['run_id'],'attempt_id':row['attempt_id'],'input_freeze_sha256':sha(output/'replay_input_freeze.json'),'output_sha256':{name:sha(dest/name) for name in names},'source_sha256':row['source_sha256'],'detector':CONFIG,'counts':summary['counts'],'cuda_probe_sha256':sha(output/'preprocessing/cuda_probe.json')})
  if any(sha(source/name)!=expected for name,expected in row['source_sha256'].items()):raise ValueError('raw inputs changed during replay')
  print('REPLAY_COMPLETE',row['run_id'],json.dumps(summary['counts']),flush=True)

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('action',choices=['freeze','replay-pilot','replay-all'])
 parser.add_argument('--input-root',type=Path,required=True)
 parser.add_argument('--output-root',type=Path,required=True)
 parser.add_argument('--model',type=Path,required=True)
 parser.add_argument('--protocol-path',type=Path)
 args=parser.parse_args()
 raw=args.input_root.resolve();output=args.output_root.resolve();model=args.model.resolve()
 if raw==output or raw.is_relative_to(output) or output.is_relative_to(raw):parser.error('raw and replay output roots must not overlap')
 if args.action=='freeze':
  if args.protocol_path is None:parser.error('freeze requires explicit --protocol-path')
  freeze(raw,output,model,args.protocol_path.resolve())
 else:replay(raw,output,model,args.action=='replay-pilot')
 evidence={'schema_version':'raw39_replay_execution_provenance_v1','action':args.action,
     'entrypoint_from_simulation_root':str(Path(__file__).resolve().relative_to(SIM)),
     'entrypoint_sha256':sha(Path(__file__)), 'python_version':sys.version,
     'input_freeze_sha256':sha(output/'replay_input_freeze.json'),
     'runtime_versions':{name:getattr(sys.modules.get(name),'__version__',None) for name in ['torch','numpy','ultralytics','cv2','zstandard']}}
 frozen_code=output/'frozen_code';frozen_code.mkdir(exist_ok=True)
 snapshot=frozen_code/('replay_raw39_'+sha(Path(__file__))[:16]+'.py')
 if not snapshot.exists():
  with snapshot.open('xb') as handle:handle.write(Path(__file__).read_bytes())
 write(output/'replay_execution_provenance'/('execution_'+str(time.time_ns())+'.json'),evidence)
 return 0
if __name__=='__main__':raise SystemExit(main())
