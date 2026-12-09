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
    """Backtracking search with optional improvements.

    With every option switched off this is plain chronological backtracking:
    - students are picked in their list order,
    - seats are tried in their fixed order (room by room, row by row),
    - a new student is only checked against students already seated.

    Options
    -------
    use_mrv    : Minimum Remaining Values - seat the most constrained student next.
    use_degree : Degree heuristic - break MRV ties by the most constraining course.
    use_lcv    : Least Constraining Value - try the seat that blocks the fewest options first.
    use_fc     : Forward checking - after each assignment, remove seats that became
                 illegal from the other courses' domains, and backtrack at once if
                 some course no longer has enough legal seats for its students.

    Key observation used by the heuristics: whether a seat is legal for a
    student depends only on the student's COURSE (is the seat empty, and is
    any neighbour from the same course?). So all students of one course share
    the same set of legal seats, and we can work per course instead of per
    student, which is much faster.
    """

    def __init__(self, problem, time_limit=60, use_mrv=False, use_degree=False,
                 use_lcv=False, use_fc=False):
        self.problem = problem
        self.deadline = time.perf_counter() + time_limit
        self.use_mrv = use_mrv
        self.use_degree = use_degree
        self.use_lcv = use_lcv
        self.use_fc = use_fc

        self.assignment = {}   # student_id -> seat
        self.seat_map = {}     # seat -> student_id (fast "who sits here?" lookup)

        # how many students of each course still need a seat
        self.remaining = {c: 0 for c in problem.courses}
        for s in problem.students:
            self.remaining[s["course"]] += 1

        # Forward checking keeps the legal seats of each course in a set
        # (its "domain") and updates it after every assignment.
        if use_fc:
            self.domains = {c: set(problem.seats) for c in problem.courses}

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

            if self.use_fc:
                removed = self.forward_check(sid, seat)
                dead_end = self.domain_wipeout()
            else:
                dead_end = False

            if not dead_end and self.backtrack():
                return True

            if self.use_fc:
                self.restore(removed)
            self.unassign(sid)          # undo and try the next seat
            if self.timed_out:
                return False

        return False   # no seat works for this student -> go back one level

    # ---------- choices: which student next, which seat first ----------

    def select_unassigned_student(self):
        if not self.use_mrv:
            # Plain: first student in the list who has no seat yet
            for s in self.problem.students:
                if s["id"] not in self.assignment:
                    return s["id"]

        # MRV: choose the course with the FEWEST legal seats left
        # ("fail first" - if it is going to fail, find out early)
        best_course = None
        best_key = None
        for course, left in self.remaining.items():
            if left == 0:
                continue
            key = self.mrv_key(course)
            if best_key is None or key < best_key:
                best_course, best_key = course, key

        # then any unseated student of that course
        for s in self.problem.students:
            if s["course"] == best_course and s["id"] not in self.assignment:
                return s["id"]

    def mrv_key(self, course):
        """Smaller key = chosen first."""
        legal = self.count_legal_seats(course)
        if not self.use_degree:
            return legal
        # Degree heuristic as tie-breaker: a student is linked (by the
        # "not next to each other" constraint) to every other unseated
        # student of the same course. The course with the most unseated
        # students therefore has the highest degree -> prefer it on a tie.
        return (legal, -self.remaining[course])

    def order_seats(self, sid):
        if not self.use_lcv:
            if self.use_fc:
                # only seats still in the domain, in fixed order
                course = self.problem.course_of[sid]
                return [seat for seat in self.problem.seats if seat in self.domains[course]]
            return self.problem.seats      # plain: fixed order

        # LCV: try first the seat that takes away the fewest options
        # from the students who are still waiting for a seat.
        course = self.problem.course_of[sid]
        candidates = [seat for seat in self.problem.seats
                      if self.is_legal_for_course(course, seat)]
        position = {seat: i for i, seat in enumerate(candidates)}
        # tie -> keep the fixed seat order, so results are reproducible
        return sorted(candidates, key=lambda seat: (self.seats_ruled_out(course, seat), position[seat]))

    def seats_ruled_out(self, course, seat):
        """How many (course, seat) options disappear if `course` takes `seat`."""
        lost = 0
        # 1. the seat itself is gone for every other course that could use it
        for other, left in self.remaining.items():
            if other != course and left > 0 and self.is_legal_for_course(other, seat):
                lost += 1
        # 2. its neighbours are gone for the rest of the same course
        if self.remaining[course] > 1:
            for nb in self.problem.neighbors(seat):
                if self.is_legal_for_course(course, nb):
                    lost += 1
        return lost

    # ---------- constraint check ----------

    def is_consistent(self, sid, seat):
        """Seat must be empty and have no neighbour from the same course."""
        if seat in self.seat_map:
            return False
        return self.problem.conflicts(sid, seat, self.seat_map) == 0

    def is_legal_for_course(self, course, seat):
        """Same test as is_consistent, but for 'any student of this course'."""
        if self.use_fc:
            return seat in self.domains[course]   # already kept up to date
        if seat in self.seat_map:
            return False
        for nb in self.problem.neighbors(seat):
            if nb in self.seat_map and self.problem.course_of[self.seat_map[nb]] == course:
                return False
        return True

    def count_legal_seats(self, course):
        if self.use_fc:
            return len(self.domains[course])
        return sum(1 for seat in self.problem.seats if self.is_legal_for_course(course, seat))

    # ---------- forward checking ----------

    def forward_check(self, sid, seat):
        """Remove values that the new assignment made illegal.

        Returns the list of (course, seat) pairs removed, so they can be put
        back when we backtrack.
        """
        removed = []
        # the seat is taken -> no other course can use it
        for course, domain in self.domains.items():
            if seat in domain:
                domain.remove(seat)
                removed.append((course, seat))
        # the neighbours of the seat are now illegal for the same course
        mine = self.problem.course_of[sid]
        for nb in self.problem.neighbors(seat):
            if nb in self.domains[mine]:
                self.domains[mine].remove(nb)
                removed.append((mine, nb))
        return removed

    def domain_wipeout(self):
        """True if some course has fewer legal seats than students still to seat.

        Every student needs a different seat, so if a course has 5 students
        left but only 4 legal seats, this branch can never succeed. (The usual
        "domain is empty" test is the special case of 1 student and 0 seats.)
        """
        for course, left in self.remaining.items():
            if left > 0 and len(self.domains[course]) < left:
                return True
        return False

    def restore(self, removed):
        for course, seat in removed:
            self.domains[course].add(seat)

    # ---------- assign / undo ----------

    def assign(self, sid, seat):
        self.assignment[sid] = seat
        self.seat_map[seat] = sid
        self.remaining[self.problem.course_of[sid]] -= 1

    def unassign(self, sid):
        seat = self.assignment.pop(sid)
        del self.seat_map[seat]
        self.remaining[self.problem.course_of[sid]] += 1


def solve_plain(problem, time_limit=60):
    return Backtracking(problem, time_limit).run()


def solve_mrv(problem, time_limit=60):
    return Backtracking(problem, time_limit, use_mrv=True).run()



def solve_mrv_degree(problem, time_limit=60):
    return Backtracking(problem, time_limit, use_mrv=True, use_degree=True).run()


def solve_mrv_degree_lcv(problem, time_limit=60):
    return Backtracking(problem, time_limit, use_mrv=True, use_degree=True, use_lcv=True).run()


def solve_fc(problem, time_limit=60):
    return Backtracking(problem, time_limit, use_fc=True).run()


def solve_full(problem, time_limit=60):
    """MRV + degree + LCV + forward checking (the complete solver)."""
    return Backtracking(problem, time_limit, use_mrv=True, use_degree=True,
                        use_lcv=True, use_fc=True).run()


# name -> solver, used by the experiments and the demo
SOLVERS = {
    "bt_plain": solve_plain,
    "bt_mrv": solve_mrv,
    "bt_mrv_degree": solve_mrv_degree,
    "bt_mrv_degree_lcv": solve_mrv_degree_lcv,
    "bt_fc": solve_fc,
    "bt_full": solve_full,
}
