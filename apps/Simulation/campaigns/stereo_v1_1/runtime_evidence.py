"""Immutable per-execution evidence. ENU positions; camera-link FLU XYZW.

Only configuration and raw pose validity are checked, never flight accuracy.
"""
from __future__ import annotations
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET

IDENTITY_FIELDS = ('campaign_id','revision','run_id','attempt_id','execution_id','workbook_sha256','collection_contract_sha256')
REQUEST_FIELDS = ('seed_requested','target_model_name','scenario_sha256','parameters_sha256','collector_code_sha256','expected_settings')

SCHEMAS = {'request':'stereo_raw_runtime_request_v1','evidence':'stereo_raw_runtime_evidence_v1','admission':'stereo_raw_runtime_admission_v1'}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def write_new(path, value):
    path=Path(path)
    temporary=path.with_name(path.name+'.tmp')
    if path.exists(): raise FileExistsError(path)
    with temporary.open('x',encoding='utf-8') as f:
        json.dump(value,f,sort_keys=True,allow_nan=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    os.link(temporary,path);temporary.unlink()

def load(root,name):
    return json.loads((Path(root)/name).read_text())

def create_request(root, identity, **settings):
    if set(identity)!=set(IDENTITY_FIELDS) or any(not isinstance(v,str) or not v for v in identity.values()):
        raise ValueError('runtime identity fields are required strings')
    if any(key not in settings for key in REQUEST_FIELDS) or not settings.get('expected_settings'):raise ValueError('runtime request settings are incomplete')
    value={'schema_version':SCHEMAS['request'],'identity':identity,**settings}
    write_new(Path(root)/'runtime_request.json',value)
    return value

def validate_camera_payload(payload, side, sdf_sha):
    expected=f'{side}_stereo_camera'
    if (payload.get('schema')!='camera_pose_comparison/v1' or payload.get('camera_label')!=side
        or payload.get('generated_sdf_sha256')!=sdf_sha
        or payload.get('observed_base_link_entity_name')!=expected+'::base_link'
        or payload.get('observed_optical_entity_name')!=expected+'::optical_link'):
        raise ValueError('camera identity or generated SDF mismatch')
    # The authoritative model-scoped PosePublisher omits numeric ECM IDs.
    # The existing producer retains that absence as -1; never invent an ID.
    for name in ('observed_base_link_entity_id','observed_optical_entity_id'):
        value=payload.get(name)
        if not isinstance(value,int) or isinstance(value,bool) or value < -1:
            raise ValueError('invalid camera entity ID')
    stamp=payload.get('gazebo_stamp_ns')
    if not isinstance(stamp,int) or isinstance(stamp,bool) or stamp<0:
        raise ValueError('invalid camera source time')
    known=[payload[key] for key in ('observed_base_link_entity_id','observed_optical_entity_id') if payload[key]>=0]
    if len(known)!=len(set(known)):raise ValueError('camera base and optical entity IDs must differ')
    for name,length in [('observed_optical_position_world_enu_m',3),('observed_base_link_position_world_enu_m',3),('observed_optical_orientation_world_from_entity_xyzw',4),('observed_base_link_orientation_world_from_entity_xyzw',4)]:
        vector=payload.get(name)
        if not isinstance(vector,(list,tuple)) or len(vector)!=length or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in vector): raise ValueError('invalid camera pose')
        if length==4 and abs(sum(v*v for v in vector)-1)>0.002: raise ValueError('invalid camera quaternion')
    return True

def camera_identity_evidence(payload):
    """Describe the native identity evidence without replacing missing IDs."""
    ids={role:payload[f'observed_{role}_entity_id'] for role in ('base_link','optical')}
    return {
        'identity_basis':'fully_qualified_scoped_names_execution_and_generated_sdf',
        'numeric_id_availability':{role:value>=0 for role,value in ids.items()},
        'native_entity_ids':ids,
        'scoped_entity_names':{role:payload[f'observed_{role}_entity_name'] for role in ids},
        'unavailable_numeric_id_sentinel':-1,
    }

