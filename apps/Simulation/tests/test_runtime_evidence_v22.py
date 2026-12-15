"""Independent raw provenance fixtures; no ROS, Gazebo or device execution."""
import importlib.util
import json
import os
from pathlib import Path
import pytest

def source_settings(root,identity,target):
    for name in ('effective_scenario.env','workbook_parameters.json','collector_code_snapshot.json'):(root/name).write_text('{}')
    for name in ('run_manifest.json','effective_config.json'):(root/name).write_text(json.dumps(identity))
    return r.create_request(root,identity,seed_requested=42,target_model_name=target,scenario_sha256=r.sha(root/'effective_scenario.env'),parameters_sha256=r.sha(root/'workbook_parameters.json'),collector_code_sha256=r.sha(root/'collector_code_snapshot.json'),expected_settings={'camera_image_width_px':1280})

MODULE=Path(__file__).resolve().parents[1]/'campaigns/stereo_v1_1/runtime_evidence.py'
spec=importlib.util.spec_from_file_location('runtime_evidence_under_test',MODULE)
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)

def prepare(tmp_path):
    root=tmp_path/'attempt';root.mkdir()
    identity={k:'example' for k in r.IDENTITY_FIELDS}
    source_settings(root,identity,'target')
    models=tmp_path/'models';(models/'target').mkdir(parents=True)
    (models/'target/model.sdf').write_text('<sdf><model name="target"><link name="body"/></model></sdf>')
    world=tmp_path/'generated.sdf';world.write_text('<sdf><world name="world"><include><uri>model://target</uri></include></world></sdf>')
    return root,identity,models,world

def test_preserved_world_and_selected_model_survive_source_change(tmp_path):
    root,identity,models,world=prepare(tmp_path)
    result=r.preserve_runtime_assets(root,world,models,{'gazebo_seed':'42','target_model_name':'target','camera_image_width_px':1280})
    world.write_text('changed');(models/'target/model.sdf').write_text('changed')
    evidence=r.validate_runtime_evidence(root,identity)
    assert evidence['world_sha256']==result['world_sha256']
    assert (root/'runtime_assets/models/target/model.sdf').read_text().startswith('<sdf>')
    assert evidence['seed_verification']['independent_repetition_verified'] is False

@pytest.mark.parametrize('failure',['identity','asset','extra','seed'])
def test_cross_attempt_tamper_and_unlisted_assets_fail(tmp_path,failure):
    root,identity,models,world=prepare(tmp_path)
    r.preserve_runtime_assets(root,world,models,{'gazebo_seed':'42','target_model_name':'target','camera_image_width_px':1280})
    if failure=='identity':identity={**identity,'attempt_id':'another'}
    if failure=='asset':(root/'runtime_assets/world.sdf').write_text('changed')
    if failure=='extra':(root/'runtime_assets/unlisted').write_text('extra')
    if failure=='seed':
        path=root/'runtime_evidence.json';value=json.loads(path.read_text());value['resolved_settings']['gazebo_seed']='43';path.write_text(json.dumps(value))
    with pytest.raises(ValueError):r.validate_runtime_evidence(root,identity)

def test_unresolved_model_and_wrong_seed_fail_before_receipt(tmp_path):
    root,identity,models,world=prepare(tmp_path)
    with pytest.raises(ValueError,match='seed'):r.preserve_runtime_assets(root,world,models,{'gazebo_seed':'43','camera_image_width_px':1280})
    assert not (root/'runtime_evidence.json').exists()
    world.write_text('<sdf><world><include><uri>model://absent</uri></include></world></sdf>')
    with pytest.raises(ValueError,match='unresolved model'):r.preserve_runtime_assets(root,world,models,{'gazebo_seed':'42','target_model_name':'target','camera_image_width_px':1280})
    assert not (root/'runtime_evidence.json').exists()

def test_camera_nonzero_position_is_not_accuracy_failure():
    payload={'schema':'camera_pose_comparison/v1','camera_label':'left','generated_sdf_sha256':'hash','gazebo_stamp_ns':0,'observed_base_link_entity_name':'left_stereo_camera::base_link','observed_optical_entity_name':'left_stereo_camera::optical_link','observed_base_link_entity_id':1,'observed_optical_entity_id':2,'observed_optical_position_world_enu_m':[5.,4.,3.],'observed_base_link_position_world_enu_m':[1.,2.,3.],'observed_optical_orientation_world_from_entity_xyzw':[0.,0.,0.,1.],'observed_base_link_orientation_world_from_entity_xyzw':[0.,0.,0.,1.]}
    assert r.validate_camera_payload(payload,'left','hash')
    payload['observed_optical_orientation_world_from_entity_xyzw']=[1.,1.,1.,1.]
    with pytest.raises(ValueError,match='quaternion'):r.validate_camera_payload(payload,'left','hash')

