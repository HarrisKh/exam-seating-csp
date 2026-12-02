import random


def solve(problem, time_limit=60, seed=0):
    rng = random.Random(seed)
    seats = problem.seats[:]
    rng.shuffle(seats)
    assignment = {}
    for i, s in enumerate(problem.students):
        assignment[s["id"]] = seats[i]
    return assignment, {"nodes": 0, "timed_out": False}