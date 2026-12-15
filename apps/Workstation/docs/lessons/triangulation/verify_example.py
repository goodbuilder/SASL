"""Run unrectified synthetic observations through the real Workstation entry point."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
REPOSITORY = PROJECT.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(REPOSITORY / 'apps'), str(REPOSITORY / 'common/python')]
from Workstation.workstation_core.calibration import CameraIntrinsics
from Workstation.workstation_core.triangulation import normalized_ray_from_pixel, triangulate_pixels_with_relative_pose_attempt
from sasl_common.stereo_geometry import triangulate_rays, normalize_vector, GEOMETRY_POLICY_DIAGNOSTIC_SIGNED_DEPTH

TRUTH = (1.0, 2.0, 10.0)
LEFT = {'fx': 900.0, 'fy': 900.0, 'cx': 320.0, 'cy': 240.0, 'width': 640, 'height': 480}
RIGHT = {**LEFT, 'fx': 430.0, 'fy': 430.0}
BASE_R = [[0.8, 0.0, -0.6], [0.0, 1.0, 0.0], [0.6, 0.0, 0.8]]


def dot(a, b): return sum(x*y for x,y in zip(a,b))
def mv(r, p): return [dot(row,p) for row in r]
def tr(r): return [list(row) for row in zip(*r)]
def mm(a, b): return [[dot(row,col) for col in zip(*b)] for row in a]
def rx(deg):
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg)); return [[1,0,0],[0,c,-s],[0,s,c]]
def ry(deg):
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg)); return [[c,0,s],[0,1,0],[-s,0,c]]
def rz(deg):
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg)); return [[c,-s,0],[s,c,0],[0,0,1]]
def project(p,k): return [k['fx']*p[0]/p[2]+k['cx'],k['fy']*p[1]/p[2]+k['cy']]
def intrinsics(k): return CameraIntrinsics(k['width'],k['height'],[[k['fx'],0,k['cx']],[0,k['fy'],k['cy']],[0,0,1]],[0.0]*5,0.0,0)


def make_observation(preset='basic',turn=0,roll=0,noise=0):
    spatial=preset=='spatial'
    c=[2.0,-1.0,0.5] if spatial else [2.0,0.0,0.0]
    base=mm(mm(ry(-20),rx(-10)),rz(-12)) if spatial else BASE_R
    r=mm(base,mm(ry(turn),rz(roll)))
    local=mv(tr(r),[p-o for p,o in zip(TRUTH,c)])
    right=project(local,RIGHT)
    return {'leftPixel':project(TRUTH,LEFT),'rightPixel':[right[0],right[1]+noise],'leftK':LEFT,'rightK':RIGHT,'R':r,'C':c}


def main():
    definitions=[
        ('default_unaligned',make_observation(),TRUTH),
        ('right_v_plus4',make_observation(noise=4),None),
        ('spatial_pose',make_observation('spatial'),TRUTH),
        ('spatial_v_plus4',make_observation('spatial',noise=4),None),
        ('turn25_roll15',make_observation(turn=25,roll=15),TRUTH),
        ('turn12_roll_minus15_noise6',make_observation(turn=12,roll=-15,noise=6),None),
        ('spatial_turn25_roll15_noise_minus6',make_observation('spatial',turn=25,roll=15,noise=-6),None),
    ]
    parallel=make_observation()
    parallel['leftPixel']=project([-1,0,5],LEFT)
    parallel['rightPixel']=project(mv(tr(BASE_R),[-1,0,5]),RIGHT)
    definitions.append(('parallel_directions',parallel,None))
    wrong=make_observation(); wrong['R']=tr(wrong['R'])
    definitions.append(('incorrect_R_transpose',wrong,None))
    zero=make_observation(); zero['C']=[0,0,0]
    definitions.append(('zero_baseline',zero,None))
    equal=make_observation(); equal['leftK']=RIGHT; equal['leftPixel']=project(TRUTH,RIGHT)
    definitions.append(('equal_K_still_unaligned',equal,TRUTH))
    outside=make_observation('spatial'); outside['R']=mm(mm(ry(-20),rx(10)),rz(-12))
    outside['rightPixel']=project(mv(tr(outside['R']),[p-o for p,o in zip(TRUTH,outside['C'])]),RIGHT)
    definitions.append(('out_of_raster_boundary',outside,TRUTH))
    axial=make_observation(); axial['C']=[0,0,2]; axial['R']=[[1,0,0],[0,1,0],[0,0,1]]
    axial['leftPixel']=[410,330]; axial['rightPixel']=[449,369]
    definitions.append(('rdf_solution_public_axes_undefined',axial,(0.3,0.3,3.0)))
    records=[]
    for name,inputs,known_answer in definitions:
        attempt=triangulate_pixels_with_relative_pose_attempt(
            left_pixel=tuple(inputs['leftPixel']),right_pixel=tuple(inputs['rightPixel']),
            left_intrinsics=intrinsics(inputs['leftK']),right_intrinsics=intrinsics(inputs['rightK']),
            rotation_right_to_left=inputs['R'],translation_right_in_left_m=tuple(inputs['C']),
        )
        result=attempt.result
        record={'case':name,'inputs':inputs,'known_answer_left_rdf_m':known_answer,'reason':attempt.reason,
                'inside_raster':all(0<=p[0]<k['width'] and 0<=p[1]<k['height'] for p,k in ((inputs['leftPixel'],inputs['leftK']),(inputs['rightPixel'],inputs['rightK']))),
                'left_unit_ray':normalized_ray_from_pixel(*inputs['leftPixel'],intrinsics(inputs['leftK'])),
                'right_local_unit_ray':normalized_ray_from_pixel(*inputs['rightPixel'],intrinsics(inputs['rightK']))}
        if result is None:
            assert (name=='parallel_directions' and attempt.reason=='rank_deficient') or (name=='zero_baseline' and attempt.reason=='zero_baseline') or (name=='rdf_solution_public_axes_undefined' and attempt.reason=='baseline_center_transform_error'),(name,attempt.reason)
            record['program']=None
            if name=='rdf_solution_public_axes_undefined':
                kernel=triangulate_rays(right_origin_left_rdf_m=inputs['C'],left_ray_left_rdf=record['left_unit_ray'],right_ray_left_rdf=normalize_vector(mv(inputs['R'],record['right_local_unit_ray'])),geometry_policy=GEOMETRY_POLICY_DIAGNOSTIC_SIGNED_DEPTH)
                assert kernel.result is not None
                point=kernel.result.point_left_rdf_m
                assert all(math.isclose(a,b,abs_tol=1e-10) for a,b in zip(point,known_answer))
                record['kernel_only']={'point_left_rdf_m':point,'qL_left_rdf_m':kernel.result.point_on_left_ray_rdf_m,'qR_left_rdf_m':kernel.result.point_on_right_ray_rdf_m,'gap_m':kernel.result.closest_gap_m}
        else:
            if known_answer:
                assert all(math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10) for a,b in zip(result.source_point_left_rdf_m,known_answer)),name
                assert result.closest_gap_m<1e-10,name
            record['program']={
                'point_left_rdf_m':result.source_point_left_rdf_m,'point_baseline_center_frd_m':result.point_m,
                'qL_left_rdf_m':result.source_point_on_left_ray_left_rdf_m,'qR_left_rdf_m':result.source_point_on_right_ray_left_rdf_m,
                'gap_m':result.closest_gap_m,'range_m':result.range_m,'s_m':result.left_depth_m,'t_m':result.right_depth_m,
                'angle_deg':result.ray_angle_deg,'output_frame':result.output_frame,
            }
        records.append(record)
    sources=[PROJECT/'workstation_core/triangulation.py',PROJECT/'workstation_core/calibration.py',REPOSITORY/'common/python/sasl_common/stereo_geometry.py']
    evidence={
        'verified_at_utc':datetime.now(timezone.utc).isoformat(),'entry_point':'triangulate_pixels_with_relative_pose_attempt',
        'scope':'Synthetic unrectified observations, zero distortion. Not field accuracy, calibration, synchronization or learner-understanding validation.',
        'construction':'Known P creates observations and verifies exact cases. Only original pixels, K_L,K_R,R_left_from_right,C_right_in_left are passed into triangulation.',
        'contracts':{'pixels':'u right,v down;px','common':'left optical RDF [Right,Down,Forward];m','R':'right optical RDF to left optical RDF;column vectors','C':'right optical center expressed in left optical RDF;m;not OpenCV T','public':'baseline-center FRD [Forward,Right,Down];m','parameters':'s,t signed metres along unit directions;not forward Z'},
        'case_count':len(records),'cases':records,'sources':[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sources],
        'limitations':['No nonzero distortion case is executed.','The wrong-R case is intentionally invalid.','The out-of-raster case is not a valid visible observation even if the low-level solver computes it.','Undefined outcomes are preserved.'],
    }
    output=Path(__file__).with_name('evidence.json')
    output.write_text(json.dumps(evidence,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'real_cases':len(records),'default_point':records[0]['program']['point_left_rdf_m'],'skew_gap_m':records[1]['program']['gap_m'],'undefined_cases':[(r['case'],r['reason']) for r in records if r['program'] is None],'output':str(output)},ensure_ascii=False))


if __name__=='__main__': main()