def expected_camera_settings(parameters):
    geometry=parameters['CameraGeometry'];camera=parameters['CameraModel'];pose=parameters['RenderedCameraPose']
    settings={'baseline_m':geometry['baseline_m'],'camera_height_m':geometry['left_up_m'],
        'horizontal_fov_rad':camera['horizontal_fov_rad'],'camera_image_width_px':camera['image_width_px'],
        'camera_image_height_px':camera['image_height_px'],'camera_update_rate_hz':camera['camera_rate_hz'],
        'camera_clip_near_m':camera['near_clip_m'],'camera_clip_far_m':camera['far_clip_m']}
    for side,short in [('left','l'),('right','r')]:
        for axis,key in [('roll','roll'),('pitch','pitch'),('yaw','heading')]:
            settings[f'cam_{short}_optical_{axis}_deg']=pose[f'{side}_{key}_deg']
    for axis in ('roll','pitch','yaw'):
        settings[f'common_optical_{axis}_error_deg']=0.
        settings[f'relative_optical_{axis}_error_deg']=0.
    return settings

def check_settings(request, settings):
    for key,expected in request.get('expected_settings',{}).items():
        actual=settings.get(key)
        if isinstance(expected,(int,float)) and not isinstance(expected,bool):
            if isinstance(actual,bool) or not isinstance(actual,(int,float)) or not math.isclose(actual,expected,rel_tol=1e-7,abs_tol=1e-6):raise ValueError(f'resolved setting mismatch: {key}')
        elif actual!=expected:raise ValueError(f'resolved setting mismatch: {key}')

def validate_request(root, expected_identity=None):
    root=Path(root);request=load(root,'runtime_request.json')
    identity=request.get('identity',{})
    if request.get('schema_version')!=SCHEMAS['request'] or set(identity)!=set(IDENTITY_FIELDS):raise ValueError('unsupported runtime request or identity')
    if any(not isinstance(v,str) or not v for v in identity.values()):raise ValueError('invalid runtime identity')
    if expected_identity is not None and identity!=expected_identity:raise ValueError('runtime identity mismatch')
    if any(key not in request for key in REQUEST_FIELDS) or not request.get('expected_settings'):raise ValueError('runtime request settings incomplete')
    for name in ('run_manifest.json','effective_config.json'):
        document=load(root,name)
        if any(document.get(k)!=v for k,v in identity.items()):raise ValueError('runtime identity differs from '+name)
    for key,name in (('scenario_sha256','effective_scenario.env'),('parameters_sha256','workbook_parameters.json'),('collector_code_sha256','collector_code_snapshot.json')):
        if sha(root/name)!=request[key]:raise ValueError('runtime source hash mismatch: '+name)
    return request

