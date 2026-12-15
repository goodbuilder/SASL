"""Stored SQLite/ROS serialization fixtures only; no ROS node or live runtime."""
from array import array
import hashlib
import json
import math
import sqlite3
from types import SimpleNamespace

import pytest
import yaml

from campaigns.stereo_v1_1.collection_contract import (
    EXPECTED_COLLECTION_CONTRACT, load_collection_contract, validate_collection_contract,
)
from campaigns.stereo_v1_1 import bag_index, capture_streams
from campaigns.stereo_v1_1.raw_px4 import (
    message_fields, raw_message_row, snapshot_message_definitions, topic_specs,
    verify_message_definitions,
)
from campaigns.stereo_v1_1.state_recorder import StateRecordWriter


class FakeLocal:
    FIELDS = dict(timestamp="uint64", timestamp_sample="uint64", x="float", y="float", z="float",
                  vx="float", vy="float", vz="float", heading="float", xy_valid="boolean", z_valid="boolean",
                  xy_reset_counter="uint8", z_reset_counter="uint8", delta_xy="float[2]", delta_z="float",
                  heading_reset_counter="uint8", delta_heading="float", v_xy_valid="boolean", v_z_valid="boolean",
                  vxy_reset_counter="uint8", delta_vxy="float[2]")
    @classmethod
    def get_fields_and_field_types(cls): return cls.FIELDS
    def __init__(self):
        self.timestamp=9_000_000; self.timestamp_sample=8_900_000
        self.x=1.; self.y=2.; self.z=-3.; self.vx=.1; self.vy=.2; self.vz=-.3; self.heading=.4
        self.xy_valid=self.z_valid=self.v_xy_valid=True; self.v_z_valid=False
        self.xy_reset_counter=4; self.z_reset_counter=2; self.delta_xy=array('f',[1.,2.]); self.delta_z=3.
        self.heading_reset_counter=7; self.delta_heading=.5; self.vxy_reset_counter=8; self.delta_vxy=[.3,.4]


class FakeAttitude:
    FIELDS=dict(timestamp="uint64",timestamp_sample="uint64",q="float[4]",delta_q_reset="float[4]",quat_reset_counter="uint8")
    @classmethod
    def get_fields_and_field_types(cls): return cls.FIELDS
    def __init__(self):
        self.timestamp=9_000_001; self.timestamp_sample=8_900_001; self.q=[1.,0.,0.,0.]
        self.delta_q_reset=[0.,1.,0.,0.]; self.quat_reset_counter=5


class FakeTimesync:
    FIELDS=dict(timestamp="uint64",remote_timestamp="uint64",observed_offset="int64",estimated_offset="int64",round_trip_time="uint32")
    @classmethod
    def get_fields_and_field_types(cls): return cls.FIELDS
    def __init__(self):
        self.timestamp=9_000_002; self.remote_timestamp=8_000_000
        self.observed_offset=-32; self.estimated_offset=-30; self.round_trip_time=6


FAKE_TYPES={'VehicleLocalPosition':FakeLocal,'VehicleAttitude':FakeAttitude,'TimesyncStatus':FakeTimesync}


def make_definitions(root):
    share=root/'px4_share';(share/'msg').mkdir(parents=True)
    for name,cls in FAKE_TYPES.items():
        (share/'msg'/(name+'.msg')).write_text('\n'.join(f'{typ} {key}' for key,typ in cls.FIELDS.items())+'\n')
    return share


def _bag(attempt, stream, messages):
    """messages are (topic, ROS type, bag receive ns, serialized bytes)."""
    root=attempt/'raw_images_or_lossless_bag'/stream;root.mkdir(parents=True)
    topics={name:kind for name,kind,_,_ in messages};ids={name:i for i,name in enumerate(topics,1)}
    with sqlite3.connect(root/(stream+'_0.db3')) as con:
        con.execute('CREATE TABLE topics(id INTEGER PRIMARY KEY,name TEXT,type TEXT)')
        con.execute('CREATE TABLE messages(id INTEGER PRIMARY KEY,topic_id INTEGER,timestamp INTEGER,data BLOB)')
        con.executemany('INSERT INTO topics VALUES(?,?,?)',[(ids[n],n,k) for n,k in topics.items()])
        con.executemany('INSERT INTO messages VALUES(?,?,?,?)',[(i,ids[n],t,data) for i,(n,_,t,data) in enumerate(messages,1)])
    info={'compression_format':'','compression_mode':'','topics_with_message_count':[
        {'topic_metadata':{'name':n,'type':k},'message_count':sum(x[0]==n for x in messages)} for n,k in topics.items()]}
    (root/'metadata.yaml').write_text(yaml.safe_dump({'rosbag2_bagfile_information':info}))


