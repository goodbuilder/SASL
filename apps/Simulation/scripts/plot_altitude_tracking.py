"""Plot the third P0/V0 repetitions from an immutable altitude diagnostic."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    payload = json.loads(args.input.read_text())
    fig, axes = plt.subplots(3, 2, figsize=(13, 9), sharex="col", constrained_layout=True)
    for col, run_id in enumerate(["G0-P0-R03", "G0-V0-R03"]):
        run = next(r for r in payload["runs"] if r["run_id"] == run_id)
        t = [r["elapsed_s"] for r in run["rows"]]
        for key, label, color, style in [("planned_up_m", "Planned", "#243B53", "--"),
                                        ("gt_up_m", "Gazebo GT", "#C65D15", "-"),
                                        ("px4_up_m", "PX4 estimate", "#2676A6", "-")]:
            axes[0,col].plot(t, [r[key] for r in run["rows"]], label=label, color=color, linestyle=style, linewidth=1.5)
        axes[0,col].set_title(run_id)
        axes[0,col].set_ylabel("Height (ENU Up, m)")
        axes[0,col].legend(loc="upper right", fontsize=9)
        for key, label, color in [("gt_minus_plan_m", "GT - planned", "#C65D15"),
                                  ("px4_minus_plan_m", "PX4 - planned", "#2676A6"),
                                  ("px4_minus_gt_m", "PX4 - GT", "#6C7885")]:
            axes[1,col].plot(t, [r[key] for r in run["rows"]], label=label, color=color, linewidth=1.5)
        axes[1,col].axhline(0,color="#A0A8B0",linewidth=.8)
        axes[1,col].set_ylabel("Height difference (m)")
        axes[1,col].legend(loc="upper left",fontsize=9)
        axes[2,col].plot(t,[r["command_down_speed_mps"] for r in run["rows"]],label="Commanded descent",color="#243B53",linestyle="--")
        axes[2,col].plot(t,[r["px4_down_speed_mps"] for r in run["rows"]],label="PX4 reported descent",color="#2676A6")
        axes[2,col].set_ylabel("Down speed (m/s)")
        axes[2,col].set_xlabel("Time since science start (s)")
        axes[2,col].legend(loc="lower center",fontsize=9)
        for ax in axes[:,col]:
            ax.grid(alpha=.2)
            ax.spines[['top','right']].set_visible(False)
    fig.suptitle("Altitude tracking: planned descent exceeds the observed descent speed",fontsize=14)
    fig.supxlabel("GT is interpolated at control time. PX4 is the cached observation at that tick; its acquisition-time offset is unverified.",fontsize=9)
    fig.savefig(args.output,dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
