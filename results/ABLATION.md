# Experiment 2 – Heuristic ablation for backtracking (Member B)

Run with `python -m experiments.ablation` (about 4–5 minutes). Re-draw the plots from the saved CSV with `python -m experiments.ablation --plots-only`.

## Setup

| Item | Value |
|---|---|
| Students / rooms | 150 / 10 (the instructor's minimum) |
| Student order | grouped by course (the way roll-number lists come), not shuffled |
| Neighbour rules | **4-nbr**: front, back, left, right (3 courses) · **8-nbr**: diagonals too (5 courses) |
| Difficulty knob | room utilization: 0.60, 0.75, 0.85, 0.95 |
| Seeds | 5 per setting → 40 problems per solver |
| Time limit | 5 s per run; a run that hits the limit counts as **failed** |
| Nodes | number of assignments made (seat given to a student) |

## Overall result (all 40 problems per solver)

| Solver | Success | Mean time (s) | Mean nodes |
|:--|--:|--:|--:|
| Plain backtracking | 57.5% | 2.127 | 39,247 |
| Forward checking only | 57.5% | 2.127 | 339,612 |
| MRV | 57.5% | 2.146 | 23,527 |
| MRV + Degree | 97.5% | 0.167 | 1,918 |
| MRV + Degree + LCV | **100%** | 0.127 | **150** |
| MRV + Degree + LCV + FC | **100%** | **0.034** | **150** |

150 nodes means the solver seated 150 students **without a single backtrack**.

Plots: `ablation_success.png`, `ablation_time.png`, `ablation_nodes.png`. The breakdown per utilization level is in `ablation_summary.csv`.

## Interpretation

1. **Plain backtracking falls apart once rooms are full.** It solves everything at 60% utilization. At 95% it solves only 1 out of 5 problems in either setting. Its mistakes come early: it packs the first course into the front seats in a pattern that leaves no legal space for later courses. Chronological backtracking only undoes the *latest* choices, so it never gets back to the early bad ones.
2. **Forward checking alone changes nothing.** It makes each step cheaper and spots some dead ends early, but it has no say over *which* student or seat comes next. So it walks the same bad branches, just faster (about 9× more nodes in the same 5 seconds).
3. **MRV alone doesn't help either.** All students of a course share one set of legal seats. Once a course starts being seated, its legal seat count drops fastest, so MRV keeps picking that same course. In the end it seats courses in the same order as the plain list.
4. **The degree tie-break is the big jump (57.5% → 97.5%).** When MRV ties, the course with the most unseated students goes first, so the **largest course gets the cleanest checkerboard pattern** and the small courses fill the gaps. That's the right order for this problem.
5. **LCV removes the last failures and every backtrack.** It prefers seats whose neighbours are already blocked (edges, corners, next to other courses). Each course gets packed tightly and leaves the most room for the others. Result: 100% success and exactly 150 nodes.
6. **With good ordering, forward checking pays off in speed (≈4× faster).** The final solver still needs 150 nodes, but MRV and LCV now read the course domains that forward checking keeps up to date. Without forward checking they recount legal seats from scratch at every step.

## Limitations

- Some settings are **impossible**, e.g. 8-nbr with 3 courses at 95% full: one course would need more than about a quarter of the seats. Forward checking only catches "fewer legal seats than students" for one course at a time, so no solver proves this quickly; they all run until the time limit. A capacity check before the search starts, or a stronger consistency test, would catch it.
- The results depend on the generator: 150 students, 10 rooms of 4–8 rows. Harry's scaling experiment (Experiment 1) covers bigger problems.
- Each run uses one fixed tie-break order, so the solvers are deterministic. The variation across seeds comes only from the generated data.
