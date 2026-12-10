# Exam Seating Arrangement Generator (CSP)

CS220 Artificial Intelligence, Fall 2026, semester project.

Students from the same course should not sit next to each other in an exam hall. We model this as a
**Constraint Satisfaction Problem**: each student is a variable, each seat (room, row, column) is a value,
and two students of the same course may not sit in neighbouring seats (front, back, left, right; diagonals
optional). We implement and compare three families of solvers:

- **Backtracking search** with MRV, degree, LCV and forward checking (`src/backtracking.py`)
- **Local search**: Min-Conflicts with restarts and Simulated Annealing (`src/local_search.py`)
- A random baseline (`src/baseline.py`) as a floor

All data is synthetic and generated from a seed, so every result is reproducible.

## Setup

```
python -m venv venv
venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

## Run

Run everything from the repository root.

| Task | Command |
|---|---|
| Run all tests | `python -m pytest -v` |
| Generate a dataset (150 students, 10 rooms) | `python -m src.generator` |
| Generate a custom dataset | `python -m src.generator --students 300 --rooms 20 --utilization 0.7 --out data/big_300.json` |
| Demo with seating plan pictures | `python demo.py` |
| Experiment 1: scaling | `python -m experiments.scaling` |
| Experiment 2: heuristic ablation | `python -m experiments.ablation` |
| Experiment 3: exact vs local search | `python -m experiments.exact_vs_local` |

Outputs (CSV files, tables and plots) are written to `results/`.

## Project structure

```
src/
  generator.py     seeded synthetic students, courses and room grids
  model.py         the CSP: seats, neighbours, conflict counting
  checker.py       independent referee that validates any seating plan
  baseline.py      random solver
  backtracking.py  plain backtracking and heuristic variants
  local_search.py  Min-Conflicts and Simulated Annealing
  evaluate.py      runs solvers, times them, checks results, writes CSV
  visualize.py     colored seating grids
experiments/       scaling, ablation, exact_vs_local
tests/             unit tests for all of the above
data/              generated datasets
results/           CSV files, tables and plots used in the report
demo.py            end-to-end demo
CONTRACT.md        the solver interface all members follow
AI_USAGE.md        log of AI tool use
```

Every solver has the same interface, `solve(problem, time_limit) -> (assignment, stats)`, so any solver can
be dropped into the evaluation harness. See `CONTRACT.md`.

## Results

Full tables and plots are in `results/`. Headline findings (several seeds per setting, 5 second limit):

- **Heuristics matter.** Plain backtracking solves only 40% to 80% of problems; adding MRV, degree, LCV and
  forward checking solves 100% with no backtracking. See `results/ABLATION.md`.
- **Scaling.** From 50 to 300 students the full backtracking solver stays under 0.1 s on average, and local
  search about 0.01 s or less. See `results/scaling.md`.
- **Exact vs local search.** Local search solved every tested instance, from 50% to 95% full halls, faster
  than full backtracking. It cannot prove that an instance is impossible. See `results/EXACT_VS_LOCAL.md`.

## Team

| Member | Main work |
|---|---|
| Member A: Haris | Repository, generator, model, checker, evaluation harness, scaling experiment, README |
| Member B: Muneeb | Backtracking and heuristics, ablation experiment |
| Member C: Zain | Local search, visualization and demo, exact vs local search experiment |

AI tool use is disclosed in `AI_USAGE.md` and in the report.