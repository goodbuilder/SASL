"""Read-only admission and paths for new raw-only supplemental analysis.

The collection status is authoritative and never promoted to legacy VALID.
Raw bags, GT and metadata remain owned by capture; observations belong to the
separate replay root. No solver, fitting or position-error evaluation lives here.
"""
from __future__ import annotations
import hashlib,json
from functools import lru_cache
from pathlib import Path

RAW_STATUS='RAW_DATA_READY'
OBSERVATION_FILES=frozenset({'observations_left.jsonl','observations_right.jsonl','paired_observations.jsonl','observation_summary.json'})

def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def sha(path):
    result=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):result.update(block)
    return result.hexdigest()

def is_raw_source(status):
    return any(row.get('collection_contract',{}).get('pipeline_mode')=='raw_only' for row in status.get('run_slots',[]))

def raw_source_slots(root, *, fresh_qc=False):
    root=Path(root).resolve();status=read(root/'run_status.json')
    if not is_raw_source(status):raise ValueError('not a raw-only source campaign')
    rows=status.get('run_slots',[])
    if status.get('planned_run_count')!=39 or len(rows)!=39 or status.get('raw_data_ready_count')!=39:
        raise ValueError('raw analysis requires 39 RAW_DATA_READY source slots')
    from campaigns.stereo_v1_1.workbook_campaign import _load_frozen_plan
    planned=_load_frozen_plan(root)['planned_runs'];frozen={row['run_id']:row for row in planned}
    if len(frozen)!=39 or len({row['run_id'] for row in rows})!=39 or set(frozen)!={row['run_id'] for row in rows}:
        raise ValueError('raw analysis source IDs differ from frozen workbook')
    for row in rows:
        if row.get('status')!=RAW_STATUS or row.get('collection_contract',{}).get('schema_version')!='1.1':
            raise ValueError('raw analysis source must retain contract 1.1 RAW_DATA_READY')
        for key,value in frozen[row['run_id']].items():
            if key not in {'status','attempt_count','recording_path'} and row.get(key)!=value:
                raise ValueError(f'raw analysis source differs from frozen workbook: {row["run_id"]} {key}')
        attempt=row['attempts'][-1];directory=(root/attempt['recording_path']).resolve()
        if not directory.is_relative_to(root):raise ValueError('source attempt escapes campaign')
        if fresh_qc:
            from campaigns.stereo_v1_1.qc_attempt import validate
            report=validate(directory,row['run_id'],attempt['attempt_id'],planned_source=frozen[row['run_id']])
            if report.get('status')!=RAW_STATUS or not report.get('counted_in_campaign'):raise ValueError('fresh raw QC failed')
    return status,rows

