"""Version 1.1 custody checks do not impose camera accuracy criteria."""
import hashlib
import json
import math
import uuid
from pathlib import Path

import pytest

from test_collection_qc import attempt, snapshot_harness, check, refresh_checksums, write_json, write_rows
from campaigns.stereo_v1_1 import collection_qc as qc
from campaigns.stereo_v1_1.runtime_evidence import create_request, preserve_runtime_assets, admit_runtime


def payload(side, digest, yaw=0.):
    number = 1 if side == "left" else 3
    q = [0., 0., math.sin(yaw/2), math.cos(yaw/2)]
    return {"schema": "camera_pose_comparison/v1", "camera_label": side,
        "generated_sdf_sha256": digest, "gazebo_stamp_ns": 1_000_000_000,
        "observed_base_link_entity_name": side+"_stereo_camera::base_link",
        "observed_optical_entity_name": side+"_stereo_camera::optical_link",
        "observed_base_link_entity_id": number, "observed_optical_entity_id": number+1,
        "observed_optical_position_world_enu_m": [-12.5 if side == "left" else 12.5, 0., .1],
        "observed_base_link_position_world_enu_m": [-12.5 if side == "left" else 12.5, 0., .1],
        "observed_optical_orientation_world_from_entity_xyzw": q,
        "observed_base_link_orientation_world_from_entity_xyzw": q}


@pytest.fixture
def v22(attempt):
    root, source = attempt
    source.update(campaign_id="paper1_raw39_v2_2", revision="1", seed_requested=123)
    source["collection_contract"]["schema_version"] = "1.1"
    write_json(root, "collection_contract.json", source["collection_contract"])
    identity = {"campaign_id": source["campaign_id"], "revision": "1", "run_id": source["run_id"],
        "attempt_id": "a01", "execution_id": str(uuid.uuid4()), "workbook_sha256": source["workbook_sha256"],
        "collection_contract_sha256": hashlib.sha256((root/"collection_contract.json").read_bytes()).hexdigest()}
    for name in ("run_manifest.json", "effective_config.json"):
        value=json.loads((root/name).read_text()); value.update(identity, collection_contract=source["collection_contract"])
        write_json(root,name,value)
    (root/"effective_scenario.env").write_text("# fixture scenario\n")
    camera=source["parameters"]["CameraModel"]
    expected={"camera_image_width_px":camera["image_width_px"],"camera_image_height_px":camera["image_height_px"],
              "camera_update_rate_hz":camera["camera_rate_hz"]}
    create_request(root,identity,seed_requested=123,target_model_name="x500_2m",expected_settings=expected,
        scenario_sha256=hashlib.sha256((root/"effective_scenario.env").read_bytes()).hexdigest(),
        parameters_sha256=hashlib.sha256((root/"workbook_parameters.json").read_bytes()).hexdigest(),
        collector_code_sha256=hashlib.sha256((root/"collector_code_snapshot.json").read_bytes()).hexdigest())
    world=root.parent/(root.name+"-generated.sdf"); world.write_text('<sdf version="1.9"><world name="fixture"/></sdf>')
    models=root.parent/(root.name+"-models"); models.mkdir()
    runtime=preserve_runtime_assets(root,world,models,{"gazebo_seed": "123", "target_model_name": "x500_2m", **expected})
    cameras={side:payload(side,runtime["world_sha256"]) for side in ("left","right")}
    write_json(root,"camera_truth.json",{"orientation_child_frame":"gazebo_camera_link_flu","camera_payloads":cameras})
    write_rows(root,"camera_pose_diagnostics.jsonl",[
        {"camera_id":side,"simulation_epoch":0,"receive_monotonic_ns":20,
         "position_frame":"gazebo_world_enu","orientation_parent_frame":"gazebo_world_enu",
         "orientation_child_frame":"gazebo_camera_link_flu","quaternion_order":"xyzw","payload":cameras[side]}
        for side in ("left","right")])
    write_rows(root,"clock.jsonl",[{"simulation_epoch":0,"simulation_timestamp_ns":1_000_000_000,
                                    "receive_monotonic_ns":10}])
    admit_runtime(root)
    rows=[json.loads(line) for line in (root/"raw_state_index.jsonl").read_text().splitlines()]
    for row in rows:
        if row["topic"].startswith("/simulation/camera_pose_diagnostics/"):
            side=row["topic"].rsplit("/",1)[-1]
            row.update(camera_payload=cameras[side],source_timestamp_ns=1_000_000_000,
                       orientation_parent_frame="gazebo_world_enu",orientation_child_frame="gazebo_camera_link_flu",
                       quaternion_order="xyzw")
    write_rows(root,"raw_state_index.jsonl",rows); refresh_checksums(root)
    return root,source


