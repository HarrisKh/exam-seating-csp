"""Interactive / CLI demo for the exam seating CSP (Member C).

Runs Random Baseline, Exact Backtracking (bt_full), Min-Conflicts, and
Simulated Annealing on either `data/base_150.json` or a generated dataset,
verifies every output with `src.checker.check()`, prints a comparison table,
and saves seating-grid PNGs via `src.visualize.plot_seating()`.

Run from the repo root:
    python demo.py
    python demo.py --utilization 0.85 --courses 4 --diagonal
"""

import argparse
import os
import time

from tabulate import tabulate

from src.backtracking import solve_full
from src.baseline import solve as solve_random
from src.checker import check
from src.generator import generate_dataset
from src.local_search import solve_min_conflicts, solve_simulated_annealing
from src.model import Problem
from src.visualize import plot_seating


def build_demo_problem(args):
    """Load data/base_150.json by default or generate a custom instance."""
    if args.custom:
        data = generate_dataset(
            n_students=args.students,
            n_rooms=args.rooms,
            n_courses=args.courses,
            utilization=args.utilization,
            seed=args.seed,
        )
        data["diagonal"] = args.diagonal
        data["students"].sort(key=lambda s: (s["course"], s["id"]))
        return Problem.from_dict(data), (
            f"custom ({args.students} students, {args.rooms} rooms, "
            f"{args.courses} courses, util={args.utilization}, diag={args.diagonal})"
        )
    return Problem.load(args.data), args.data


def main():
    parser = argparse.ArgumentParser(description="Exam Seating CSP Demo (Member C)")
    parser.add_argument("--data", default="data/base_150.json", help="Path to JSON dataset")
    parser.add_argument("--custom", action="store_true", help="Generate a custom problem instead of loading --data")
    parser.add_argument("--students", type=int, default=150)
    parser.add_argument("--rooms", type=int, default=10)
    parser.add_argument("--courses", type=int, default=5)
    parser.add_argument("--utilization", type=float, default=0.85)
    parser.add_argument("--diagonal", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--time-limit", type=float, default=10.0)
    parser.add_argument("--out-dir", default="results")
    args = parser.parse_args()

    problem, label = build_demo_problem(args)
    print(f"Problem: {label}")
    print(f"Students: {len(problem.students)}, Rooms: {len(problem.rooms)}, "
          f"Seats: {len(problem.seats)}, Courses: {len(problem.courses)}, "
          f"Diagonal: {problem.diagonal}\n")

    solvers = [
        ("Random baseline", solve_random),
        ("Exact (MRV+Deg+LCV+FC)", solve_full),
        ("Local Search (Min-Conflicts)", solve_min_conflicts),
        ("Local Search (Sim. Annealing)", solve_simulated_annealing),
    ]

    rows = []
    plans = {}
    for name, fn in solvers:
        t0 = time.perf_counter()
        assignment, stats = fn(problem, time_limit=args.time_limit)
        elapsed = time.perf_counter() - t0
        report = check(problem, assignment)
        plans[name] = assignment
        rows.append([
            name,
            "PASS" if report["valid"] else "FAIL",
            report["clashes"],
            report["violations"],
            f"{elapsed:.4f}s",
            stats.get("nodes", 0),
            stats.get("timed_out", False),
        ])

    print(tabulate(
        rows,
        headers=["Solver", "Valid?", "Clashes", "Violations", "Time", "Nodes/Steps", "Timed out"],
        tablefmt="github",
    ))

    os.makedirs(args.out_dir, exist_ok=True)
    rand_png = os.path.join(args.out_dir, "demo_random.png")
    ls_png = os.path.join(args.out_dir, "demo_local_search.png")
    plot_seating(problem, plans["Random baseline"], title="Random Baseline", out_path=rand_png)
    plot_seating(problem, plans["Local Search (Min-Conflicts)"], title="Local Search (Min-Conflicts)", out_path=ls_png)
    print(f"\nSaved seating plans:\n  - {rand_png}\n  - {ls_png}")


if __name__ == "__main__":
    main()