def test_admission_rejects_wrong_epoch_and_frame_before_receipt(tmp_path):
    root,identity,models,world=prepare(tmp_path)
    evidence=r.preserve_runtime_assets(root,world,models,{'gazebo_seed':'42','target_model_name':'target','camera_image_width_px':1280})
    (root/'clock.jsonl').write_text(json.dumps({'simulation_epoch':1,'simulation_timestamp_ns':100})+'\n')
    def row(side):
        payload={'schema':'camera_pose_comparison/v1','camera_label':side,'generated_sdf_sha256':evidence['world_sha256'],'gazebo_stamp_ns':0,'observed_base_link_entity_name':side+'_stereo_camera::base_link','observed_optical_entity_name':side+'_stereo_camera::optical_link','observed_base_link_entity_id':1 if side=='left' else 3,'observed_optical_entity_id':2 if side=='left' else 4,'observed_optical_position_world_enu_m':[0.,0.,0.],'observed_base_link_position_world_enu_m':[0.,0.,0.],'observed_optical_orientation_world_from_entity_xyzw':[0.,0.,0.,1.],'observed_base_link_orientation_world_from_entity_xyzw':[0.,0.,0.,1.]}
        return {'camera_id':side,'simulation_epoch':1,'position_frame':'gazebo_world_enu','orientation_parent_frame':'gazebo_world_enu','orientation_child_frame':'gazebo_camera_link_flu','quaternion_order':'xyzw','payload':payload}
    rows=[row('left'),row('right')]
    def save(): (root/'camera_pose_diagnostics.jsonl').write_text(''.join(json.dumps(v)+'\n' for v in rows))
    rows[1]['simulation_epoch']=0;save()
    with pytest.raises(ValueError,match='epoch'):r.admit_runtime(root,identity)
    assert not (root/'runtime_admission.json').exists()
    rows[1]['simulation_epoch']=1;rows[0]['quaternion_order']='wxyz';save()
    with pytest.raises(ValueError,match='order'):r.admit_runtime(root,identity)
    rows[0]['quaternion_order']='xyzw';save()
    with (root/'camera_pose_diagnostics.jsonl').open('a') as f:f.write('{"camera_id":')
    value=r.admit_runtime(root,identity)
    assert (root/'camera_pose_diagnostics.jsonl').read_text().endswith('{"camera_id":')
    assert value['status']=='CONFIRMED' and value['simulation_epoch']==1


def test_real_owned_model_assets_can_be_preserved_without_launch(tmp_path):
    simulation=Path(os.environ.get('RAW39_SOURCE_SIMULATION',Path(__file__).resolve().parents[1]))
    root=tmp_path/'attempt';root.mkdir()
    source_settings(root,{k:'example' for k in r.IDENTITY_FIELDS},'x500_2m')
    world=tmp_path/'world.sdf'
    world.write_text((simulation/'stereo_ground_sim/worlds/stereo_ground_drone.sdf').read_text().replace('model://x500_15m','model://x500_2m'))
    receipt=r.preserve_runtime_assets(root,world,simulation/'stereo_ground_sim/models',{'gazebo_seed':'42','target_model_name':'x500_2m','camera_image_width_px':1280})
    assert any(item['path'].endswith('meshes/CF.png') for item in receipt['assets'])
    assert any(item['uri']=='file://media/materials/scripts/gazebo.material' and item['installed_candidate_is_selected_file'] is False for item in receipt['system_asset_references'])
    assert r.validate_runtime_evidence(root)['world_sha256']==r.sha(root/'runtime_assets/world.sdf')