def explicit_raw_protocol(root, protocol_path):
    """Use only an explicitly frozen parent specification; never global fallback."""
    if protocol_path is None:raise ValueError('raw analysis requires explicit frozen protocol_path')
    path=Path(protocol_path).resolve();spec=read(path)
    if spec.get('schema_version')!='stereo_calibration_campaign_v1_2' or spec.get('document_version')!='1.2':
        raise ValueError('raw scientific parent must be the versioned v1.2 specification')
    # Camera and path values are checked against actual frozen scientific input,
    # not against a conveniently imported bundled protocol.
    _,rows=raw_source_slots(root)
    for row in rows:
        camera=row['parameters']['CameraModel']
        geometry=row['parameters']['CameraGeometry'];motion=row['parameters']['Motion'];path_values=row['parameters']['Path']
        for side in ('left','right'):
            actual=[geometry[f'{side}_east_m'],geometry[f'{side}_north_m'],geometry[f'{side}_up_m']]
            if any(abs(float(a)-float(b))>1e-6 for a,b in zip(actual,spec['camera'][f'{side}_center_world_m'])):raise ValueError('scientific parent centers differ from frozen workbook')
        for key,source_key in [('image_width_px','image_width_px'),('image_height_px','image_height_px'),('camera_rate_hz','image_rate_hz'),('far_clip_m','clip_far_m')]:
            if float(camera[key])!=float(spec['camera'][source_key]):raise ValueError('scientific parent image configuration differs')
        if float(motion['cruise_speed_mps'])!=float(spec['motion']['cruise_speed_3d_mps']):raise ValueError('scientific parent speed differs')
        path=spec['trajectories'][row['path_id']]
        if float(path_values['north_start_m'])!=float(path['D_start_m']) or float(path_values['north_end_m'])!=float(path['D_end_m']):raise ValueError('scientific parent North path differs')
        for key in ('fx_px','fy_px','cx_px','cy_px'):
            import math
            if not math.isclose(float(spec['camera'][key]),float(camera[key]),rel_tol=1e-7,abs_tol=1e-6):
                raise ValueError('scientific parent camera differs from frozen workbook')
        group=spec['camera']['physical_pose_groups'][row['rig_group']]
        pose=row['parameters']['RenderedCameraPose']
        for side in ('left','right'):
            if float(group[f'heading_{side}_deg'])!=float(pose[f'{side}_heading_deg']):
                raise ValueError('scientific parent heading differs from recorded group')
    return spec

@lru_cache(maxsize=64)
def _verified_observation_files(directory, receipt_digest, signature, expected):
    """Bounded immutable-input cache; any file replacement/write invalidates it."""
    directory=Path(directory)
    for name,digest in expected:
        path=(directory/name).resolve()
        if not path.is_relative_to(directory) or sha(path)!=digest:
            raise ValueError('derived observation hash or ownership mismatch')
    return True

def observation_directory(root,slot,observations_root=None):
    attempt=slot['attempts'][-1]
    if observations_root is None:
        if slot.get('collection_contract',{}).get('pipeline_mode')=='raw_only':
            raise ValueError('raw analysis requires separate observations_root')
        return Path(root)/attempt['recording_path']
    raw=Path(root).resolve();derived=Path(observations_root).resolve()
    if derived==raw or derived.is_relative_to(raw) or raw.is_relative_to(derived):raise ValueError('derived observations must not overlap raw capture')
    directory=(derived/slot['run_id']/attempt['attempt_id']).resolve()
    if not directory.is_relative_to(derived):raise ValueError('derived attempt escapes observations owner')
    receipt=read(directory/'replay_admission.json')
    if receipt.get('status')!='REPLAY_COMPLETE_NO_INFERENCE_ERRORS' or receipt.get('run_id')!=slot['run_id'] or receipt.get('attempt_id')!=attempt['attempt_id']:
        raise ValueError('derived observation identity or admission mismatch')
    if derived.name!='observations' or derived.parent.name!='preprocessing':raise ValueError('unsupported supplemental observation layout')
    analysis=derived.parent.parent;freeze_path=analysis/'replay_input_freeze.json';freeze=read(freeze_path)
    if receipt.get('input_freeze_sha256')!=sha(freeze_path) or (analysis/freeze['raw_root_from_analysis_root']).resolve()!=raw:
        raise ValueError('derived observations belong to another replay freeze or raw root')
    if sha(raw/'run_status.json')!=freeze['source_campaign_status_sha256']:raise ValueError('raw status changed after replay freeze')
    selected=[row for row in freeze['selected_runs'] if row['run_id']==slot['run_id'] and row['attempt_id']==attempt['attempt_id']]
    if len(selected)!=1 or receipt.get('source_sha256')!=selected[0]['source_sha256']:
        raise ValueError('replay source hashes differ from selected frozen attempt')
    raw_attempt=(raw/attempt['recording_path']).resolve()
    if not raw_attempt.is_relative_to(raw):raise ValueError('raw attempt escapes campaign')
    # Small immutable anchors bind all raw bytes via the already-fresh-QC
    # checksum inventory. Full raw QC runs at stage boundaries, not per MC fit.
    for name in ('checksums.sha256','run_manifest.json'):
        if sha(raw_attempt/name)!=receipt['source_sha256'].get(name):raise ValueError('replay raw input anchor changed')
    hashes=receipt.get('output_sha256',{})
    if not OBSERVATION_FILES.issubset(hashes):raise ValueError('replay observation inventory incomplete')
    signature=tuple((name,(directory/name).stat().st_ino,(directory/name).stat().st_size,(directory/name).stat().st_mtime_ns) for name in sorted(OBSERVATION_FILES))
    _verified_observation_files(str(directory),sha(directory/'replay_admission.json'),signature,tuple((name,hashes[name]) for name in sorted(OBSERVATION_FILES)))
    return directory


