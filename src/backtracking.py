"""Backtracking search for the exam seating CSP (Member B).

CSP formulation
---------------
Variables : one per student.
Domain    : every seat (room, row, col) in every room.
Constraints:
    1. No two students share a seat (all-different).
    2. Two students of the same course may not sit next to each other
       (front/back/left/right, see Problem.neighbors).

All solvers follow CONTRACT.md:
    solve(problem, time_limit=60) -> (assignment, stats)
"""

import sys
import time

# 300 students means up to 300 nested calls, which is close to Python's default limit
sys.setrecursionlimit(10000)


class Backtracking:
    """Plain chronological backtracking.

    - Students are picked in their list order.
    - Seats are tried in their fixed order (room by room, row by row).
    - Before assigning, we only check the new student against students already seated.
    """

    def __init__(self, problem, time_limit=60):
        self.problem = problem
        self.deadline = time.perf_counter() + time_limit

        self.assignment = {}   # student_id -> seat
        self.seat_map = {}     # seat -> student_id (fast "who sits here?" lookup)

        self.best = {}         # largest partial assignment found (returned on timeout)
        self.nodes = 0         # number of assignments made = nodes expanded
        self.timed_out = False

    # ---------- public entry point ----------

    def run(self):
        solved = self.backtrack()
        result = dict(self.assignment) if solved else dict(self.best)
        stats = {"nodes": self.nodes, "timed_out": self.timed_out}
        return result, stats

    # ---------- the recursive search ----------

    def backtrack(self):
        # Goal test: every student has a seat
        if len(self.assignment) == len(self.problem.students):
            return True

        if time.perf_counter() > self.deadline:
            self.timed_out = True
            return False

        sid = self.select_unassigned_student()

        for seat in self.order_seats(sid):
            if not self.is_consistent(sid, seat):
                continue

            self.nodes += 1
            self.assign(sid, seat)
            if len(self.assignment) > len(self.best):
                self.best = dict(self.assignment)

            if self.backtrack():
                return True

            self.unassign(sid)          # undo and try the next seat
            if self.timed_out:
                return False

        return False   # no seat works for this student -> go back one level

    # ---------- choices (later versions override these) ----------

    def select_unassigned_student(self):
        """Pick the first student in the list who has no seat yet."""
        for s in self.problem.students:
            if s["id"] not in self.assignment:
                return s["id"]

    def order_seats(self, sid):
        """Try seats in their fixed order."""
        return self.problem.seats

    # ---------- constraint check ----------

    def is_consistent(self, sid, seat):
        """Seat must be empty and have no neighbour from the same course."""
        if seat in self.seat_map:
            return False
        return self.problem.conflicts(sid, seat, self.seat_map) == 0

    # ---------- assign / undo ----------

    def assign(self, sid, seat):
        self.assignment[sid] = seat
        self.seat_map[seat] = sid

    def unassign(self, sid):
        seat = self.assignment.pop(sid)
        del self.seat_map[seat]


def solve_plain(problem, time_limit=60):
    return Backtracking(problem, time_limit).run()


solve = solve_plain
