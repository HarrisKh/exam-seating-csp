# Experiment 3 – Exact vs Local Search (Member C)

Run with `python -m experiments.exact_vs_local`. Re-draw plots from the saved CSV with `python -m experiments.exact_vs_local --plots-only`.

## Methods: Local Search (`src/local_search.py`)

Unlike backtracking, which assigns one student at a time and undoes choices on dead ends, local search starts from a **complete random assignment** of all students to distinct seats and iteratively repairs adjacent same-course clashes:

1. **Min-Conflicts with Random Restarts (`ls_min_conflicts`, default `solve`)**:
   - At each step, selects a student who currently has at least one same-course neighbor.
   - Evaluates moving that student to an empty seat or swapping seats with a student of a different course (critical at 90–95% utilization where empty seats are scarce).
   - Picks a lowest-conflict move (breaking ties randomly so sideways walks can escape plateaus) and restarts from a fresh random assignment if progress stalls.
2. **Simulated Annealing (`ls_sa`)**:
   - Proposes an empty-seat move or two-student swap (85% focused on conflicting students, 15% uniform across all students).
   - Accepts all improving/equal moves (`delta <= 0`) and occasionally accepts uphill moves with probability `exp(-delta / T)` while cooling temperature `T` geometrically (reheating if cooled before reaching 0 clashes).

Both solvers track the lowest-clash seating plan seen and return it cleanly if `time_limit` expires (`timed_out=True`).

## Setup

| Item | Value |
|---|---|
| Students / rooms | 150 / 10 (roll-list order grouped by course) |
| Neighbour rules | **4-nbr**: front, back, left, right (3 courses) · **8-nbr**: diagonals too (5 courses) |
| Utilization levels | 0.50, 0.75, 0.90, 0.95 |
| Seeds / Time limit | 5 seeds per setting (20 runs per solver per setting) · 5 s limit |

## Overall Results (20 problems per solver per setting)

| Setting | Solver | Success | Mean time (s) | Mean violations | Mean nodes / steps |
|:--|:--|--:|--:|--:|--:|
| 4-nbr | Random baseline | 0.0% | 0.0002 | 49.45 | 0 |
| 4-nbr | Plain backtracking | 60.0% | 2.0079 | 1.30 | 18,910 |
| 4-nbr | Full backtracking (MRV+Deg+LCV+FC) | **100.0%** | 0.1080 | 0.00 | 150 |
| 4-nbr | Min-Conflicts (restarts) | **100.0%** | 0.0212 | 0.00 | **25** |
| 4-nbr | Simulated Annealing | **100.0%** | **0.0090** | 0.00 | 321 |
| 8-nbr | Random baseline | 0.0% | 0.0001 | 51.65 | 0 |
| 8-nbr | Plain backtracking | 45.0% | 2.7536 | 3.70 | 23,206 |
| 8-nbr | Full backtracking (MRV+Deg+LCV+FC) | **100.0%** | 0.0946 | 0.00 | 150 |
| 8-nbr | Min-Conflicts (restarts) | **100.0%** | **0.0160** | 0.00 | **28** |
| 8-nbr | Simulated Annealing | **100.0%** | 0.0189 | 0.00 | 720 |

Plots: `exact_vs_local_success.png`, `exact_vs_local_time.png`, `exact_vs_local_violations.png`. Per-utilization breakdown is in `exact_vs_local_summary.csv`.

## Interpretation

1. **Local search solves every tested instance much faster than full backtracking.** Both `ls_min_conflicts` and `ls_sa` achieve **100% success** across 50%, 75%, 90%, and 95% utilization in both 4-nbr and 8-nbr settings, running roughly **5×–12× faster** than `bt_full` (`0.009–0.021s` vs `0.095–0.108s`).
2. **Roll-list ordering hurts plain backtracking, not local search.** Plain backtracking fails frequently once utilization reaches 75%–95% (40%–80% failure at 0.90–0.95) because it inherits the grouped roll-list order, whereas local search starts from a randomized full seating plan and repairs the few remaining clashes locally.
3. **Min-Conflicts vs Simulated Annealing trade-off.** Min-Conflicts needs very few steps (25–28 iterations on average) because each step evaluates multiple candidates to find the best repair. Simulated Annealing takes more iterations (321 in 4-nbr, 720 in 8-nbr) because each step only tests one random proposal, making individual steps ultra-cheap (fastest overall in 4-nbr at `0.0090s`, slightly slower than Min-Conflicts in the tighter 8-nbr setting).

## Limitations

- **Incomplete search (cannot prove impossibility):** Unlike backtracking, local search can never *prove* an instance has no valid seating plan. On an impossible problem (e.g., too many students from one course), local search keeps repairing until `time_limit` expires and returns its best near-valid plan (`violations > 0`, `timed_out=True`).
- **Anytime anytime-partial vs full assignment:** When backtracking times out it returns a partial clash-free plan (unassigned students); when local search times out it seats all students but leaves a small number of clashes.
- **Stochasticity:** Results depend on the random seed, unlike `bt_full` which is deterministic.

## Demo & Visualization (`src/visualize.py`, `demo.py`)

Run `python demo.py` (or `python demo.py --custom --utilization 0.85 --courses 4 --diagonal`) to compare Random, `bt_full`, `ls_min_conflicts`, and `ls_sa` on a dataset, verify all plans with `checker.check()`, and export room-by-room colored seating grids (`results/demo_random.png` and `results/demo_local_search.png`) where each color is a course and clashing seats are outlined in red.
