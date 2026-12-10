"""Local search solvers for the exam seating CSP (Member C).

Unlike backtracking, local search starts from a complete assignment of all
students to distinct seats and iteratively repairs adjacent same-course
clashes using Problem.neighbors and Problem.conflicts.

All solvers follow CONTRACT.md:
    solve(problem, time_limit=60) -> (assignment, stats)
"""

import math
import random
import time


def _init_state(problem, rng):
    """Build a random full assignment and compute its initial clash state."""
    seats = problem.seats[:]
    rng.shuffle(seats)
    limit = min(len(problem.students), len(seats))

    assignment = {}
    seat_map = {}
    for i in range(limit):
        sid = problem.students[i]["id"]
        seat = seats[i]
        assignment[sid] = seat
        seat_map[seat] = sid

    empty_seats = seats[limit:]
    empty_idx = {seat: i for i, seat in enumerate(empty_seats)}

    conflicting = set()
    clash_sum = 0
    for sid, seat in assignment.items():
        c = problem.conflicts(sid, seat, seat_map)
        if c > 0:
            conflicting.add(sid)
            clash_sum += c

    return assignment, seat_map, empty_seats, empty_idx, conflicting, clash_sum // 2


def _refresh_conflicting(problem, seats_touched, assignment, seat_map, conflicting):
    """Update conflicting status only for students on or adjacent to touched seats."""
    candidates = set()
    for seat in seats_touched:
        if seat in seat_map:
            candidates.add(seat_map[seat])
        for nb in problem.neighbors(seat):
            if nb in seat_map:
                candidates.add(seat_map[nb])

    for sid in candidates:
        seat = assignment[sid]
        if problem.conflicts(sid, seat, seat_map) > 0:
            conflicting.add(sid)
        else:
            conflicting.discard(sid)


def _move_delta(problem, sid, src, dst, seat_map):
    """Return change in total clashes if `sid` moves from `src` to empty `dst`."""
    old_c = problem.conflicts(sid, src, seat_map)
    del seat_map[src]
    new_c = problem.conflicts(sid, dst, seat_map)
    seat_map[src] = sid
    return new_c - old_c


def _swap_delta(problem, sid_a, seat_a, sid_b, seat_b, seat_map):
    """Return change in total clashes if `sid_a` and `sid_b` swap seats."""
    if problem.course_of[sid_a] == problem.course_of[sid_b]:
        return 0
    del seat_map[seat_a]
    del seat_map[seat_b]
    old_c = (problem.conflicts(sid_a, seat_a, seat_map)
             + problem.conflicts(sid_b, seat_b, seat_map))
    new_c = (problem.conflicts(sid_a, seat_b, seat_map)
             + problem.conflicts(sid_b, seat_a, seat_map))
    seat_map[seat_a] = sid_a
    seat_map[seat_b] = sid_b
    return new_c - old_c


def _apply_move(problem, assignment, seat_map, empty_seats, empty_idx,
                conflicting, sid, src, dst):
    """Commit moving `sid` from `src` to empty `dst`."""
    idx = empty_idx.pop(dst)
    empty_seats[idx] = src
    empty_idx[src] = idx

    del seat_map[src]
    seat_map[dst] = sid
    assignment[sid] = dst
    _refresh_conflicting(problem, (src, dst), assignment, seat_map, conflicting)


def _apply_swap(problem, assignment, seat_map, conflicting,
                sid_a, seat_a, sid_b, seat_b):
    """Commit swapping `sid_a` (at `seat_a`) and `sid_b` (at `seat_b`)."""
    seat_map[seat_a] = sid_b
    seat_map[seat_b] = sid_a
    assignment[sid_a] = seat_b
    assignment[sid_b] = seat_a
    _refresh_conflicting(problem, (seat_a, seat_b), assignment, seat_map, conflicting)


def _best_repair(problem, rng, sid, assignment, seat_map, empty_seats, max_swaps=50):
    """Find the lowest-delta move to an empty seat or swap for `sid`."""
    src = assignment[sid]
    best_delta = None
    best_actions = []

    empty_candidates = empty_seats
    if len(empty_seats) > 60:
        empty_candidates = rng.sample(empty_seats, 60)

    for dst in empty_candidates:
        d = _move_delta(problem, sid, src, dst, seat_map)
        if best_delta is None or d < best_delta:
            best_delta = d
            best_actions = [("move", dst)]
        elif d == best_delta:
            best_actions.append(("move", dst))

    my_course = problem.course_of[sid]
    other_sids = [s for s in assignment if problem.course_of[s] != my_course]
    if len(other_sids) > max_swaps:
        other_sids = rng.sample(other_sids, max_swaps)

    for other in other_sids:
        dst = assignment[other]
        d = _swap_delta(problem, sid, src, other, dst, seat_map)
        if best_delta is None or d < best_delta:
            best_delta = d
            best_actions = [("swap", other, dst)]
        elif d == best_delta:
            best_actions.append(("swap", other, dst))

    if not best_actions:
        return None, None
    return best_delta, rng.choice(best_actions)


