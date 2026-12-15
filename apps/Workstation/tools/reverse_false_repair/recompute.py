"""Offline Reverse=false repair from frozen inputs; no truth/current settings.

Frames: baseline NED metres; body FRD->NED wxyz; optical RDF;
public triangulation baseline-center FRD metres. Originals are immutable.
"""
from pathlib import Path
import sys
from dataclasses import replace
from types import SimpleNamespace
APP = Path(__file__).resolve().parents[2]
REPO = APP.parents[1]
sys.path[:0] = [str(APP.parent), str(REPO/'common/python')]
from Workstation.workstation_core.measurement_attempt import MeasurementAttempt, build_pixhawk_baseline_snapshot
from Workstation.workstation_core.baseline_yaw import select_baseline_yaw, quaternion_from_roll_pitch_yaw_deg
from Workstation.workstation_core.attitude_geometry import relative_attitude
from Workstation.workstation_core.method_evaluation import MethodEvaluationOutcome, _geometry_result_payload
from Workstation.workstation_core.measurement_controller import calculate_measurement_geometry
from Workstation.workstation_core.target_coordinates import target_coordinates_from_attempt
from Workstation.workstation_core.method_result_evidence import derive_method_result

from Workstation.measurement.geometry_resolver import measurement_geometry_hash

METHOD = 'pixhawk_rp_gps_baseline_yaw'

def repair_outcome(record):
    old = MethodEvaluationOutcome.from_mapping(record)
    if old.method_id != METHOD:
        return dict(record)
    a = MeasurementAttempt.from_canonical_payload(old.attempt_payload)
    n,e,_ = a.baseline.ned_right_from_left_m
    selection = select_baseline_yaw(north_m=n,east_m=e,
        p1_yaw_deg=a.left_attitude.yaw_deg,p2_yaw_deg=a.right_attitude.yaw_deg,reverse=False)
    if not selection.ready:
        raise ValueError('Frozen yaw inputs cannot select Auto')
    ql = quaternion_from_roll_pitch_yaw_deg(a.left_attitude.roll_deg,a.left_attitude.pitch_deg,selection.selected_yaw_deg)
    qr = quaternion_from_roll_pitch_yaw_deg(a.right_attitude.roll_deg,a.right_attitude.pitch_deg,selection.selected_yaw_deg)
    rel = relative_attitude(ql,qr)
    baseline = build_pixhawk_baseline_snapshot(left_gps=a.left_gps,right_gps=a.right_gps,
        selected_left_quaternion_wxyz=ql,selected_left_attitude_monotonic_s=a.left_attitude.timestamp_s,
        created_monotonic_s=a.created_monotonic_s,detection_midpoint_monotonic_s=a.detection_midpoint_monotonic_s)
    warnings = tuple(f'baseline yaw branch={selection.selected_offset_deg:+.0f}deg' if w.startswith('baseline yaw branch=') else w for w in a.warnings)
    new = replace(a,baseline=baseline,geometry_left_quaternion_wxyz=ql,geometry_right_quaternion_wxyz=qr,
        relative_roll_deg=rel.roll_deg,relative_pitch_deg=rel.pitch_deg,relative_yaw_deg=rel.yaw_deg,
        measurement_yaw_reverse=False,measurement_yaw_selection_mode=selection.mode,
        measurement_yaw_selected_deg=selection.selected_yaw_deg,measurement_yaw_branch_offset_deg=selection.selected_offset_deg,
        measurement_yaw_alternate_deg=a.measurement_yaw_selected_deg,
        geometry_left_quaternion_wxyz_alternate=a.geometry_left_quaternion_wxyz,
        geometry_right_quaternion_wxyz_alternate=a.geometry_right_quaternion_wxyz,warnings=warnings)
    sources=tuple((k,v.replace("gnss_baseline_yaw_reverse","gnss_baseline_yaw_auto")) for k,v in new.measurement_component_sources)
    status_contract=SimpleNamespace(method_id=new.measurement_method_id,instance_id=new.measurement_method_instance_id,component_sources=sources)
    geometry_hash=measurement_geometry_hash(status_contract,geometry_kind=new.measurement_geometry_kind,intrinsics=new.intrinsics,left_attitude=new.left_attitude,right_attitude=new.right_attitude,left_gps=new.left_gps,right_gps=new.right_gps,geometry_left_quaternion=ql,geometry_right_quaternion=qr,yaw_selection=selection)
    new=replace(new,measurement_component_sources=sources,measurement_geometry_sha256=geometry_hash)
    g = calculate_measurement_geometry(new)
    result = _geometry_result_payload(g)
    result.update(target_coordinates_from_attempt(new.canonical_payload(),None if g.triangulated is None else g.triangulated.source_point_left_rdf_m))
    out_warnings=tuple(g.warnings)
    if g.match is None or g.triangulated is None or g.estimate is None:
        status='BLOCKED'; reasons=(str(g.triangulation_reason or 'geometry_unavailable'),)
    else:
        out_warnings=tuple(dict.fromkeys((*out_warnings,*g.estimate.warnings)))
        status='ESTIMATED' if out_warnings else 'VALID'; reasons=()
    updated=replace(old,attempt_payload=new.canonical_payload(),attempt_sha256=new.canonical_sha256(),
        geometry_sha256=geometry_hash,result=result,status=status,reasons=reasons,warnings=out_warnings)
    output=dict(record)
    output.update(updated.to_record())
    if 'recorded_geometry' in record:
        output['recorded_geometry']=derive_method_result(output)
    return output