def preserve_runtime_assets(root, generated_world, models_dir, settings, resource_paths=()):
    root=Path(root).resolve();models_dir=Path(models_dir).resolve()
    request=validate_request(root)
    check_settings(request,settings)
    expected_seed=str(request.get("seed_requested"))
    if str(settings.get("gazebo_seed")) != expected_seed:raise ValueError("resolved Gazebo seed differs from request")
    if request.get("target_model_name") and settings.get("target_model_name") != request["target_model_name"]:raise ValueError("resolved target model differs from request")
    assets=root/'runtime_assets';assets.mkdir(exist_ok=False)
    preserved_models=assets/'models';preserved_models.mkdir()
    inventory=[];seen=set();system_references=[]
    def copy(source,dest,uri):
        source=Path(source).resolve();dest=Path(dest)
        if dest.exists():
            if sha(dest)!=sha(source):raise ValueError('conflicting asset resolution')
            return
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
        inventory.append({'path':str(dest.relative_to(root)),'sha256':sha(dest),'size_bytes':dest.stat().st_size,'source_uri':uri,'source_provenance':{'classification':'historical_machine_local','path':str(source)}})
    search=[models_dir,*[Path(p).resolve() for p in resource_paths if p]]
    def resolve_model(name):
        candidates=[p/name for p in search if (p/name/'model.sdf').is_file()]
        if not candidates:raise ValueError(f'unresolved model: {name}')
        return candidates[0]
    def collect_xml(source, destination):
        key=str(Path(source).resolve())
        if key in seen:return
        seen.add(key);copy(source,destination,'sdf')
        for node in ET.parse(source).iter('uri'):
            uri=(node.text or '').strip()
            if uri.startswith('model://'):
                relative=uri[len('model://'):];name,_,tail=relative.partition('/')
                model=resolve_model(name)
                if not tail:
                    collect_xml(model/'model.sdf',preserved_models/name/'model.sdf')
                    if (model/'model.config').is_file():copy(model/'model.config',preserved_models/name/'model.config',uri)
                else:
                    target=(model/tail).resolve()
                    if not target.is_relative_to(model):raise ValueError('asset escapes model')
                    if target.suffix in (".sdf",".world"):
                        collect_xml(target,preserved_models/name/tail)
                    else:
                        copy(target,preserved_models/name/tail,uri)
                        if target.suffix.lower()==".dae":
                            for image in ET.parse(target).iter():
                                if image.tag.rsplit("}",1)[-1]!="image":continue
                                element=next((e for e in image if e.tag.rsplit("}",1)[-1]=="init_from"),None)
                                if element is not None and element.text:
                                    dependency=(target.parent/element.text.strip()).resolve()
                                    if not dependency.is_relative_to(model) or not dependency.is_file():raise ValueError("unresolved model texture")
                                    copy(dependency,preserved_models/name/dependency.relative_to(model),element.text.strip())
            elif uri=='file://media/materials/scripts/gazebo.material':
                candidate=Path('/usr/share/gz/gz-sim8/media/gazebo.material')
                system_references.append({'uri':uri,'resolution_status':'SYSTEM_URI_SELECTION_UNVERIFIED',
                    'installed_candidate_sha256':sha(candidate) if candidate.is_file() else None,
                    'installed_candidate_is_selected_file':False})
            elif uri and not uri.startswith(('http:','https:')):
                target=(Path(source).parent/uri).resolve()
                if not target.is_file():raise ValueError(f'unresolved local asset: {uri}')
                # Relative references remain relative to their copied SDF.
                dest=(Path(destination).parent/uri).resolve()
                if not dest.is_relative_to(assets):raise ValueError('relative asset escapes evidence')
                copy(target,dest,uri)
            elif uri:raise ValueError('remote model assets are not permitted in collection evidence')
    collect_xml(Path(generated_world),assets/'world.sdf')
    value={'schema_version':SCHEMAS['evidence'],'identity':request['identity'],'request_sha256':sha(root/'runtime_request.json'),'world_path':'runtime_assets/world.sdf','world_sha256':sha(assets/'world.sdf'),'model_resource_path':'runtime_assets/models','assets':inventory,'system_asset_references':system_references,'resolved_settings':settings,'seed_verification':{'cli_value':settings.get('gazebo_seed'),'rng_application_verified':False,'independent_repetition_verified':False}}
    write_new(root/'runtime_evidence.json',value)
    return value

