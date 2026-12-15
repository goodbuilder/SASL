#!/usr/bin/env python3
"""Generate publication figures; source archive opens are read-only.
Requires matplotlib and NumPy; figure text uses the bundled DejaVu Sans font.
Reads paired ranges in baseline-center FRD metres; never converts frames.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import runpy
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE=Path(__file__).resolve().parent
PAPER=HERE.parent  # pinned inputs stay in the Korean manuscript folder
H=runpy.run_path(str(PAPER.parent/'gnss_baseline_yaw_field_characterization'/'analyze_selected_runs.py'))
MAIN,COMP=H['MAIN_METHOD'],H['COMPARATOR_METHOD']
BLUE,ORANGE='#0072B2','#D55E00'
GROUP_NAME={'A':'Group A (no recorded calibration images)','B':'Group B (recorded calibration images)'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root',type=Path,required=True)
    args=parser.parse_args()
    source=json.loads((PAPER/'analysis_results.json').read_text())
    manifest=json.loads((PAPER/'inventory.json').read_text())
    expected={entry['workbook']:entry['workbook_sha256'] for entry in manifest}
    sessions=[]
    for group,prefix in [('8x_zero_image_calibration','A'),('8x_recorded_calibration','B')]:
        ss=sorted([s for s in source['sessions'] if s['group']==group],key=lambda s:s['session'])
        for i,s in enumerate(ss,1):s['id']=f'{prefix}{i:02d}'
        sessions.extend(ss)
    plt.rcParams.update({'font.family':'DejaVu Sans',
                         'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                         'pdf.fonttype':42,'svg.fonttype':'none','axes.unicode_minus':False})
    out=HERE/'figures';out.mkdir(exist_ok=True)
    paired=[]
    for s in sessions:
        path=args.data_root/s['workbook']
        assert expected.get(s['workbook'])==s['workbook_sha256'], 'Source not pinned by manifest'
        assert path.resolve().is_relative_to(args.data_root.resolve()), 'Source outside archive root'
        assert H['sha256_file'](path)==s['workbook_sha256'], 'Input hash mismatch'
        pairs=H['parse_pair_ranges'](H['read_sheet'](path,'01_거리비교'))
        depths=H['parse_method_depths'](H['read_sheet'](path,'90_Flat'))
        valid=[p for p in pairs if all(depths[m][int(p['pair_sequence'])]['forward_depth'] for m in (MAIN,COMP))]
        assert len(valid)==s['forward_paired_outputs']['n']
        for p in valid:paired.append({'session':s['id'],'group':s['id'][0],**p})
        assert H['sha256_file'](path)==s['workbook_sha256'], 'Input changed'
    assert len(paired)==1108
    assert all(40 < row[key] < 15000 for row in paired for key in ('pixhawk_rtk_m','gps_yaw_90_m')), 'Scatter limits clip a point'
    with (out/'paired_ranges.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['session','group','pair_sequence','pixhawk_rtk_m','gps_yaw_90_m']);w.writeheader();w.writerows(paired)
    y=np.arange(len(sessions));labels=[s['id'] for s in sessions]
    def base(ax):
        ax.set_yticks(y,labels);ax.invert_yaxis();ax.axhline(12.5,color='#9a9a9a',lw=.8,ls=':');ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True)
    def save(fig,name):
        for ext in ['png','pdf','svg']:
            fig.savefig(out/f'{name}.{ext}',dpi=300,bbox_inches='tight',facecolor='white')
        plt.close(fig)
    # Each denominator is the finite workbook pair count, including single-method failures.
    fig,ax=plt.subplots(figsize=(7.4,5.8),layout='constrained')
    for method,color,offset,label in [(MAIN,BLUE,-.18,'GPS Yaw 90°'),(COMP,ORANGE,.18,'Pixhawk RTK')]:
        n=[s['all_paired_outputs']['n'] for s in sessions]
        counts=[s['depth_outcomes'][method].get('forward',0) for s in sessions]
        vals=[100*c/d for c,d in zip(counts,n)]
        ax.barh(y+offset,vals,height=.32,color=color,label=label)
        for yy,val,c,d in zip(y+offset,vals,counts,n):ax.text(val+1.1,yy,f'{c}/{d}',va='center',fontsize=8)
    base(ax);ax.set_xlim(0,124);ax.set_xticks([0,25,50,75,100]);ax.set_xlabel('Pairs with positive depth in both cameras (%)');ax.set_ylabel('Session (A/B: internal-parameter record groups)')
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1.005),ncol=2,frameon=False,fontsize=9)
    save(fig,'fig1_forward_depth')
    # Every displayed point is the same detection pair for both methods. No fit or CI.
    fig,axs=plt.subplots(1,2,figsize=(7.4,3.8),layout='constrained',sharex=True,sharey=True)
    for group,ax,color in zip(['A','B'],axs,[BLUE,ORANGE]):
        rows=[r for r in paired if r['group']==group]
        ax.scatter([r['pixhawk_rtk_m'] for r in rows],[r['gps_yaw_90_m'] for r in rows],s=9,alpha=.5,color=color,edgecolors='none')
        ax.plot([40,15000],[40,15000],ls='--',color='#555555',lw=.9,label='equal outputs')
        ax.set(xscale='log',yscale='log',xlim=(40,15000),ylim=(40,15000),title=f'{GROUP_NAME[group]}\ncommon positive-depth pairs n={len(rows):,}',xlabel='Pixhawk RTK range (m, log scale)')
        ax.grid(which='major',alpha=.2);ax.set_aspect('equal',adjustable='box');ax.legend(loc='upper left',fontsize=8,frameon=False)
    axs[0].set_ylabel('GPS Yaw 90° range (m, log scale)')
    save(fig,'fig2_paired_ranges')
    # Different denominators are explicitly named in titles/caption.
    fig,axs=plt.subplots(1,2,figsize=(7.4,5.8),layout='constrained',sharey=True)
    for source_key,color,offset,label in [('yaw',BLUE,-.18,'both yaw ages ≤2 s'),('gps',ORANGE,.18,'both GPS ages ≤1 s')]:
        counts=[s['branch_and_timing']['yaw_reference_age_s_at_attempt']['both_within_2s_count'] if source_key=='yaw' else s['both_gps_ages_within_1s_count'] for s in sessions]
        axs[0].barh(y+offset,[100*c/s['log_pair_count'] for c,s in zip(counts,sessions)],height=.32,color=color,label=label)
    base(axs[0]);axs[0].set(xlim=(0,105),xticks=[0,25,50,75,100],xlabel='Condition met among all log records (%)',title='(a) input age since receipt');axs[0].legend(loc='upper center',bbox_to_anchor=(.5,-.16),fontsize=8,ncol=1,frameon=False)
    for method,color,marker,label in [(MAIN,BLUE,'o','GPS Yaw 90°'),(COMP,ORANGE,'s','Pixhawk RTK')]:
        vals=[s['branch_and_timing']['forward_depth_closest_gap_m'][method]['median'] for s in sessions]
        good=[i for i,v in enumerate(vals) if v is not None]
        axs[1].scatter([vals[i] for i in good],good,s=25,c=color,marker=marker,label=label,zorder=3)
    axs[1].set_yticks(y,labels);axs[1].axhline(12.5,color='#9a9a9a',ls=':',lw=.8);axs[1].set(xscale='log',xlim=(.15,40),xlabel='Median ray gap of common positive-depth pairs\n(m, log scale)',title='(b) ray gap diagnostic');axs[1].grid(axis='x',alpha=.2)
    axs[1].text(.2,12,'A13: no common positive-depth pairs',fontsize=8,va='center');axs[1].legend(loc='upper center',bbox_to_anchor=(.5,-.16),fontsize=8,ncol=1,frameon=False)
    save(fig,'fig3_input_and_gap')
    (out/'provenance.json').write_text(json.dumps({'analysis_sha256':hashlib.sha256((PAPER/'analysis_results.json').read_bytes()).hexdigest(),'manifest_sha256':hashlib.sha256((PAPER/'inventory.json').read_bytes()).hexdigest(),'plotted_pairs':len(paired),'group_counts':{g:sum(r['group']==g for r in paired) for g in ['A','B']},'frames':'attempt-local baseline_center_frd scalar range; gap is a scalar distance in metres between closest points in common left-camera optical RDF; host receive ages','workbooks_verified_before_after':len(sessions)},ensure_ascii=False,indent=2))
    print('Generated 3 figures (PNG/PDF/SVG), 1108 paired rows, input hashes unchanged.')

if __name__=='__main__':main()