def make_raw_attempt(attempt, monkeypatch):
    """Reusable producer fixture: complete legacy state/images plus9 fake PX4 topics."""
    from rclpy.serialization import serialize_message
    from sensor_msgs.msg import CameraInfo,Image
    from rosgraph_msgs.msg import Clock
    from geometry_msgs.msg import PoseStamped
    from std_msgs.msg import String
    attempt.mkdir(exist_ok=True)
    definitions=snapshot_message_definitions(attempt,FAKE_TYPES,make_definitions(attempt))
    native=bag_index.deserialize_message
    def decode(data,cls):
        if cls in FAKE_TYPES.values():
            msg=cls()
            for k,v in json.loads(data).items():setattr(msg,k,v)
            return msg
        return native(data,cls)
    monkeypatch.setattr(bag_index,'deserialize_message',decode)
    monkeypatch.setattr(bag_index,'px4_message_types',lambda:FAKE_TYPES)
    state=[]
    for i in range(2):
        stamp=1_000_000_000+i*20_000_000;receive=100+i*100
        clock=Clock();clock.clock.sec=1;clock.clock.nanosec=i*20_000_000
        gt=PoseStamped();gt.header.frame_id='gazebo_world_enu';gt.header.stamp=clock.clock;gt.pose.orientation.w=1.
        state.extend([('/clock','rosgraph_msgs/msg/Clock',receive,serialize_message(clock)),
                      ('/simulation/ground_truth/vehicle_reference_link','geometry_msgs/msg/PoseStamped',receive+1,serialize_message(gt))])
    for side in ['left','right']:
        msg=String();msg.data=json.dumps({'gazebo_stamp_ns':1_000_000_000,'camera_label':side})
        state.append((f'/simulation/camera_pose_diagnostics/{side}','std_msgs/msg/String',102,serialize_message(msg)))
        camera=CameraInfo();camera.width=2;camera.height=2;camera.k=[100.,0.,1.,0.,100.,1.,0.,0.,1.];camera.header.frame_id=side+'_optical'
        images=[(f'/{side}_camera/camera_info','sensor_msgs/msg/CameraInfo',99,serialize_message(camera))]
        for i in range(2):
            image=Image();image.header.stamp.sec=1;image.header.stamp.nanosec=i*20_000_000
            image.width=2;image.height=2;image.step=6;image.encoding='rgb8';image.data=list(range(12))
            images.append((f'/{side}_camera/image','sensor_msgs/msg/Image',110+i*100,serialize_message(image)))
        _bag(attempt,side,images)
    _bag(attempt,'state',state)
    for stream in ['px4_target','px4_camera_left','px4_camera_right']:
        specs=[s for s in topic_specs() if s['stream']==stream]
        _bag(attempt,stream,[(s['topic'],s['ros_message_type'],150,json.dumps(message_fields(FAKE_TYPES[s['message_class']]())[0]).encode()) for s in specs])
    (attempt/'raw_capture_summary.json').write_text(json.dumps({'status':'CAPTURE_COMPLETE','protocol_version':'1.2','collection_contract':EXPECTED_COLLECTION_CONTRACT}))
    return definitions


def test_explicit_contract_is_strict_and_legacy_none_is_unchanged():
    assert validate_collection_contract(None) is None
    assert validate_collection_contract(EXPECTED_COLLECTION_CONTRACT)==EXPECTED_COLLECTION_CONTRACT
    for key,val in [('schema_version',1.0),('required_descent_limit_mps',True),('required_descent_limit_mps','2'),
                    ('required_descent_limit_mps',math.nan),('required_descent_limit_mps',math.inf),('px4_scope','target')]:
        with pytest.raises(ValueError,match='CollectionContract'):
            validate_collection_contract({**EXPECTED_COLLECTION_CONTRACT,key:val})


def test_explicit_json_null_does_not_silently_disable_raw_capture(tmp_path):
    p=tmp_path/'contract.json';p.write_text('null')
    with pytest.raises(ValueError,match='not null'):load_collection_contract(p)


