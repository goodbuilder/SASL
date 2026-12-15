"""Independent row oracle: optional callback holes do not replace bag GT."""
import json
from pathlib import Path
import pytest
from campaigns.stereo_v1_1 import analysis_inputs as inputs
from campaigns.stereo_v1_1.generate_drone_rtk_observations import _sample_linear
from campaigns.stereo_v1_1.analyze_campaign import _interpolate_rtk

def dump(path,value):path.write_text(json.dumps(value))

@pytest.fixture
def native(tmp_path):
    raw=tmp_path/'raw';attempt=raw/'G0-P0-R01/a03';attempt.mkdir(parents=True)
    rows=[]
    for index in range(601):
        stamp=index*20_000_000
        rows.append({'topic':inputs.GT_TOPIC,'simulation_epoch':3,'source_timestamp_ns':stamp,'simulation_timestamp_ns':stamp,
            'position_frame':'gazebo_world_enu','position_axis_order':'east,north,up','position_world_enu_m':[1+index*.01,-3+index*.02,5-index*.005],
            'orientation_parent_frame':'gazebo_world_enu','orientation_child_frame':'vehicle_reference_link','quaternion_order':'xyzw',
            'orientation_world_from_reference_xyzw':[0.,0.,0.,1.],'reference_link':'vehicle_reference_link',
            'ros_message_type':'geometry_msgs/msg/PoseStamped','original_reference':f'raw_images_or_lossless_bag/state/state_0.db3#message_id={index+1}'})
    path=attempt/'raw_state_index.jsonl';path.write_text(''.join(json.dumps(row)+'\n' for row in rows))
    (attempt/'ground_truth.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in rows[::15]))
    digest=inputs.sha(path);(attempt/'checksums.sha256').write_text(digest+'  raw_state_index.jsonl\n')
    dump(attempt/'dataset_manifest.json',{'evidence':{'artifact_sha256':{'raw_state_index.jsonl':digest},'index_counts':{'state_topic_counts':{inputs.GT_TOPIC:len(rows)}}}})
    slot={'run_id':'G0-P0-R01','collection_contract':{'pipeline_mode':'raw_only','schema_version':'1.1'},'attempts':[{'attempt_id':'a03','recording_path':'G0-P0-R01/a03'}]}
    owner=tmp_path/'analysis/gt';return raw,attempt,slot,owner,rows

def test_authoritative_gt_copies_native_rows_without_conversion_or_resampling(native):
    raw,attempt,slot,owner,rows=native
    sidecar_sha=inputs.sha(attempt/'ground_truth.jsonl')
    path,receipt=inputs.extract_ground_truth_view(attempt,owner/slot['run_id']/'a03')
    saved=[json.loads(line) for line in path.read_text().splitlines()]
    assert saved==rows and receipt['row_count']==601
    assert receipt['resampled'] is False and receipt['coordinate_conversion'] is False
    assert inputs.authoritative_gt_path(raw,slot,owner)==path
    assert inputs.sha(attempt/'ground_truth.jsonl')==sidecar_sha
    assert saved[0]['simulation_epoch']==3 and saved[0]['original_reference'].endswith('message_id=1')

@pytest.mark.parametrize('field,bad',[('resampled',True),('coordinate_conversion',True),('original_references_preserved',False),
    ('row_count',0),('extractor_sha256','older_extractor'),('source_raw_state_index_sha256','wrong'),('source_dataset_manifest_sha256','wrong')])
def test_stale_or_mutated_gt_receipt_cannot_be_reused(native,field,bad):
    raw,attempt,slot,owner,rows=native
    path,receipt=inputs.extract_ground_truth_view(attempt,owner/slot['run_id']/'a03')
    receipt[field]=bad;dump(path.parent/'ground_truth_view.json',receipt)
    with pytest.raises(ValueError):inputs.extract_ground_truth_view(attempt,path.parent)
    with pytest.raises(ValueError):inputs.authoritative_gt_path(raw,slot,owner)


def test_complete_bag_gt_restores_10hz_grid_without_relaxing_gap_rules(native):
    raw,attempt,slot,owner,rows=native
    path,_=inputs.extract_ground_truth_view(attempt,owner/slot['run_id']/'a03')
    full=[json.loads(line) for line in path.read_text().splitlines()]
    sparse=[json.loads(line) for line in (attempt/'ground_truth.jsonl').read_text().splitlines()]
    def rtk(source):
        values=[]
        for stamp in range(0,12_000_000_001,100_000_000):
            position=_sample_linear({3:source},3,stamp)
            if position is not None:values.append({'simulation_epoch':3,'timestamp_ns':stamp,'position_world_enu_m':position,'covariance_world_enu_m2':[[.0004,0,0],[0,.0004,0],[0,0,.0016]]})
        return values
    full_rtk,sparse_rtk=rtk(full),rtk(sparse)
    pairs=[{'simulation_epoch':3,'timestamp_ns':stamp} for stamp in range(0,12_000_000_001,50_000_000)]
    assert len(full_rtk)==121 and len(sparse_rtk)==41
    assert sum(_interpolate_rtk(full_rtk,pair) is not None for pair in pairs)==241
    assert sum(_interpolate_rtk(sparse_rtk,pair) is not None for pair in pairs)==41
    # Original sparse sidecar is not rewritten or populated with synthesized GT.
    assert len((attempt/'ground_truth.jsonl').read_text().splitlines())==41


def test_legacy_ground_truth_sidecar_path_is_retained(native):
    raw,attempt,slot,owner,rows=native
    legacy={**slot,'collection_contract':{}}
    assert inputs.authoritative_gt_path(raw,legacy)==attempt/'ground_truth.jsonl'
