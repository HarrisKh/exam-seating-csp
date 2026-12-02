import csv
import os
import time

from src.generator import generate_dataset
from src.model import Problem
from src.checker import check

FIELDS = ["solver", "seed", "n_students", "n_rooms", "n_courses", "seats",
          "utilization", "solved", "violations", "clashes", "time_s",
          "nodes", "timed_out"]


def run_one(name, solve_fn, problem, seed, n_courses, time_limit):
    start = time.perf_counter()
    assignment, stats = solve_fn(problem, time_limit=time_limit)
    elapsed = time.perf_counter() - start
    report = check(problem, assignment)
    return {
        "solver": name,
        "seed": seed,
        "n_students": len(problem.students),
        "n_rooms": len(problem.rooms),
        "n_courses": n_courses,
        "seats": len(problem.seats),
        "utilization": round(len(problem.students) / len(problem.seats), 3),
        "solved": report["valid"],
        "violations": report["violations"],
        "clashes": report["clashes"],
        "time_s": round(elapsed, 4),
        "nodes": stats.get("nodes"),
        "timed_out": stats.get("timed_out", False),
    }


def run_experiment(solvers, configs, seeds, out_csv, time_limit=60):
    folder = os.path.dirname(out_csv)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(out_csv, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for cfg in configs:
            for seed in seeds:
                problem = Problem.from_dict(generate_dataset(seed=seed, **cfg))
                for name, fn in solvers.items():
                    row = run_one(name, fn, problem, seed, cfg["n_courses"], time_limit)
                    writer.writerow(row)
                    f.flush()
                    print(name, cfg, "seed", seed, "->", row["solved"], row["time_s"])