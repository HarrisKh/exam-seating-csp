"""Experiment 1 (Member A): scaling.

Question: how do time, nodes and success rate change as the problem grows
from 50 to 300 students?

Setup
-----
- 3 courses, halls 85% full, rooms scaled with students (about 15 students per room).
- Students are listed grouped by course, like a real roll-number list
  (same setup as the heuristic ablation, so the two experiments are comparable).
- 5 seeds per size, 5 seconds per run; a run that hits the limit counts as failed.

Run from the repo root:  python -m experiments.scaling
"""

import csv
import os

import matplotlib.pyplot as plt
import pandas as pd

from src.backtracking import SOLVERS as BT_SOLVERS
from src.baseline import solve as random_solve
from src.evaluate import FIELDS, run_one
from src.generator import generate_dataset
from src.model import Problem

OUT_DIR = "results"
CSV_PATH = os.path.join(OUT_DIR, "scaling.csv")
TIME_LIMIT = 5
SEEDS = range(5)
SIZES = [50, 100, 150, 300]
N_COURSES = 3
UTILIZATION = 0.85

SOLVERS = {
    "random": random_solve,
    "bt_plain": BT_SOLVERS["bt_plain"],
    "bt_mrv_degree_lcv": BT_SOLVERS["bt_mrv_degree_lcv"],
    "bt_full": BT_SOLVERS["bt_full"],
}

# Member C's local search solvers (Min-Conflicts and Simulated Annealing).
try:
    from src.local_search import SOLVERS as LS_SOLVERS
    SOLVERS.update(LS_SOLVERS)
except ImportError:
    pass

LABELS = {
    "random": "Random baseline",
    "bt_plain": "Plain backtracking",
    "bt_mrv_degree_lcv": "MRV+Degree+LCV",
    "bt_full": "Full (MRV+Degree+LCV+FC)",
    "ls_min_conflicts": "Min-Conflicts (restarts)",
    "ls_sa": "Simulated Annealing",
}


def build_problem(n_students, seed):
    data = generate_dataset(n_students=n_students, n_rooms=max(3, n_students // 15),
                            n_courses=N_COURSES, utilization=UTILIZATION, seed=seed)
    data["students"].sort(key=lambda s: (s["course"], s["id"]))   # roll-list order
    return Problem.from_dict(data)


def run():
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(CSV_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for n in SIZES:
            for seed in SEEDS:
                problem = build_problem(n, seed)
                for name, fn in SOLVERS.items():
                    row = run_one(name, fn, problem, seed, N_COURSES, TIME_LIMIT)
                    writer.writerow(row)
                    f.flush()
                    print(n, "students, seed", seed, name, "->",
                          row["solved"], row["time_s"], "s", row["nodes"], "nodes")


def summarize():
    df = pd.read_csv(CSV_PATH)
    summary = df.groupby(["solver", "n_students"]).agg(
        success_rate=("solved", "mean"),
        mean_time_s=("time_s", "mean"),
        mean_nodes=("nodes", "mean"),
        mean_violations=("violations", "mean"),
    ).reset_index()
    summary.to_csv(os.path.join(OUT_DIR, "scaling_summary.csv"), index=False)

    table = summary.copy()
    table["solver"] = table["solver"].map(LABELS)
    table["success_rate"] = (table["success_rate"] * 100).round(0).astype(int).astype(str) + "%"
    table["mean_time_s"] = table["mean_time_s"].round(3)
    table["mean_nodes"] = table["mean_nodes"].round(0)
    table["mean_violations"] = table["mean_violations"].round(1)
    with open(os.path.join(OUT_DIR, "scaling.md"), "w") as f:
        f.write(table.to_markdown(index=False))
    print(table.to_string(index=False))

    for metric, ylabel, fname, log in [
        ("success_rate", "Success rate", "scaling_success.png", False),
        ("mean_time_s", "Mean time (s, limit = %ds)" % TIME_LIMIT, "scaling_time_s.png", True),
        ("mean_nodes", "Mean nodes expanded", "scaling_nodes.png", True),
    ]:
        plt.figure(figsize=(6, 4))
        for name in SOLVERS:
            g = summary[summary["solver"] == name]
            if metric == "mean_nodes" and name == "random":
                continue   # the random baseline does no search
            plt.plot(g["n_students"], g[metric], marker="o", label=LABELS[name])
        plt.xlabel("Number of students")
        plt.ylabel(ylabel)
        if log:
            plt.yscale("log")
        plt.legend(fontsize=8)
        plt.tight_layout()
        plt.savefig(os.path.join(OUT_DIR, fname), dpi=150)
        plt.close()


if __name__ == "__main__":
    import sys
    if "--plots-only" not in sys.argv:
        run()
    summarize()