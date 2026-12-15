"""Scientific plot of the paired development descent-limit flights."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path);parser.add_argument("output",type=Path)
    args=parser.parse_args();payload=json.loads(args.input.read_text())
    fig,axes=plt.subplots(3,2,figsize=(13,9),sharex="col",constrained_layout=True)
    for col,path in enumerate(["P0","V0"]):
        runs=[r for r in payload['runs'] if r['path_id']==path]
        base=runs[0];t=[r['elapsed_s'] for r in base['rows']]
        axes[0,col].plot(t,[r['planned_up_m'] for r in base['rows']],color='#243B53',linestyle='--',label='Planned')
        axes[2,col].plot(t,[r['command_down_speed_mps'] for r in base['rows']],color='#243B53',linestyle='--',label='Commanded descent')
        for run,color in zip(runs,['#C65D15','#007F7B']):
            x=[r['elapsed_s'] for r in run['rows']];label=f"Limit {run['observed_limit_mps']:.1f} m/s"
            axes[0,col].plot(x,[r['gt_up_m'] for r in run['rows']],color=color,label=label)
            axes[1,col].plot(x,[r['gt_minus_plan_m'] for r in run['rows']],color=color,
                label=f"{label}: RMSE {run['stats']['gt_minus_plan_m']['rmse_m']:.3f} m")
            axes[2,col].plot(x,[r['px4_down_speed_mps'] for r in run['rows']],color=color,label=label)
        axes[0,col].set_title(path)
        axes[0,col].set_ylabel('Actual height (ENU Up, m)')
        axes[1,col].set_ylabel('Actual - planned height (m)')
        axes[2,col].set_ylabel('Down speed (m/s)');axes[2,col].set_xlabel('Time since science start (s)')
        for ax in axes[:,col]:
            ax.grid(alpha=.2);ax.spines[['top','right']].set_visible(False);ax.legend(fontsize=9)
    fig.suptitle('Development flights: descent limit 1.5 versus 2.0 m/s',fontsize=14)
    fig.supxlabel('One flight per condition. Same reference, requested seed and current source. GT interpolated at control time; PX4 speed is cached telemetry.',fontsize=9)
    fig.savefig(args.output,dpi=160);plt.close(fig)


if __name__=='__main__':main()