@pytest.mark.parametrize('failure_stage',['evidence','admission'])
def test_runtime_failure_stops_before_controller_and_cleans_stack(tmp_path,monkeypatch,failure_stage):
    import io
    import sys
    from types import SimpleNamespace
    from campaigns.stereo_v1_1 import campaign_run as runner,collection_qc,runtime_evidence as runtime
    contract={'contract_id':'raw_stereo_collection','schema_version':'1.1','pipeline_mode':'raw_only','px4_scope':'all_three','required_descent_limit_mps':2.}
    source={'campaign_id':'campaign','revision':'1','run_id':'G0-P0-R01','rig_group':'G0','path_id':'P0','sequence':1,'protocol_version':'1.2','workbook_sha256':'fixed','seed_policy':'none','collection_contract':contract,'parameters':{'Vehicle':{},'Capture':{'min_gt_rate_hz':50.,'max_gt_bracketing_gap_s':.04},'FrameGate':{},'Entry':{}}}
    attempt=tmp_path/'attempt';attempt.mkdir()
    (attempt/'collection_contract.json').write_text(json.dumps(contract))
    identity={name:'example' for name in runtime.IDENTITY_FIELDS}
    (attempt/'run_manifest.json').write_text(json.dumps(identity))
    (attempt/'flight_reference.json').write_text('{"science_duration_s":1}')
    (tmp_path/'environment_report.json').write_text(json.dumps({'status':'PREFLIGHT_PASS','workbook_sha256':'fixed','collection_contract':contract}))
    actions=[]
    class Process:
        returncode=0
        def __init__(self,role):self.role=role;self.running=True
        def poll(self):return None if self.running else 0
    def spawn(command,log,**kwargs):
        role={'runtime.log':'operator','capture_runner.log':'images','state_recorder.log':'state','controller.log':'controller'}[log.name]
        actions.append('start_'+role);return Process(role),io.StringIO()
    def stop(process,*args):
        if process is not None:process.running=False;actions.append('stop_'+process.role);return 0
    def fail(*args,**kwargs):raise ValueError('independent injected provenance failure')
    monkeypatch.setattr(runner,'ROOT_PYTHON',Path(sys.executable))
    monkeypatch.setattr(runner.shutil,'disk_usage',lambda p:SimpleNamespace(free=100_000_000_000))
    monkeypatch.setattr(runner,'_existing_sitl_processes',lambda:[])
    monkeypatch.setattr(runner,'_prepare_attempt',lambda *a:("a01",attempt,source['run_id']))
    monkeypatch.setattr(runner,'scenario_environment',lambda *a:{})
    monkeypatch.setattr(runner,'_spawn',spawn)
    monkeypatch.setattr(runner,'_stop_process',stop)
    monkeypatch.setattr(runner,'_wait_token',lambda *a:None)
    monkeypatch.setattr(runner,'_snapshot_parameters',lambda *a:None)
    monkeypatch.setattr(runner,'_run_checked',lambda *a,**k:None)
    monkeypatch.setattr(runner,'_postprocess',lambda *a,**k:None)
    monkeypatch.setattr(runner,'finish_attempt',lambda *a:None)
    monkeypatch.setattr(runtime,'validate_runtime_evidence',fail if failure_stage=='evidence' else lambda *a,**k:{})
    monkeypatch.setattr(runtime,'admit_runtime',fail)
    monkeypatch.setattr(runner,'validate_attempt',lambda *a,**k:{'run_id':source['run_id'],'attempt_id':'a01','status':'RAW_DATA_INCOMPLETE','infrastructure_errors':[],'protocol_errors':[],'warnings':[]})
    def dataset(path,qc):
        output=path/'dataset_manifest.json';output.write_text('{}');return output
    monkeypatch.setattr(collection_qc,'write_dataset_manifest',dataset)
    report=runner._run_one(tmp_path,source)
    assert report['status']=='RAW_DATA_INCOMPLETE'
    assert 'start_controller' not in actions
    assert 'stop_operator' in actions
    if failure_stage=='evidence':assert 'start_images' not in actions
    else:assert 'stop_images' in actions and 'stop_state' in actions


def test_source_input_mutation_rejected_before_asset_preparation(tmp_path):
    root,identity,models,world=prepare(tmp_path)
    (root/'workbook_parameters.json').write_text('{"changed":true}')
    with pytest.raises(ValueError,match='source hash'):
        r.preserve_runtime_assets(root,world,models,{'gazebo_seed':'42','target_model_name':'target','camera_image_width_px':1280})
    assert not (root/'runtime_assets').exists()


def test_gazebo_arguments_preserve_owned_world_path_with_spaces():
    import ast
    import shlex
    simulation=Path(__file__).resolve().parents[1]
    tree=ast.parse((simulation/'stereo_ground_sim/launch/stereo_ground_sim.launch.py').read_text())
    function=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=='_gazebo_args')
    class Configuration:
        def __init__(self,name):self.name=name
        def perform(self,context):return context[self.name]
    scope={'LaunchConfiguration':Configuration,'_bool_config':lambda context,name:context[name], 'shlex':shlex,'os':os}
    exec(compile(ast.Module(body=[function],type_ignores=[]),'launch_gazebo_args','exec'),scope)
    path='/a project/runtime_assets/world.sdf'
    argv=shlex.split(scope['_gazebo_args']({'gazebo_seed':'42','gz_gui':False},path,'config'))
    assert argv==['-r','-s','--seed','42',path]