def require_separate_output(root, output):
    raw=Path(root).resolve();derived=Path(output).resolve()
    if raw==derived or derived.is_relative_to(raw) or raw.is_relative_to(derived):
        raise ValueError('generated analysis output and raw input roots must not overlap')
    return derived


GT_TOPIC='/simulation/ground_truth/vehicle_reference_link'

def extract_ground_truth_view(raw_attempt, output_dir):
    """Copy authoritative bag-index GT rows once, with no resampling/conversion."""
    import math
    raw_attempt=Path(raw_attempt).resolve();output_dir=Path(output_dir).resolve()
    if output_dir.is_relative_to(raw_attempt) or raw_attempt.is_relative_to(output_dir):raise ValueError('GT view must be outside raw attempt')
    index=raw_attempt/'raw_state_index.jsonl'
    checksums={line.split('  ',1)[1]:line.split('  ',1)[0] for line in (raw_attempt/'checksums.sha256').read_text().splitlines()}
    expected=checksums.get('raw_state_index.jsonl')
    dataset=read(raw_attempt/'dataset_manifest.json')
    if not expected or expected!=dataset['evidence']['artifact_sha256'].get('raw_state_index.jsonl') or sha(index)!=expected:
        raise ValueError('authoritative raw GT index hash mismatch')
    output_dir.mkdir(parents=True,exist_ok=True);target=output_dir/'ground_truth.jsonl';receipt=output_dir/'ground_truth_view.json'
    expected_count=dataset['evidence']['index_counts']['state_topic_counts'][GT_TOPIC]
    if target.exists() or receipt.exists():
        if not target.is_file() or not receipt.is_file():raise FileExistsError('partial GT view preserved')
        saved=read(receipt)
        if (saved.get('schema_version')!='raw39_authoritative_gt_view_v1'
            or saved.get('source_raw_state_index_sha256')!=expected or sha(target)!=saved.get('output_sha256')
            or saved.get('source_dataset_manifest_sha256')!=sha(raw_attempt/'dataset_manifest.json')
            or saved.get('source_attempt_checksums_sha256')!=sha(raw_attempt/'checksums.sha256')
            or saved.get('row_count')!=expected_count or saved.get('extractor_sha256')!=sha(Path(__file__))
            or saved.get('resampled') is not False or saved.get('coordinate_conversion') is not False
            or saved.get('original_references_preserved') is not True):raise ValueError('existing GT view differs')
        return target,saved
    count=0;seen=set()
    with target.open('x',encoding='utf-8') as destination,index.open(encoding='utf-8') as source:
        for line in source:
            # The whole index already passed full collection QC. Decode only
            # potential GT rows; no native PX4 timestamp/context is converted.
            if GT_TOPIC not in line:continue
            row=json.loads(line)
            if row.get('topic')!=GT_TOPIC:continue
            stamp=row.get('source_timestamp_ns');epoch=row.get('simulation_epoch')
            if (not isinstance(stamp,int) or isinstance(stamp,bool) or stamp<0 or stamp!=row.get('simulation_timestamp_ns')
                or not isinstance(epoch,int) or isinstance(epoch,bool) or epoch<0
                or row.get('position_frame')!='gazebo_world_enu' or row.get('position_axis_order')!='east,north,up'
                or row.get('orientation_parent_frame')!='gazebo_world_enu' or row.get('orientation_child_frame')!='vehicle_reference_link'
                or row.get('reference_link')!='vehicle_reference_link' or row.get('ros_message_type')!='geometry_msgs/msg/PoseStamped'
                or row.get('quaternion_order')!='xyzw'
                or not str(row.get('original_reference','')).startswith('raw_images_or_lossless_bag/state/')):
                raise ValueError('bag-derived GT frame/time/original-reference contract invalid')
            position=row.get('position_world_enu_m');quaternion=row.get('orientation_world_from_reference_xyzw')
            if (not isinstance(position,list) or not isinstance(quaternion,list) or len(position)!=3 or len(quaternion)!=4
                or not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in position+quaternion)
                or abs(sum(v*v for v in quaternion)-1)>.002):raise ValueError('bag GT pose invalid')
            identity=(epoch,stamp)
            if identity in seen:raise ValueError('duplicate authoritative GT sample')
            seen.add(identity);destination.write(json.dumps(row,sort_keys=True,allow_nan=False)+'\n');count+=1
    if count!=expected_count or sha(index)!=expected:raise ValueError('GT view source census or hash changed')
    value={'schema_version':'raw39_authoritative_gt_view_v1','source':'original ROS bag-derived raw_state_index GT rows',
        'source_raw_state_index_sha256':expected,'source_dataset_manifest_sha256':sha(raw_attempt/'dataset_manifest.json'),
        'source_attempt_checksums_sha256':sha(raw_attempt/'checksums.sha256'),'output_sha256':sha(target),'row_count':count,
        'extractor_sha256':sha(Path(__file__)),'resampled':False,'coordinate_conversion':False,'original_references_preserved':True}
    with receipt.open('x',encoding='utf-8') as stream:json.dump(value,stream,indent=2);stream.write('\n')
    return target,value