def validate_runtime_evidence(root, expected_identity=None):
    root=Path(root).resolve();request=validate_request(root,expected_identity);evidence=load(root,'runtime_evidence.json')
    if request.get('schema_version')!=SCHEMAS['request'] or evidence.get('schema_version')!=SCHEMAS['evidence']:raise ValueError('unsupported runtime schema')
    if any(key not in request for key in REQUEST_FIELDS) or not request.get('expected_settings'):raise ValueError('runtime request settings are incomplete')
    identity=request.get('identity',{})
    if set(identity)!=set(IDENTITY_FIELDS) or evidence.get('identity')!=identity or (expected_identity is not None and identity!=expected_identity):raise ValueError('runtime identity mismatch')
    if evidence.get('request_sha256')!=sha(root/'runtime_request.json'):raise ValueError('runtime request hash mismatch')
    inventory=evidence.get("assets",[])
    names=[e.get("path") for e in inventory]
    actual={str(p.relative_to(root)) for p in (root/"runtime_assets").rglob("*") if p.is_file()}
    if len(names)!=len(set(names)) or set(names)!=actual:raise ValueError("runtime asset inventory mismatch")
    settings=evidence.get("resolved_settings",{})
    check_settings(request,settings)
    for key,name in (("scenario_sha256","effective_scenario.env"),("parameters_sha256","workbook_parameters.json"),("collector_code_sha256","collector_code_snapshot.json")):
        if sha(root/name)!=request[key]:raise ValueError("runtime source hash mismatch: "+name)
    if str(settings.get("gazebo_seed"))!=str(request.get("seed_requested")) or settings.get("target_model_name")!=request.get("target_model_name"):raise ValueError("runtime resolved setting mismatch")
    for entry in inventory:
        p=(root/entry['path']).resolve()
        if Path(entry['path']).is_absolute() or not p.is_relative_to(root) or not p.is_file() or sha(p)!=entry['sha256'] or p.stat().st_size!=entry['size_bytes']:raise ValueError('runtime asset mismatch')
    if not evidence.get('assets') or evidence.get('world_path')!='runtime_assets/world.sdf' or sha(root/evidence['world_path'])!=evidence.get('world_sha256'):raise ValueError('runtime world mismatch')
    return {**evidence,"generated_sdf_sha256":evidence["world_sha256"],"artifacts":{r["path"]:r["sha256"] for r in evidence["assets"]}}

def _live_complete_rows(path):
    # Live writers may be appending the next record. Only flushed complete
    # lines belong to this admission snapshot; final QC checks the whole file.
    lines=Path(path).read_text().splitlines(keepends=True)
    if lines and not lines[-1].endswith('\n'):lines.pop()
    return [json.loads(line) for line in lines]

def admit_runtime(root, expected_identity=None):
    root=Path(root);evidence=validate_runtime_evidence(root, expected_identity)
    rows=_live_complete_rows(root/'camera_pose_diagnostics.jsonl')
    clocks=_live_complete_rows(root/'clock.jsonl')
    if not clocks:raise ValueError('current simulation epoch unavailable')
    epoch=clocks[-1]['simulation_epoch']
    selected={row['camera_id']:row for row in rows}
    payloads={}
    for side in ('left','right'):
        row=selected.get(side,{})
        if (row.get('simulation_epoch')!=epoch or row.get('position_frame')!='gazebo_world_enu'
            or row.get('orientation_parent_frame')!='gazebo_world_enu'
            or row.get('orientation_child_frame')!='gazebo_camera_link_flu'
            or row.get('quaternion_order')!='xyzw'):
            raise ValueError('camera frame/order/epoch admission mismatch')
        payload=row.get('payload',{})
        validate_camera_payload(payload,side,evidence['world_sha256'])
        payloads[side]=payload
    ids=[payloads[side][key] for side in ('left','right') for key in ('observed_base_link_entity_id','observed_optical_entity_id')]
    available_ids=[value for value in ids if value>=0]
    if len(set(available_ids))!=len(available_ids):raise ValueError('camera entities overlap between sides')
    value={'schema_version':SCHEMAS['admission'],'identity':evidence['identity'],
           'request_sha256':sha(root/'runtime_request.json'),
           'evidence_sha256':sha(root/'runtime_evidence.json'),'status':'CONFIRMED',
           'simulation_epoch':epoch,'camera_rows':selected,'camera_payloads':payloads,
           'camera_entity_identity':{side:camera_identity_evidence(payloads[side]) for side in ('left','right')}}
    write_new(root/'runtime_admission.json',value)
    return value