def test_v22_crosslinked_runtime_and_camera_evidence_reaches_ready(v22):
    report=check(v22)
    assert report["status"]=="RAW_DATA_READY",report
    assert report["evidence"]["runtime"]["identity"]["campaign_id"]=="paper1_raw39_v2_2"
    assert report["evidence"]["runtime"]["artifact_sha256"]["runtime_admission.json"]
    assert len(report["evidence"]["raw_content_fingerprint"])==64
    path=qc.write_dataset_manifest(v22[0],report)
    saved=json.loads(path.read_text())
    assert saved["analysis_status"]=="NOT_RUN" and saved["evidence"]["runtime"]["admission_status"]=="CONFIRMED"
    assert "camera-link FLU" in saved["coordinate_contract"]["camera_orientation"]


@pytest.mark.parametrize("field,value",[("orientation_child_frame","optical_rdf"),("quaternion_order","wxyz"),
    ("source_timestamp_ns",22),("simulation_epoch",4)])
def test_v22_rejects_camera_frame_source_time_and_foreign_epoch(v22,field,value):
    root,_=v22; rows=[json.loads(line) for line in (root/"raw_state_index.jsonl").read_text().splitlines()]
    for row in rows:
        if row["topic"].endswith("camera_pose_diagnostics/left"): row[field]=value
    write_rows(root,"raw_state_index.jsonl",rows);refresh_checksums(root)
    assert check(v22)["status"]=="RAW_DATA_INCOMPLETE"


@pytest.mark.parametrize("name",qc.RUNTIME_REQUIRED_FILES)
def test_v22_missing_runtime_receipt_cannot_fallback_to_legacy(v22,name):
    root,_=v22;(root/name).unlink();refresh_checksums(root)
    report=check(v22)
    assert report["status"]=="RAW_DATA_INCOMPLETE"


def test_v22_different_attempt_valid_receipt_is_rejected(v22):
    root,_=v22
    for name in qc.RUNTIME_REQUIRED_FILES:
        value=json.loads((root/name).read_text());value["identity"]["attempt_id"]="a02"
        if name != "runtime_request.json":
            value["request_sha256"]=hashlib.sha256((root/"runtime_request.json").read_bytes()).hexdigest()
        if name == "runtime_admission.json":
            value["evidence_sha256"]=hashlib.sha256((root/"runtime_evidence.json").read_bytes()).hexdigest()
        write_json(root,name,value)
    refresh_checksums(root)
    assert check(v22)["status"]=="RAW_DATA_INCOMPLETE"


def test_v22_valid_nonzero_camera_pose_is_not_an_accuracy_gate(v22):
    root,_=v22;rows=[json.loads(line) for line in (root/"raw_state_index.jsonl").read_text().splitlines()]
    for row in rows:
        if row["topic"].startswith("/simulation/camera_pose_diagnostics/"):
            q=row["camera_payload"];side=q["camera_label"]
            q.update(payload(side,q["generated_sdf_sha256"],math.pi/2+math.radians(.5 if side=="left" else -.5)))
            q["observed_optical_position_world_enu_m"][0] += .02
    write_rows(root,"raw_state_index.jsonl",rows);refresh_checksums(root)
    report=check(v22)
    assert report["status"]=="RAW_DATA_READY",report


def test_v22_unlisted_asset_fails_inventory(v22):
    root,_=v22;(root/"runtime_assets"/"unexpected.txt").write_text("unlisted")
    refresh_checksums(root)
    report=check(v22)
    assert set(report["infrastructure_errors"]) & {"runtime_asset_inventory_mismatch", "runtime_or_camera_evidence_invalid"}


def test_v22_nan_or_nonunit_pose_is_rejected(v22):
    root,_=v22;rows=[json.loads(line) for line in (root/"raw_state_index.jsonl").read_text().splitlines()]
    for row in rows:
        if row["topic"].endswith("camera_pose_diagnostics/left"):
            row["camera_payload"]["observed_optical_orientation_world_from_entity_xyzw"]=[0.,0.,0.,0.]
    write_rows(root,"raw_state_index.jsonl",rows);refresh_checksums(root)
    assert check(v22)["status"]=="RAW_DATA_INCOMPLETE"