def solve_min_conflicts(problem, time_limit=60, seed=0):
    """Min-Conflicts local search with random restarts.

    Starts from a random complete assignment, repeatedly selects a conflicting
    student, and applies the move (to an empty seat) or swap (with another
    student) that minimizes total clashes. Restarts from a new random seating
    when progress stalls.
    """
    if not problem.students or not problem.seats:
        return {}, {"nodes": 0, "timed_out": False}

    rng = random.Random(seed)
    deadline = time.perf_counter() + time_limit

    assignment, seat_map, empty_seats, empty_idx, conflicting, clashes = _init_state(problem, rng)
    best_assignment = dict(assignment)
    best_clashes = clashes
    nodes = 1

    if best_clashes == 0:
        return best_assignment, {"nodes": nodes, "timed_out": False}

    restart_limit = max(150, 2 * len(assignment))
    stagnant = 0

    while time.perf_counter() < deadline:
        if not conflicting:
            return dict(assignment), {"nodes": nodes, "timed_out": False}

        sid = rng.choice(tuple(conflicting))
        delta, action = _best_repair(problem, rng, sid, assignment, seat_map, empty_seats)
        nodes += 1

        if action is not None and (delta <= 0 or rng.random() < 0.05):
            if action[0] == "move":
                _apply_move(problem, assignment, seat_map, empty_seats, empty_idx,
                            conflicting, sid, assignment[sid], action[1])
            else:
                _apply_swap(problem, assignment, seat_map, conflicting,
                            sid, assignment[sid], action[1], action[2])
            clashes += delta

            if clashes < best_clashes:
                best_clashes = clashes
                best_assignment = dict(assignment)
                stagnant = 0
                if best_clashes == 0:
                    return best_assignment, {"nodes": nodes, "timed_out": False}
            else:
                stagnant += 1
        else:
            stagnant += 1

        if stagnant >= restart_limit:
            assignment, seat_map, empty_seats, empty_idx, conflicting, clashes = _init_state(problem, rng)
            stagnant = 0
            if clashes < best_clashes:
                best_clashes = clashes
                best_assignment = dict(assignment)
                if best_clashes == 0:
                    return best_assignment, {"nodes": nodes, "timed_out": False}

    return best_assignment, {"nodes": nodes, "timed_out": True}


def solve_simulated_annealing(problem, time_limit=60, seed=0):
    """Simulated Annealing local search over complete seating assignments.

    Proposes random empty-seat moves or two-student swaps (biased toward
    conflicting students) and accepts uphill moves with probability exp(-delta/T)
    as temperature T cools geometrically, reheating if cooled before solving.
    """
    if not problem.students or not problem.seats:
        return {}, {"nodes": 0, "timed_out": False}

    rng = random.Random(seed)
    deadline = time.perf_counter() + time_limit

    assignment, seat_map, empty_seats, empty_idx, conflicting, clashes = _init_state(problem, rng)
    best_assignment = dict(assignment)
    best_clashes = clashes
    nodes = 1

    if best_clashes == 0:
        return best_assignment, {"nodes": nodes, "timed_out": False}

    all_sids = list(assignment.keys())
    temp = 2.5
    alpha = 0.9993
    t_min = 0.01

    while time.perf_counter() < deadline:
        if not conflicting:
            return dict(assignment), {"nodes": nodes, "timed_out": False}

        if rng.random() < 0.85:
            sid = rng.choice(tuple(conflicting))
        else:
            sid = rng.choice(all_sids)

        src = assignment[sid]
        use_empty = bool(empty_seats) and (len(all_sids) < 2 or rng.random() < 0.5)

        if use_empty:
            dst = rng.choice(empty_seats)
            delta = _move_delta(problem, sid, src, dst, seat_map)
            accept = delta <= 0 or rng.random() < math.exp(-delta / temp)
            if accept:
                _apply_move(problem, assignment, seat_map, empty_seats, empty_idx,
                            conflicting, sid, src, dst)
                clashes += delta
        else:
            other = rng.choice(all_sids)
            if other != sid:
                dst = assignment[other]
                delta = _swap_delta(problem, sid, src, other, dst, seat_map)
                accept = delta <= 0 or rng.random() < math.exp(-delta / temp)
                if accept:
                    _apply_swap(problem, assignment, seat_map, conflicting,
                                sid, src, other, dst)
                    clashes += delta

        nodes += 1
        if clashes < best_clashes:
            best_clashes = clashes
            best_assignment = dict(assignment)
            if best_clashes == 0:
                return best_assignment, {"nodes": nodes, "timed_out": False}

        temp *= alpha
        if temp < t_min:
            temp = 1.5

    return best_assignment, {"nodes": nodes, "timed_out": True}


def solve(problem, time_limit=60):
    """Default local search solver used by experiments/scaling.py."""
    return solve_min_conflicts(problem, time_limit=time_limit)


SOLVERS = {
    "ls_min_conflicts": solve_min_conflicts,
    "ls_sa": solve_simulated_annealing,
}
