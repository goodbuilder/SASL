#!/usr/bin/env python3
"""Scientific plots from archived-fit evaluation summaries and saved samples."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

METHODS = ('A_rtk_independent', 'B_rtk_joint', 'C_no_drone_rtk_joint')
VARIANTS = ('RPY_IMU', 'YAW_ONLY')
PATHS = ('P0','P1','P2','P3','P4')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', required=True, type=Path)
    parser.add_argument('--analysis-root', required=True, type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    args = parser.parse_args()
    report = json.loads(args.report.read_text())
    args.output_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10, 'axes.spines.top':False,
                         'axes.spines.right':False, 'savefig.dpi':200})
    index = {(pop,g['method'],g['attitude_variant'],g['path_id']):g
             for pop,summary in report['populations'].items() for g in summary['groups']}
    fig,axes = plt.subplots(1,3,figsize=(13,4),constrained_layout=True)
    for ax,method in zip(axes,METHODS):
        for variant,color in zip(VARIANTS,('#167D9A','#D46A30')):
            for pop,style,marker in [('MC100','-','o'),('paper_MC20','--','s')]:
                gs=[index[(pop,method,variant,p)] for p in PATHS]
                ax.plot(PATHS,[g['rmse_m']['mean'] for g in gs],style+marker,color=color,
                        label=f'{variant}; {pop}')
        ax.set(title=f'Method {method[0]}'+(' (zoomed scale)' if not method.startswith('C_') else ' (log scale)'),xlabel='Calibration path',ylabel='Mean run-level 3D RMSE (m)')
        ax.grid(alpha=.2)
        if method.startswith('C_'):ax.set_yscale('log')
    axes[0].legend(fontsize=8)
    fig.suptitle('Reused MC100 calibration; all original V0 science pairs; IMU 0.02°')
    fig.savefig(args.output_dir/'positioning_comparison.png');plt.close(fig)

    fig,axes=plt.subplots(2,4,figsize=(14,7),constrained_layout=True)
    fields=['left_yaw_heading_deg','right_yaw_heading_deg','common_yaw_error_deg','differential_yaw_error_deg']
    labels=['Left yaw','Right yaw','Common yaw (L+R)/2','Differential yaw L-R']
    for i,variant in enumerate(VARIANTS):
        for j,(field,label) in enumerate(zip(fields,labels)):
            ax=axes[i,j]
            for method in METHODS:
                values=[index[('MC100',method,variant,p)]['angle_errors_deg'][field]['rmse'] for p in PATHS]
                ax.plot(PATHS,[v if v and v>0 else np.nan for v in values],'o-',label=method[0])
            ax.set(title=f'{variant}: {label}',ylabel='Realized yaw error RMSE (deg)',xlabel='Calibration path',yscale='log')
            ax.grid(alpha=.2)
    axes[0,0].legend(title='Method')
    fig.suptitle('Actual fitted-angle errors; five flights × 100 sensor-error draws')
    fig.savefig(args.output_dir/'yaw_error_comparison.png');plt.close(fig)

    fig,axes=plt.subplots(2,2,figsize=(11,7),constrained_layout=True)
    for row,variant in enumerate(VARIANTS):
        for method in METHODS:
            groups=[index[('MC100',method,variant,p)] for p in PATHS]
            axes[row,0].plot(PATHS,[g['mean_valid_reconstruction_fraction_failure_inclusive'] for g in groups],'o-',label=method[0])
            axes[row,1].plot(PATHS,[next(x['fraction'] for x in g['target_attainment'] if x['target_m']==2) for g in groups],'o-',label=method[0])
        for ax,label in zip(axes[row],['Mean reconstruction validity','2 m run-RMSE attainment']):
            ax.set(title=f'{variant}: {label}',xlabel='Calibration path',ylabel='Fraction of pairs or runs',ylim=(-.03,1.05))
            ax.grid(alpha=.2)
    axes[0,0].legend(title='Method')
    fig.suptitle('Finite, front-facing reconstruction and positioning accuracy are separate criteria')
    fig.savefig(args.output_dir/'validity_and_target.png');plt.close(fig)

    chosen={(r['method'],r['path']):r for r in report['records']
            if r['variant']=='RPY_IMU' and r['repetition']==3 and r['trial']==35}
    for family,methods,paths in [('rtk',METHODS[:2],PATHS),('no_drone_rtk',METHODS[2:],PATHS)]:
        columns=2
        fig,axes=plt.subplots(3,columns,figsize=(12,8),sharex=True,constrained_layout=True)
        for col in range(columns):
            method=methods[col] if family=='rtk' else methods[0]
            used_paths=paths if family=='rtk' else (PATHS[1:] if col==0 else ('P0',))
            for path in used_paths:
                source=args.analysis_root/chosen[(method,path)]['result_path']
                rows=[json.loads(line) for line in (source.parent/'samples.jsonl').read_text().splitlines()]
                t0=rows[0]['timestamp_ns']
                times=[(r['timestamp_ns']-t0)/1e9 for r in rows]
                for axis in range(3):
                    errors=[r['error_world_enu_m'][axis] if r['error_world_enu_m'] is not None else np.nan for r in rows]
                    axes[axis,col].plot(times,errors,lw=.8,label=path)
            axes[0,col].set_title(f'Method {method[0]}'+(' P0 (separate scale)' if family!='rtk' and col else ''))
            axes[0,col].legend(ncol=5 if family=='rtk' else 4,fontsize=8)
        for axis,label in enumerate(['East error E (m)','North error N (m)','Up error U (m)']):
            for ax in axes[axis]:ax.set_ylabel(label);ax.grid(alpha=.2);ax.axhline(0,color='black',lw=.5)
            if family=='rtk':
                limits=[ax.get_ylim() for ax in axes[axis]]
                for ax in axes[axis]:ax.set_ylim(min(v[0] for v in limits),max(v[1] for v in limits))
        for ax in axes[-1]:ax.set_xlabel('Time from first V0 science pair (s)')
        fig.suptitle('Representative R03 / MC035, RPY_IMU, 0.02°; saved fits reused')
        fig.savefig(args.output_dir/f'time_errors_{family}.png');plt.close(fig)
    print(json.dumps({'plots':5,'output':str(args.output_dir)}))


if __name__=='__main__':main()