def test_all_fields_nonfinite_reset_and_clock_domains_are_preserved():
    msg=FakeLocal();msg.vz=math.nan;fields,tags=message_fields(msg)
    assert set(fields)==set(FakeLocal.FIELDS)
    assert fields['delta_xy']==[1.,2.] and fields['heading_reset_counter']==7
    assert fields['timestamp_sample']==8_900_000 and fields['v_z_valid'] is False
    assert fields['vz'] is None and tags=={'vz':'nan'}
    row=raw_message_row(msg,topic_specs()[0],receive_monotonic_ns=900,latest_clock_timestamp_ns=100,simulation_epoch=4)
    assert row['simulation_timestamp_ns'] is None and row['latest_clock_timestamp_ns']==100
    assert row['source_timestamp_us']==9_000_000 and row['receive_monotonic_ns']==900
    ts=raw_message_row(FakeTimesync(),topic_specs()[2])
    assert ts['source_timestamp_sample_us'] is None and ts['timestamp_sample_in_schema'] is False
    assert ts['message_fields']['estimated_offset']==-30


def test_raw_writer_requires_all_devices_and_snapshots_definitions(tmp_path):
    from test_stereo_v1_1_state_recorder import _gt
    writer=StateRecordWriter(tmp_path,EXPECTED_COLLECTION_CONTRACT)
    defs=writer.record_message_definitions(FAKE_TYPES,make_definitions(tmp_path))
    writer.record_clock(1_000_000_000,10);writer.record_gt(_gt(1_000_000_000),11)
    writer.record_camera('left','{}',12);writer.record_camera('right','{}',13)
    for spec in topic_specs():writer.record_px4_message(spec['device_id'],spec['message_name'],FAKE_TYPES[spec['message_class']](),20)
    assert writer.ready()
    result=writer.close();assert result['status']=='STATE_CAPTURE_COMPLETE'
    for spec in topic_specs():
        row=json.loads((tmp_path/spec['jsonl_filename']).read_text())
        assert set(row['message_fields'])==set(FAKE_TYPES[spec['message_class']].FIELDS)
        assert row['device_id']==spec['device_id'] and row['latest_clock_receive_monotonic_ns']==10
        assert row['message_definition_sha256']==defs['messages'][spec['message_class']]['schema_sha256']
    verify_message_definitions(tmp_path,FAKE_TYPES)
    file=tmp_path/'px4_message_definitions/VehicleAttitude.msg';file.write_text('changed')
    with pytest.raises(ValueError,match='checksum mismatch'):verify_message_definitions(tmp_path,FAKE_TYPES)


def test_full_bag_index_preserves_native_px4_fields_and_source_ids(tmp_path,monkeypatch):
    make_raw_attempt(tmp_path,monkeypatch)
    result=bag_index.index_attempt(tmp_path,'G0-P0-R01','a01',collection_contract=EXPECTED_COLLECTION_CONTRACT)
    assert result['raw_px4_message_count']==9 and set(result['raw_px4_topic_counts'].values())=={1}
    assert result['pair_count']==2 and result['detection_processing_status']=='NOT_RUN'
    data=[json.loads(l) for l in (tmp_path/'raw_state_index.jsonl').read_text().splitlines()]
    px4=[r for r in data if r['stream']=='px4'];assert len(px4)==9
    for row in px4:
        assert row['simulation_timestamp_ns'] is None and row['latest_clock_timestamp_ns']==1_000_000_000
        assert row['receive_monotonic_ns'] is None and row['receive_timestamp_ns']==150
        assert row['clock_context_receive_timestamp_ns']==100 and row['simulation_epoch']==0
        assert '#message_id=' in row['original_reference']
    assert next(r for r in px4 if r['message_name']=='vehicle_attitude')['message_fields']['quat_reset_counter']==5


def test_raw_capture_adds_nine_required_px4_topics_and_rejects_missing_timesync(tmp_path,monkeypatch):
    from io import StringIO
    started={}
    class Process:
        returncode=None
        def poll(self):return None
    def start(stream,topics,raw_root,attempt_dir,compression):
        started[stream]=topics;(raw_root/stream).mkdir();(raw_root/stream/'metadata.yaml').write_text('fixture')
        return Process(),StringIO()
    monkeypatch.setattr(capture_streams,'_start_bag',start)
    monkeypatch.setattr(capture_streams,'_subscribed',lambda *_:True)
    monkeypatch.setattr(capture_streams,'_stop_owned',lambda procs:{name:0 for name in procs})
    monkeypatch.setattr(capture_streams,'STOP',True)
    monkeypatch.setattr(capture_streams,'metadata_counts',lambda p:{t:0 if t=='/camera_right/fmu/out/timesync_status' else 1 for t in started[p.parent.name]})
    result=capture_streams.capture(tmp_path,protocol_version='1.2',collection_contract=EXPECTED_COLLECTION_CONTRACT)
    assert set(started)=={'left','right','state','px4_target','px4_camera_left','px4_camera_right'}
    assert result['status']=='CAPTURE_FAILED' and '/camera_right/fmu/out/timesync_status' in result['failure_reason']


