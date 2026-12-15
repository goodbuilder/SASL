#!/usr/bin/env python3
"""Offline method figures; immutable manifest inputs, no Workstation runtime edits.
NED baseline metres; PX4 body FRD->NED WXYZ attitudes; optical RDF pixels/rays;
output attempt-local baseline-center FRD scalar range/gap in metres.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys
import math
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
PAPER=HERE.parent  # pinned inputs stay in the Korean manuscript folder
ROOT=PAPER.parents[4]
sys.path[:0]=[str(ROOT/'apps'),str(ROOT/'common/python')]
from Workstation.workstation_core.baseline_yaw import quaternion_from_roll_pitch_yaw_deg
from Workstation.workstation_core.calibration import CameraIntrinsics
from Workstation.workstation_core.triangulation import (
    camera_translation_right_in_left_camera,triangulate_pixels_with_pixhawk_mount_attempt,
    rotation_left_from_right_from_body_quaternions,
)
from Workstation.workstation_core.attitude_geometry import rotate_vector_by_quaternion
import numpy as np
import cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Arc

MAIN='pixhawk_rp_gps_baseline_yaw'
COMP='pixhawk_rtk_live'
BLUE,ORANGE,GREEN='#0072B2','#D55E00','#009E73'


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def intrinsics(v):
    return CameraIntrinsics(width=v['width_px'],height=v['height_px'],camera_matrix=v['camera_matrix'],
        distortion_coefficients=v['distortion_coefficients'],reprojection_error_px=v.get('reprojection_error_px',0),image_count=v.get('image_count',0))

def prepare(a):
    return {'a':a,'left_intrinsics':intrinsics(a['intrinsics']['left']),
            'right_intrinsics':intrinsics(a['intrinsics']['right'])}

def poses(a,delta,mode):
    yaw=a['measurement_yaw_selected_deg']
    left=a['left_attitude'];right=a['right_attitude']
    ql=quaternion_from_roll_pitch_yaw_deg(left['roll_deg'],left['pitch_deg'],yaw+(delta if mode=='shared' else 0.))
    qr=quaternion_from_roll_pitch_yaw_deg(right['roll_deg'],right['pitch_deg'],yaw+delta)
    t=camera_translation_right_in_left_camera(baseline_right_in_left_world_m=tuple(a['baseline']['ned_right_from_left_m']),left_body_to_world_q=ql)
    return ql,qr,t

def solve(p,delta=0.,mode='shared'):
    a=p['a'];ql,qr,t=poses(a,delta,mode)
    return triangulate_pixels_with_pixhawk_mount_attempt(
        left_pixel=tuple(a['left_detection']['center_px']),right_pixel=tuple(a['right_detection']['center_px']),
        left_intrinsics=p['left_intrinsics'],right_intrinsics=p['right_intrinsics'],
        left_body_to_world_q=ql,right_body_to_world_q=qr,translation_right_in_left_m=t).result

def write_csv(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--data-root',type=Path,required=True)
    parser.add_argument('--verify-only',action='store_true',help='Recompute checks and sweep without writing artifacts')
    args=parser.parse_args()
    manifest=json.loads((PAPER/'inventory.json').read_text());results=json.loads((PAPER/'analysis_results.json').read_text())
    selected=[]
    for g,prefix in [('8x_zero_image_calibration','A'),('8x_recorded_calibration','B')]:
        ss=sorted([s for s in results['sessions'] if s['group']==g],key=lambda s:s['session'])
        for i,s in enumerate(ss,1):s['id']=f'{prefix}{i:02d}'
        selected.extend(ss)
    pinned={l['path']:l['sha256'] for s in manifest for l in s['logs']}
    cases={'A11':[],'B02':[]};time_rows=[];checks=[]
    for s in selected:
        rel=s['logs'][0]['path'];path=args.data_root/rel
        assert path.resolve().is_relative_to(args.data_root.resolve())
        assert digest(path)==pinned[rel]
        start=None
        with path.open(encoding='utf-8') as f:
            for line in f:
                rec=json.loads(line);out={o['method_id']:o for o in rec['outcomes']}
                a=out[MAIN]['attempt_payload'];stored=out[MAIN]['result']['triangulated'];p=prepare(a)
                assert a['baseline']['baseline_frame']=='ned' and a['baseline']['unit']=='m'
                assert a['baseline']['translation_frame']=='left_camera_rdf'
                assert stored['output_frame']=='baseline_center_frd'
                for side in ['left','right']:
                    att=a[side+'_attitude']
                    assert att['orientation_from_frame']=='px4_frd' and att['orientation_to_frame']=='ned'
                    assert att['quaternion_order']=='wxyz'
                    assert a['intrinsics'][side]['camera_frame']=='camera_optical_rdf'
                zero=solve(p)
                assert zero is not None,'Undefined zero-offset geometry'
                errors={key:abs(getattr(zero,key)-stored[key]) for key in ['range_m','left_depth_m','right_depth_m','closest_gap_m']}
                assert all(v<1e-6 for v in errors.values()),(s['id'],rec['pair_sequence'],errors)
                ql,qr,t=poses(a,0.,'shared')
                assert np.max(np.abs(np.array(t)-a['baseline']['translation_right_in_left_rdf_m']))<1e-8
                checks.append({'session':s['id'],'pair_sequence':rec['pair_sequence'],**errors})
                if s['id'] not in cases:continue
                # Complete session time series; no target track inferred from frame IDs or class labels.
                t0=float(a['created_monotonic_s'])
                if start is None:start=t0
                row={'session':s['id'],'pair_sequence':rec['pair_sequence'],'elapsed_host_attempt_s':t0-start,
                     'selected_yaw_deg':a['measurement_yaw_selected_deg'],
                     'p1_yaw_deg':a['measurement_yaw_p1_reference_deg'],'p2_yaw_deg':a['measurement_yaw_p2_reference_deg'],
                     'p1_yaw_age_s':a['measurement_yaw_p1_age_s'],'p2_yaw_age_s':a['measurement_yaw_p2_age_s'],
                     'class_label':a['left_detection']['class_name']}
                for method,label in [(MAIN,'main'),(COMP,'comparator')]:
                    v=out[method]['result']['triangulated'];row[label+'_range_m']=v['range_m'];row[label+'_forward']=v['left_depth_m']>0 and v['right_depth_m']>0
                time_rows.append(row)
                p.update(sequence=rec['pair_sequence'],zero=zero)
                cases[s['id']].append(p)
        assert digest(path)==pinned[rel]
    assert len(checks)==1381
    # Evaluation-log order need not equal frozen-attempt order. Preserve every
    # point, rebase to the earliest capture, and sort only for display/export.
    for sid in cases:
        earliest=min(r['elapsed_host_attempt_s'] for r in time_rows if r['session']==sid)
        for row in time_rows:
            if row['session']==sid:row['elapsed_host_attempt_s']-=earliest
    time_rows.sort(key=lambda r:(r['session'],r['elapsed_host_attempt_s'],r['pair_sequence']))
    # Independent contract checks: north->east clockwise yaw and correctly changing translation.
    q0=quaternion_from_roll_pitch_yaw_deg(0,0,0);q90=quaternion_from_roll_pitch_yaw_deg(0,0,90)
    assert np.allclose(rotate_vector_by_quaternion((1,0,0),q0),(1,0,0),atol=1e-12)
    assert np.allclose(rotate_vector_by_quaternion((1,0,0),q90),(0,1,0),atol=1e-12)
    for pp in cases['A11'][:1]+cases['B02'][:1]:
        ql0,qr0,t0=poses(pp['a'],0,'shared');ql,qr,t=poses(pp['a'],1,'shared')
        assert np.allclose(rotation_left_from_right_from_body_quaternions(ql0,qr0),rotation_left_from_right_from_body_quaternions(ql,qr),atol=1e-12)
        assert abs(np.linalg.norm(t)-np.linalg.norm(t0))<1e-10
        _,_,tr=poses(pp['a'],1,'right_only');assert np.allclose(tr,t0,atol=1e-12)
        assert abs(solve(pp,0,'right_only').range_m-pp['zero'].range_m)<1e-9
    sweep=[];summary=[]
    # Exploratory +/-2 degrees, not a measured sensor uncertainty distribution.
    deltas=np.round(np.linspace(-2,2,81),8)
    for sid,ps in cases.items():
        fixed=[p for p in ps if p['zero'].left_depth_m>0 and p['zero'].right_depth_m>0]
        for mode in ['shared','right_only']:
            for d in deltas:
                finite=[]
                for p in fixed:
                    v=solve(p,float(d),mode)
                    row={'session':sid,'pair_sequence':p['sequence'],'mode':mode,'yaw_offset_deg':float(d),'baseline_range_m':p['zero'].range_m,
                         'range_m':None,'abs_relative_range_change_pct':None,'left_depth_m':None,'right_depth_m':None,'closest_gap_m':None,'forward':False,'computed':v is not None}
                    if v is not None:
                        row.update(range_m=v.range_m,abs_relative_range_change_pct=100*abs(v.range_m-p['zero'].range_m)/p['zero'].range_m,
                                   left_depth_m=v.left_depth_m,right_depth_m=v.right_depth_m,closest_gap_m=v.closest_gap_m,forward=v.left_depth_m>0 and v.right_depth_m>0)
                        finite.append(row)
                    sweep.append(row)
                values=[r['abs_relative_range_change_pct'] for r in finite];gaps=[r['closest_gap_m'] for r in finite]
                summary.append({'session':sid,'mode':mode,'yaw_offset_deg':float(d),'fixed_baseline_forward_n':len(fixed),'finite_n':len(finite),
                                'forward_n':sum(r['forward'] for r in finite),'range_change_p50_pct':float(np.median(values)) if values else None,
                                'range_change_p10_pct':float(np.quantile(values,.1)) if values else None,
                                'range_change_p90_pct':float(np.quantile(values,.9)) if values else None,'gap_p50_m':float(np.median(gaps)) if gaps else None})
    if args.verify_only:
        print(json.dumps({'zero_replay_n':len(checks),
            'zero_max_errors':{k:max(r[k] for r in checks) for k in ['range_m','left_depth_m','right_depth_m','closest_gap_m']},
            'sweep_computations':len(sweep),'undefined_computations':sum(not r['computed'] for r in sweep),
            'one_degree_rows':[r for r in summary if r['yaw_offset_deg']==1]},ensure_ascii=False,indent=2))
        return
    out=HERE/'figures';out.mkdir(exist_ok=True)
    write_csv(out/'time_series.csv',time_rows);write_csv(out/'yaw_sensitivity.csv',sweep);write_csv(out/'yaw_sensitivity_summary.csv',summary);write_csv(out/'zero_replay_checks.csv',checks)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'pdf.fonttype':42,'svg.fonttype':'none','axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
    def save(fig,name):
        for ext in ['png','pdf','svg']:fig.savefig(out/f'{name}.{ext}',dpi=300,bbox_inches='tight',facecolor='white')
        plt.close(fig)
    # Schematic: N upward, E right, D into page. Positions are illustrative, no surveyed lever arm implied.
    fig,axs=plt.subplots(1,2,figsize=(7.4,3.8),layout='constrained')
    ax=axs[0];ax.set_aspect('equal');ax.set_xlim(-1.1,1.7);ax.set_ylim(-1.1,1.7);ax.axis('off')
    ax.annotate('',xy=(0,1.5),xytext=(0,0),arrowprops={'arrowstyle':'->','color':'#777'});ax.text(0,1.55,'N',ha='center')
    ax.annotate('',xy=(1.55,0),xytext=(0,0),arrowprops={'arrowstyle':'->','color':'#777'});ax.text(1.6,0,'E',va='center')
    ax.scatter([0,1.1],[0,.4],c='black',s=20);ax.text(-.08,-.15,'P1',ha='right');ax.text(1.13,.42,'P2')
    ax.annotate('',xy=(1.1,.4),xytext=(0,0),arrowprops={'arrowstyle':'->','lw':2,'color':'black'})
    ax.text(.95,-.22,'GNSS baseline',ha='center',fontsize=8)
    for origin in [(0.,0.),(1.1,.4)]:
        end=(origin[0]-.38,origin[1]+1.04)
        ax.annotate('',xy=end,xytext=origin,arrowprops={'arrowstyle':'->','color':BLUE,'lw':2})
    ax.text(-.43,1.12,'common yaw ψ',ha='right',color=BLUE,fontsize=9)
    ax.add_patch(Arc((0,0),.9,.9,theta1=20,theta2=90,color='#555'));ax.text(.15,.55,'θb',fontsize=10)
    ax.set_title('(a) Baseline and common forward direction');ax.text(.2,-1.35,'North 0°, clockwise +; D: into the page',ha='center',fontsize=8)
    ax=axs[1];ax.axis('off');ax.set_xlim(0,1);ax.set_ylim(0,1)
    blocks=[(.86,'GNSS baseline → common yaw ψ'),(.63,'same yaw ψ + roll·pitch of each camera'),(.40,'NED baseline → left optical RDF'),(.17,'Per-attempt output at closest-point midpoint\nbaseline_center_frd [F,R,D]\nrelative to estimated optical-origin midpoint')]
    for y,label in blocks:ax.text(.5,y,label,ha='center',va='center',bbox={'boxstyle':'round,pad=.55','facecolor':'#edf5fa','edgecolor':'#668399'},fontsize=8.5)
    for y in [.755,.525,.295]:ax.annotate('',xy=(.5,y-.06),xytext=(.5,y+.06),arrowprops={'arrowstyle':'->','color':'#555'})
    ax.set_title('(b) Computation path using common yaw')
    save(fig,'fig4_method_geometry')
    # Time-series points: no interpolation and no target trajectory line.
    fig,axs=plt.subplots(3,2,figsize=(7.4,6.2),layout='constrained',sharex='col',sharey='row')
    for col,sid in enumerate(cases):
        rows=[r for r in time_rows if r['session']==sid];t=np.array([r['elapsed_host_attempt_s'] for r in rows])
        assert np.all(np.diff(t)>=0)
        for key,color,label in [('selected_yaw_deg',BLUE,'selected yaw'),('p1_yaw_deg',ORANGE,'P1 yaw'),('p2_yaw_deg',GREEN,'P2 yaw')]:
            # These cases do not cross North; retain absolute NED compass degrees.
            vals=np.array([r[key] for r in rows]);assert np.ptp(vals)<180
            axs[0,col].scatter(t,vals,s=5,c=color,label=label)
        for label,color,name in [('main',BLUE,'GPS Yaw 90°'),('comparator',ORANGE,'Pixhawk RTK')]:
            for forward,marker in [(True,'o'),(False,'x')]:
                rr=[r for r in rows if r[label+'_forward']==forward]
                axs[1,col].scatter([r['elapsed_host_attempt_s'] for r in rr],[r[label+'_range_m'] for r in rr],s=9,c=color,marker=marker,label=name if forward else None,alpha=.75)
        axs[1,col].set_yscale('log');axs[0,col].set_title(f'{sid} · all {len(rows)} measurement attempts')
        ages=np.array([max(r['p1_yaw_age_s'],r['p2_yaw_age_s']) for r in rows]);axs[2,col].scatter(t,ages,s=7,c='#555');axs[2,col].axhline(2,ls='--',lw=.8,c=ORANGE);axs[2,col].set_xlabel('Host elapsed time since first attempt (s)')
        for ax in axs[:,col]:ax.grid(alpha=.2)
    axs[0,0].set_ylabel('NED-referenced yaw (°)');axs[1,0].set_ylabel('Recorded range (m, log scale)');axs[2,0].set_ylabel('Larger of two yaw ages (s)')
    axs[0,0].legend(loc='center left',bbox_to_anchor=(.02,.55),fontsize=7);axs[1,0].legend(loc='best',fontsize=7)
    save(fig,'fig5_attempt_timeseries')
    fig,axs=plt.subplots(3,2,figsize=(7.4,6.5),layout='constrained',sharex=True,sharey='row')
    for col,sid in enumerate(cases):
        for mode,color,label in [('shared',BLUE,'common yaw offset +δ'),('right_only',ORANGE,'right-camera yaw only +δ')]:
            ss=[r for r in summary if r['session']==sid and r['mode']==mode];dx=[r['yaw_offset_deg'] for r in ss]
            med=[r['range_change_p50_pct'] for r in ss];p90=[r['range_change_p90_pct'] for r in ss];p10=[r['range_change_p10_pct'] for r in ss]
            axs[0,col].plot(dx,med,c=color,label=label);axs[0,col].fill_between(dx,p10,p90,color=color,alpha=.12)
            axs[1,col].plot(dx,[100*r['forward_n']/r['fixed_baseline_forward_n'] for r in ss],c=color)
            axs[2,col].plot(dx,[r['gap_p50_m'] for r in ss],c=color)
        axs[0,col].set_title(f"{sid} · δ=0 fixed forward sample, n={ss[0]['fixed_baseline_forward_n']}")
        axs[0,col].set_yscale('symlog',linthresh=.1);axs[1,col].set_ylim(-3,103);axs[2,col].set_yscale('symlog',linthresh=.1);axs[2,col].set_xlabel('Injected yaw offset δ (°, exploratory range)')
        for ax in axs[:,col]:ax.axvline(0,c='#555',lw=.7,ls=':');ax.grid(alpha=.2)
    axs[0,0].set_ylabel('|Rδ − R0| / R0 (%)');axs[1,0].set_ylabel('Forward depth in fixed sample (%)');axs[2,0].set_ylabel('Median ray gap (m)')
    axs[0,0].legend(loc='best',fontsize=7)
    save(fig,'fig6_yaw_sensitivity')
    codepaths=['apps/Workstation/workstation_core/triangulation.py','apps/Workstation/workstation_core/baseline_yaw.py','apps/Workstation/workstation_core/attitude_geometry.py','apps/Workstation/workstation_core/calibration.py','apps/Workstation/workstation_core/coordinate_contract.py','common/python/sasl_common/stereo_geometry.py']
    proof={'zero_replay_n':len(checks),'zero_replay_max_absolute_errors':{k:max(r[k] for r in checks) for k in ['range_m','left_depth_m','right_depth_m','closest_gap_m']},
           'code_sha256':{p:digest(ROOT/p) for p in codepaths},'manifest_sha256':digest(PAPER/'inventory.json'),
           'generator_sha256':digest(Path(__file__)),
           'analysis_results_sha256':digest(PAPER/'analysis_results.json'),
           'cases':{sid:{'full_attempt_n':len(ps),'fixed_baseline_forward_n':sum(p['zero'].left_depth_m>0 and p['zero'].right_depth_m>0 for p in ps)} for sid,ps in cases.items()},
           'sweep_offsets_deg':[-2,2,.05],'sweep_computations':len(sweep),'undefined_computations':sum(not r['computed'] for r in sweep),
           'track_identity':'No persistent target track ID in selected attempt detections; ranges plotted as unconnected attempts',
           'runtime_versions':{'python':sys.version.split()[0],'numpy':np.__version__,'opencv':cv2.__version__,'matplotlib':matplotlib.__version__},
           'interpretation':'Exploratory frozen-input perturbation; not GT error, calibrated uncertainty, or runtime method accuracy comparison'}
    (out/'method_figures_provenance.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2))
    print(json.dumps(proof,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
