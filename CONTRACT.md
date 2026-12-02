Solver interface
solve(problem, time_limit=60) -> (assignment, stats)

assignment: {student_id: (room_id, row, col)}
stats must contain: nodes (int; iterations for local search), timed_out (bool)
Solvers must stop and return their best attempt when time_limit seconds pass.
Use problem.neighbors(seat) and problem.conflicts(...) from src/model.py.
Do not compute validity yourself; the harness calls checker.check().