def authoritative_gt_path(root,slot,ground_truth_root=None):
    attempt=slot['attempts'][-1];raw_attempt=(Path(root)/attempt['recording_path']).resolve()
    if slot.get('collection_contract',{}).get('pipeline_mode')!='raw_only':return raw_attempt/'ground_truth.jsonl'
    if ground_truth_root is None:raise ValueError('raw analysis requires an authoritative bag-derived ground_truth_root')
    owner=Path(ground_truth_root).resolve();directory=(owner/slot['run_id']/attempt['attempt_id']).resolve()
    if not directory.is_relative_to(owner):raise ValueError('GT view escapes owner')
    path=directory/'ground_truth.jsonl';receipt=read(directory/'ground_truth_view.json')
    checksums={line.split('  ',1)[1]:line.split('  ',1)[0] for line in (raw_attempt/'checksums.sha256').read_text().splitlines()}
    if (receipt.get('schema_version')!='raw39_authoritative_gt_view_v1'
        or receipt.get('source_raw_state_index_sha256')!=checksums.get('raw_state_index.jsonl')
        or receipt.get('source_attempt_checksums_sha256')!=sha(raw_attempt/'checksums.sha256')
        or receipt.get('source_dataset_manifest_sha256')!=sha(raw_attempt/'dataset_manifest.json')
        or receipt.get('resampled') is not False or receipt.get('coordinate_conversion') is not False
        or receipt.get('original_references_preserved') is not True
        or receipt.get('extractor_sha256')!=sha(Path(__file__))
        or receipt.get('row_count')!=read(raw_attempt/'dataset_manifest.json')['evidence']['index_counts']['state_topic_counts'][GT_TOPIC]
        or sha(path)!=receipt.get('output_sha256')):
        raise ValueError('authoritative GT view identity/hash mismatch')
    return path
