"""Actual model-scoped Gazebo capture supplies names and no numeric ECM IDs."""
from copy import deepcopy
import json
from pathlib import Path
import pytest
from test_runtime_evidence_v22 import r

FIXTURE=Path(__file__).parent/'fixtures/model_scoped_camera_pose_a02.json'

def payload(side='left'):
    return deepcopy(json.loads(FIXTURE.read_text())['camera_payloads'][side])

def test_actual_native_capture_ids_are_explicitly_unavailable():
    for side in ('left','right'):
        value=payload(side)
        assert value['observed_base_link_entity_id']==value['observed_optical_entity_id']==-1
        assert r.validate_camera_payload(value,side,value['generated_sdf_sha256'])
        evidence=r.camera_identity_evidence(value)
        assert evidence['numeric_id_availability']=={'base_link':False,'optical':False}
        assert evidence['native_entity_ids']=={'base_link':-1,'optical':-1}
        assert evidence['identity_basis']=='fully_qualified_scoped_names_execution_and_generated_sdf'

@pytest.mark.parametrize('key,bad',[
    ('observed_base_link_entity_id',-2),('observed_optical_entity_id',True),
    ('observed_base_link_entity_id','-1'),('gazebo_stamp_ns',-1),('gazebo_stamp_ns',True),
    ('observed_base_link_entity_name','right_stereo_camera::base_link'),
    ('observed_optical_entity_name','left_stereo_camera::base_link'),
    ('generated_sdf_sha256','another_execution_hash')])
def test_native_capture_still_rejects_wrong_identity_and_time(key,bad):
    value=payload();expected_sha=value['generated_sdf_sha256'];value[key]=bad
    with pytest.raises(ValueError):r.validate_camera_payload(value,'left',expected_sha)

def test_available_numeric_ids_remain_distinct_and_preserved():
    value=payload();value['observed_base_link_entity_id']=17;value['observed_optical_entity_id']=18
    assert r.validate_camera_payload(value,'left',value['generated_sdf_sha256'])
    assert r.camera_identity_evidence(value)['numeric_id_availability']=={'base_link':True,'optical':True}
    value['observed_optical_entity_id']=17
    with pytest.raises(ValueError,match='must differ'):r.validate_camera_payload(value,'left',value['generated_sdf_sha256'])