def test_v22_static_camera_is_flushed_before_state_ready(tmp_path):
    from campaigns.stereo_v1_1.state_recorder import StateRecordWriter
    from campaigns.stereo_v1_1.raw_px4 import topic_specs
    from test_raw_px4_collection import FAKE_TYPES, make_definitions
    from test_stereo_v1_1_state_recorder import _gt
    contract={"contract_id":"raw_stereo_collection","schema_version":"1.1","pipeline_mode":"raw_only",
              "px4_scope":"all_three","required_descent_limit_mps":2.0}
    writer=StateRecordWriter(tmp_path,contract)
    try:
        writer.record_message_definitions(FAKE_TYPES,make_definitions(tmp_path))
        writer.record_clock(1_000_000_000,10);writer.record_gt(_gt(1_000_000_000),11)
        for spec in topic_specs():
            writer.record_px4_message(spec['device_id'],spec['message_name'],FAKE_TYPES[spec['message_class']](),20)
        assert not writer.ready()
        writer.record_camera('left',json.dumps(payload('left','a'*64)),21)
        assert not writer.ready()
        writer.record_camera('right',json.dumps(payload('right','a'*64)),22)
        assert writer.ready()
        # Another process can read static poses while recorder handles remain open.
        rows=[json.loads(line) for line in (tmp_path/'camera_pose_diagnostics.jsonl').read_text().splitlines()]
        assert {r['camera_id'] for r in rows}=={'left','right'}
        writer.record_clock(100,23)
        clocks=[json.loads(line) for line in (tmp_path/'clock.jsonl').read_text().splitlines()]
        assert clocks[-1]['simulation_epoch']==1  # reset is visible before close()
    finally:
        writer.close()


def test_raw_summary_separates_ready_flight_prefix_unexecuted_and_duplicates(tmp_path):
    from campaigns.stereo_v1_1.campaign_status import _refresh_counts
    write_json(tmp_path,'qc_summary.json',{})
    def row(name,status,flight,scope,attempts,fingerprint=None):
        return {'run_id':name,'status':status,'flight_status':flight,'science_scope':scope,
                'attempts':attempts,'raw_content_fingerprint':fingerprint,'collection_contract':{'pipeline_mode':'raw_only'}}
    status={'run_slots':[
        row('a','RAW_DATA_READY','science_completed','completed_science',[{'status':'RAW_DATA_READY'}],'f'*64),
        row('b','RAW_DATA_READY','failed','recorded_science_prefix',[{'status':'RAW_DATA_READY'}],'f'*64),
        row('c','RAW_DATA_INCOMPLETE','failed',None,[{'status':'RAW_DATA_INCOMPLETE'}]),
        row('d','PLANNED',None,None,[])]}
    _refresh_counts(tmp_path,status)
    summary=json.loads((tmp_path/'qc_summary.json').read_text())
    assert summary['raw_data_ready_count']==2 and summary['science_completed_count']==1
    assert summary['failed_science_prefix_count']==1 and summary['unexecuted_count']==1
    assert summary['raw_duplicate_groups']==[['a','b']] and summary['raw_duplicate_warning']
    assert summary['independent_repetition_verified'] is False
    assert status['run_slots'][1]['flight_status']=='failed' and status['run_slots'][1]['status']=='RAW_DATA_READY'


