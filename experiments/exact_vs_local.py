"""Experiment 3 (Member C): exact backtracking vs local search.

Question: how do exact solvers (plain & full backtracking) compare against
local search (Min-Conflicts & Simulated Annealing) as room utilization rises
from 50% to 95%?

Setup
-----
- 150 students, 10 rooms, 5 seeds per setting, 5s time limit per run.
- Students listed in roll-list order (grouped by course), matching Experiments 1 & 2.
- Utilizations: 0.50, 0.75, 0.90, 0.95.
- Two neighbourhood rules:
    "4-nbr": front/back/left/right, 3 courses
    "8-nbr": also diagonals, 5 courses

Run from the repo root:  python -m experiments.exact_vs_local
Re-plot from CSV only:   python -m experiments.exact_vs_local --plots-only
"""

import csv
import os
import sys

import matplotlib.pyplot as plt
import pandas as pd

from src.backtracking import SOLVERS as BT_SOLVERS
from src.baseline import solve as random_solve
from src.evaluate import FIELDS, run_one
from src.generator import generate_dataset
from src.local_search import SOLVERS as LS_SOLVERS
from src.model import Problem

OUT_DIR = "results"
CSV_PATH = os.path.join(OUT_DIR, "exact_vs_local.csv")
TIME_LIMIT = 5
SEEDS = range(5)
UTILIZATIONS = [0.50, 0.75, 0.90, 0.95]
SETTINGS = [
    {"label": "4-nbr", "diagonal": False, "n_courses": 3},
    {"label": "8-nbr", "diagonal": True, "n_courses": 5},
]

SOLVERS = {
    "random": random_solve,
    "bt_plain": BT_SOLVERS["bt_plain"],
    "bt_full": BT_SOLVERS["bt_full"],
    "ls_min_conflicts": LS_SOLVERS["ls_min_conflicts"],
    "ls_sa": LS_SOLVERS["ls_sa"],
}
ORDER = ["random", "bt_plain", "bt_full", "ls_min_conflicts", "ls_sa"]
STYLES = {
    "random": ("v", ":"),
    "bt_plain": ("o", "--"),
    "bt_full": ("*", "-"),
    "ls_min_conflicts": ("s", "-"),
    "ls_sa": ("D", "--"),
}
LABELS = {
    "random": "Random baseline",
    "bt_plain": "Plain backtracking",
    "bt_full": "Full backtracking (MRV+Deg+LCV+FC)",
    "ls_min_conflicts": "Min-Conflicts (restarts)",
    "ls_sa": "Simulated Annealing",
}


def build_problem(setting, utilization, seed):
    data = generate_dataset(
        n_students=150, n_rooms=10, n_courses=setting["n_courses"],
        utilization=utilization, seed=seed,
    )
    data["diagonal"] = setting["diagonal"]
    data["students"].sort(key=lambda s: (s["course"], s["id"]))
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
                              row["solved"], row["time_s"], "s",
                              row["violations"], "viol", row["nodes"], "nodes")


def summarize():
    df = pd.read_csv(CSV_PATH)

    summary = df.groupby(["setting", "solver", "target_util"]).agg(
        success_rate=("solved", "mean"),
        mean_time_s=("time_s", "mean"),
        mean_violations=("violations", "mean"),
        mean_nodes=("nodes", "mean"),
    ).reset_index()
    summary.to_csv(os.path.join(OUT_DIR, "exact_vs_local_summary.csv"), index=False)

    overall = df.groupby(["setting", "solver"]).agg(
        success_rate=("solved", "mean"),
        mean_time_s=("time_s", "mean"),
        mean_violations=("violations", "mean"),
        mean_nodes=("nodes", "mean"),
    ).reset_index()
    overall["order"] = overall["solver"].map({s: i for i, s in enumerate(ORDER)})
    overall = overall.sort_values(["setting", "order"]).drop(columns=["order"])
    overall["solver"] = overall["solver"].map(LABELS)
    overall["success_rate"] = (overall["success_rate"] * 100).round(1).astype(str) + "%"
    overall["mean_time_s"] = overall["mean_time_s"].round(4)
    overall["mean_violations"] = overall["mean_violations"].round(2)
    overall["mean_nodes"] = overall["mean_nodes"].round(0).astype(int)

    with open(os.path.join(OUT_DIR, "exact_vs_local_table.md"), "w") as f:
        f.write(overall.to_markdown(index=False))
    print("\n" + overall.to_string(index=False))

    for metric, ylabel, fname, log in [
        ("success_rate", "Success rate", "exact_vs_local_success.png", False),
        ("mean_time_s", f"Mean time (s, limit = {TIME_LIMIT}s)", "exact_vs_local_time.png", True),
        ("mean_violations", "Mean violations left", "exact_vs_local_violations.png", False),
    ]:
        fig, axes = plt.subplots(1, len(SETTINGS), figsize=(11.5, 4.2), sharey=True)
        for ax, setting in zip(axes, SETTINGS):
            part = summary[summary["setting"] == setting["label"]]
            for name in ORDER:
                g = part[part["solver"] == name].sort_values("target_util")
                y_vals = g[metric].clip(lower=1e-4) if log else g[metric]
                marker, style = STYLES[name]
                ax.plot(g["target_util"], y_vals, marker=marker, linestyle=style,
                        markersize=7, label=LABELS[name])
            ax.set_title(f"{setting['label']} neighbours, {setting['n_courses']} courses")
            ax.set_xlabel("Room utilization")
            ax.set_xticks(UTILIZATIONS)
            if log:
                ax.set_yscale("log")
        axes[0].set_ylabel(ylabel)
        axes[-1].legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(OUT_DIR, fname), dpi=150)
        plt.close(fig)


if __name__ == "__main__":
    if "--plots-only" not in sys.argv:
        run()
    summarize()
