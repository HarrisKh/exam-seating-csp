"""Experiment 2 (Member B): heuristic ablation for backtracking.

Question: how much does each technique (MRV, degree, LCV, forward checking)
help plain backtracking, and when?

Setup
-----
- 150 students, 10 rooms (instructor minimum), 5 seeds per setting.
- Students are listed grouped by course, the way real roll-number lists are.
  (With a random mix of courses, plain backtracking gets lucky because two
  consecutive students rarely share a course.)
- Difficulty knob = room utilization (how full the halls are).
- Two neighbourhood rules:
    "4-nbr": front/back/left/right, 3 courses
    "8-nbr": also diagonals (stricter anti-cheating rule), 5 courses

Run from the repo root:  python -m experiments.ablation
"""

import csv
import os

import matplotlib.pyplot as plt
import pandas as pd

from src.backtracking import SOLVERS
from src.evaluate import FIELDS, run_one
from src.generator import generate_dataset
from src.model import Problem

OUT_DIR = "results"
CSV_PATH = os.path.join(OUT_DIR, "ablation.csv")
TIME_LIMIT = 5          # seconds per run; a run that hits it counts as failed
SEEDS = range(5)
UTILIZATIONS = [0.6, 0.75, 0.85, 0.95]
SETTINGS = [
    {"label": "4-nbr", "diagonal": False, "n_courses": 3},
    {"label": "8-nbr", "diagonal": True, "n_courses": 5},
]
ORDER = ["bt_plain", "bt_fc", "bt_mrv", "bt_mrv_degree", "bt_mrv_degree_lcv", "bt_full"]
# distinct markers/line styles so overlapping lines stay visible
STYLES = {
    "bt_plain": ("o", "-"),
    "bt_fc": ("x", "--"),
    "bt_mrv": ("s", ":"),
    "bt_mrv_degree": ("^", "-"),
    "bt_mrv_degree_lcv": ("D", "--"),
    "bt_full": ("*", "-"),
}
LABELS = {
    "bt_plain": "Plain",
    "bt_fc": "FC only",
    "bt_mrv": "MRV",
    "bt_mrv_degree": "MRV+Degree",
    "bt_mrv_degree_lcv": "MRV+Degree+LCV",
    "bt_full": "MRV+Degree+LCV+FC",
}


def build_problem(setting, utilization, seed):
    data = generate_dataset(n_students=150, n_rooms=10, n_courses=setting["n_courses"],
                            utilization=utilization, seed=seed)
    data["diagonal"] = setting["diagonal"]
    data["students"].sort(key=lambda s: (s["course"], s["id"]))   # roll-list order
    return Problem.from_dict(data)


def run():
    os.makedirs(OUT_DIR, exist_ok=True)
    fields = ["setting", "target_util"] + FIELDS
    with open(CSV_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for setting in SETTINGS:
            for u in UTILIZATIONS:
                for seed in SEEDS:
                    problem = build_problem(setting, u, seed)
                    for name in ORDER:
                        row = run_one(name, SOLVERS[name], problem, seed,
                                      setting["n_courses"], TIME_LIMIT)
                        row["setting"] = setting["label"]
                        row["target_util"] = u
                        writer.writerow(row)
                        f.flush()
                        print(setting["label"], u, "seed", seed, name, "->",
                              row["solved"], row["time_s"], "s", row["nodes"], "nodes")


def summarize():
    df = pd.read_csv(CSV_PATH)

    summary = df.groupby(["setting", "solver", "target_util"]).agg(
        success_rate=("solved", "mean"),
        mean_time_s=("time_s", "mean"),
        median_nodes=("nodes", "median"),
        mean_nodes=("nodes", "mean"),
    ).reset_index()
    summary.to_csv(os.path.join(OUT_DIR, "ablation_summary.csv"), index=False)

    # overall table (all utilizations and both settings pooled) for the report
    overall = df.groupby("solver").agg(
        success_rate=("solved", "mean"),
        mean_time_s=("time_s", "mean"),
        mean_nodes=("nodes", "mean"),
    ).reindex(ORDER)
    overall.index = [LABELS[s] for s in overall.index]
    overall["success_rate"] = (overall["success_rate"] * 100).round(1).astype(str) + "%"
    overall["mean_time_s"] = overall["mean_time_s"].round(3)
    overall["mean_nodes"] = overall["mean_nodes"].round(0).astype(int)
    with open(os.path.join(OUT_DIR, "ablation_overall.md"), "w") as f:
        f.write(overall.to_markdown())
    print(overall.to_string())

    for metric, ylabel, fname, log in [
        ("success_rate", "Success rate", "ablation_success.png", False),
        ("mean_time_s", "Mean time (s, timeout = %ds)" % TIME_LIMIT, "ablation_time.png", True),
        ("mean_nodes", "Mean nodes expanded", "ablation_nodes.png", True),
    ]:
        fig, axes = plt.subplots(1, len(SETTINGS), figsize=(11, 4), sharey=True)
        for ax, setting in zip(axes, SETTINGS):
            part = summary[summary["setting"] == setting["label"]]
            for name in ORDER:
                g = part[part["solver"] == name]
                marker, style = STYLES[name]
                ax.plot(g["target_util"], g[metric], marker=marker, linestyle=style,
                        markersize=7, label=LABELS[name])
            ax.set_title("%s neighbours, %d courses" % (setting["label"], setting["n_courses"]))
            ax.set_xlabel("Room utilization")
            if log:
                ax.set_yscale("log")
        axes[0].set_ylabel(ylabel)
        axes[-1].legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(OUT_DIR, fname), dpi=150)
        plt.close(fig)


if __name__ == "__main__":
    import sys
    if "--plots-only" not in sys.argv:   # re-plot without re-running the solvers
        run()
    summarize()