@pytest.mark.parametrize("numeric_ids_available", [True, False])
def test_v22_saved_ros_bags_and_snapshot_producers_reach_dataset_manifest(v22, monkeypatch, snapshot_harness, numeric_ids_available):
    """Real ROS serialization/storage, native PX4 fixtures, no transport or flight."""
    import shutil
    import sqlite3
    from rclpy.serialization import serialize_message
    from std_msgs.msg import String
    from campaigns.stereo_v1_1 import bag_index, capture_streams
    from test_raw_px4_collection import make_raw_attempt
    from test_px4_parameter_snapshot import collect as collect_snapshot
    root,source=v22
    shutil.rmtree(root/'raw_images_or_lossless_bag');shutil.rmtree(root/'px4_message_definitions')
    for name in ('image_index.jsonl','pair_index.jsonl','raw_state_index.jsonl','image_index_summary.json'):
        (root/name).unlink()
    make_raw_attempt(root,monkeypatch)
    cameras=json.loads((root/'runtime_admission.json').read_text())['camera_payloads']
    if not numeric_ids_available:
        for value in cameras.values():
            value['observed_base_link_entity_id']=-1
            value['observed_optical_entity_id']=-1
        camera_rows=[json.loads(line) for line in (root/'camera_pose_diagnostics.jsonl').read_text().splitlines()]
        for row in camera_rows:row['payload']=cameras[row['camera_id']]
        write_rows(root,'camera_pose_diagnostics.jsonl',camera_rows)
    with sqlite3.connect(root/'raw_images_or_lossless_bag/state/state_0.db3') as connection:
        for side in ('left','right'):
            topic_id=connection.execute('SELECT id FROM topics WHERE name=?',
                (f'/simulation/camera_pose_diagnostics/{side}',)).fetchone()[0]
            connection.execute('UPDATE messages SET data=? WHERE topic_id=?',
                (serialize_message(String(data=json.dumps(cameras[side]))),topic_id))
    source['parameters']['CameraModel'].update(image_width_px=2,image_height_px=2,fy_px=100.,cx_px=1.,cy_px=1.,camera_rate_hz=50.)
    write_json(root,'workbook_parameters.json',source['parameters'])
    # Bind the fixture's newly constructed capture configuration before validating it.
    request=json.loads((root/'runtime_request.json').read_text())
    camera=source['parameters']['CameraModel']
    request['parameters_sha256']=hashlib.sha256((root/'workbook_parameters.json').read_bytes()).hexdigest()
    request['expected_settings'].update(camera_image_width_px=camera['image_width_px'],
        camera_image_height_px=camera['image_height_px'],camera_update_rate_hz=camera['camera_rate_hz'])
    write_json(root,'runtime_request.json',request)
    runtime=json.loads((root/'runtime_evidence.json').read_text())
    runtime['request_sha256']=hashlib.sha256((root/'runtime_request.json').read_bytes()).hexdigest()
    runtime['resolved_settings'].update(request['expected_settings'])
    write_json(root,'runtime_evidence.json',runtime)
    (root/'runtime_admission.json').unlink();admit_runtime(root)
    write_json(root,'flight_reference.json',{'science_duration_s':.02,'samples':[]})
    write_rows(root,'events.jsonl',[{'event':name,'simulation_epoch':0,'simulation_timestamp_ns':stamp}
        for name,stamp in [('science_start',1_000_000_000),('science_end',1_020_000_000)]])
    capture=json.loads((root/'raw_capture_summary.json').read_text())
    capture['collection_contract']=source['collection_contract'];capture['streams']={}
    for directory in (root/'raw_images_or_lossless_bag').iterdir():
        capture['streams'][directory.name]={'topic_counts':capture_streams.metadata_counts(directory/'metadata.yaml'),
            'files':[{'path_from_attempt_root':str(path.relative_to(root)),'size_bytes':path.stat().st_size,
                      'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for path in sorted(directory.iterdir())]}
    write_json(root,'raw_capture_summary.json',capture)
    write_json(root,'state_capture_summary.json',{'status':'STATE_CAPTURE_COMPLETE','message_definitions':{
        'path':'px4_message_definitions/manifest.json',
        'sha256':hashlib.sha256((root/'px4_message_definitions/manifest.json').read_bytes()).hexdigest()}})
    indexed=bag_index.index_attempt(root,source['run_id'],'a01',collection_contract=source['collection_contract'])
    assert indexed['raw_px4_message_count']==9
    for phase in ('pre','post'):
        (root/f'px4_parameters_{phase}.json').unlink()
        assert collect_snapshot(snapshot_harness,root/f'px4_parameters_{phase}.json',phase)['status']=='COMPLETE'
    refresh_checksums(root)
    report=check(v22)
    assert report['status']=='RAW_DATA_READY',report
    manifest=json.loads(qc.write_dataset_manifest(root,report).read_text())
    assert manifest['evidence']['index_counts']['pair_count']==2
    assert len(manifest['evidence']['original_artifacts'])==12
    assert manifest['evidence']['runtime']['identity']['execution_id']
    identity_evidence=manifest['evidence']['runtime']['camera_entity_identity']
    assert all(value==numeric_ids_available for side in ('left','right') for value in identity_evidence[side]['numeric_id_availability'].values())
    assert manifest['analysis_status']=='NOT_RUN'


@pytest.mark.parametrize("field,value",[("orientation_child_frame","optical_rdf"),("simulation_epoch",7)])
def test_v22_admission_camera_wrappers_must_match_raw_contract(v22,field,value):
    root,_=v22
    admission=json.loads((root/"runtime_admission.json").read_text())
    admission["camera_rows"]["left"][field]=value
    write_json(root,"runtime_admission.json",admission);refresh_checksums(root)
    assert check(v22)["status"]=="RAW_DATA_INCOMPLETE"