def test_raw_contract_rejects_legacy_protocol_before_starting_bags(tmp_path):
    with pytest.raises(ValueError,match='protocol 1.2'):
        capture_streams.capture(tmp_path,collection_contract=EXPECTED_COLLECTION_CONTRACT)
    assert not (tmp_path/'raw_images_or_lossless_bag').exists()


def test_missing_one_camera_px4_stream_is_not_ready_or_complete(tmp_path):
    from test_stereo_v1_1_state_recorder import _gt
    writer=StateRecordWriter(tmp_path,EXPECTED_COLLECTION_CONTRACT)
    writer.record_message_definitions(FAKE_TYPES,make_definitions(tmp_path))
    writer.record_clock(1_000_000_000,10);writer.record_gt(_gt(1_000_000_000),11)
    writer.record_camera('left','{}',12);writer.record_camera('right','{}',13)
    for spec in topic_specs()[:-1]:writer.record_px4_message(spec['device_id'],spec['message_name'],FAKE_TYPES[spec['message_class']](),20)
    assert not writer.ready()
    assert writer.close()['status']=='STATE_CAPTURE_FAILED'
    camera=json.loads((tmp_path/'camera_truth.json').read_text())
    assert camera['orientation_child_frame']=='gazebo_camera_link_flu' and camera['quaternion_order']=='xyzw'


def test_unknown_topic_and_missing_native_row_are_rejected(tmp_path,monkeypatch):
    make_raw_attempt(tmp_path,monkeypatch)
    db=tmp_path/'raw_images_or_lossless_bag/px4_camera_left/px4_camera_left_0.db3'
    with sqlite3.connect(db) as con:con.execute('UPDATE topics SET name=? WHERE id=1',('/wrong/fmu/out/vehicle_local_position_v1',))
    with pytest.raises(ValueError,match='topic/type mismatch'):
        bag_index.read_raw_state(tmp_path,EXPECTED_COLLECTION_CONTRACT)
    with sqlite3.connect(db) as con:
        con.execute('UPDATE topics SET name=? WHERE id=1',('/camera_left/fmu/out/vehicle_local_position_v1',))
        con.execute('DELETE FROM messages WHERE id=1')
    with pytest.raises(ValueError,match='counts differ'):
        bag_index.read_raw_state(tmp_path,EXPECTED_COLLECTION_CONTRACT)


def test_px4_before_first_clock_keeps_context_unavailable(tmp_path,monkeypatch):
    make_raw_attempt(tmp_path,monkeypatch)
    db=tmp_path/'raw_images_or_lossless_bag/px4_target/px4_target_0.db3'
    with sqlite3.connect(db) as con:con.execute('UPDATE messages SET timestamp=50')
    target=[r for r in bag_index.read_raw_state(tmp_path,EXPECTED_COLLECTION_CONTRACT) if r.get('device_id')=='target']
    assert len(target)==3
    assert all(r['latest_clock_timestamp_ns'] is None and r['simulation_epoch'] is None for r in target)
    assert all(r['source_timestamp_us'] is not None and r['simulation_timestamp_ns'] is None for r in target)


def test_raw_state_epoch_reset_does_not_drop_gt_or_invent_cross_epoch_rate(tmp_path):
    from test_stereo_v1_1_state_recorder import _gt
    writer=StateRecordWriter(tmp_path,EXPECTED_COLLECTION_CONTRACT)
    writer.record_clock(1_000_000_000,10);writer.record_gt(_gt(1_000_000_000),11)
    writer.record_clock(20_000_000,12);writer.record_gt(_gt(20_000_000),13)
    result=writer.close()
    gt=[json.loads(l) for l in (tmp_path/'ground_truth.jsonl').read_text().splitlines()]
    assert [r['simulation_epoch'] for r in gt]==[0,1]
    assert result['gt_source_duration_ns'] is None and result['gt_observed_hz'] is None
