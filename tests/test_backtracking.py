import pytest

from src.model import Problem
from src.checker import check
from src.generator import generate_dataset
from src.backtracking import SOLVERS, Backtracking


def tiny_problem():
    # 2x2 room, two courses -> only the checkerboard pattern works
    students = [
        {"id": 0, "roll": "s0", "course": "A"},
        {"id": 1, "roll": "s1", "course": "A"},
        {"id": 2, "roll": "s2", "course": "B"},
        {"id": 3, "roll": "s3", "course": "B"},
    ]
    rooms = [{"id": "R1", "rows": 2, "cols": 2}]
    return Problem(students, rooms, ["A", "B"])


def impossible_problem():
    # three students of one course in a 2x2 room: at most 2 can be non-adjacent
    students = [{"id": i, "roll": "s" + str(i), "course": "A"} for i in range(3)]
    rooms = [{"id": "R1", "rows": 2, "cols": 2}]
    return Problem(students, rooms, ["A"])


def grouped_150(seed=0, n_courses=5, utilization=0.95, diagonal=True):
    """Hard version: full rooms, diagonal neighbours, students listed by course."""
    data = generate_dataset(n_students=150, n_rooms=10, n_courses=n_courses,
                            utilization=utilization, seed=seed)
    data["diagonal"] = diagonal
    data["students"].sort(key=lambda s: (s["course"], s["id"]))
    return Problem.from_dict(data)


@pytest.mark.parametrize("name", SOLVERS)
def test_solves_tiny_problem(name):
    p = tiny_problem()
    assignment, stats = SOLVERS[name](p, time_limit=5)
    assert check(p, assignment)["valid"]
    assert stats["nodes"] >= 4 and stats["timed_out"] is False


@pytest.mark.parametrize("name", SOLVERS)
def test_solves_base_dataset(name):
    p = Problem.load("data/base_150.json")
    assignment, _ = SOLVERS[name](p, time_limit=10)
    assert check(p, assignment)["valid"]


@pytest.mark.parametrize("name", SOLVERS)
def test_impossible_problem_returns_partial_plan(name):
    p = impossible_problem()
    assignment, stats = SOLVERS[name](p, time_limit=5)
    report = check(p, assignment)
    assert not report["valid"]
    assert report["clashes"] == 0 and report["double_booked"] == 0
    # plain search reaches 2 of 3 before failing; forward checking sees the
    # dead end earlier, so its best partial plan may be smaller
    assert 1 <= len(assignment) <= 2
    assert stats["timed_out"] is False   # search space fully explored


def test_full_solver_handles_hard_instance():
    p = grouped_150()
    assignment, stats = SOLVERS["bt_full"](p, time_limit=10)
    assert check(p, assignment)["valid"]
    assert not stats["timed_out"]


def test_timeout_is_respected():
    p = grouped_150()
    assignment, stats = SOLVERS["bt_plain"](p, time_limit=0.5)
    assert stats["timed_out"]
    assert 0 < len(assignment) < 150     # returns the best partial attempt


def test_forward_checking_restores_domains():
    p = tiny_problem()
    bt = Backtracking(p, use_fc=True)
    before = {c: set(d) for c, d in bt.domains.items()}
    bt.assign(0, ("R1", 0, 0))
    removed = bt.forward_check(0, ("R1", 0, 0))
    assert ("R1", 0, 1) not in bt.domains["A"]       # neighbour blocked for A
    assert ("R1", 0, 1) in bt.domains["B"]           # but still fine for B
    assert ("R1", 0, 0) not in bt.domains["B"]       # taken seat gone for everyone
    bt.restore(removed)
    bt.unassign(0)
    assert bt.domains == before


def test_solvers_are_deterministic():
    p = grouped_150(seed=2)
    a1, s1 = SOLVERS["bt_full"](p, time_limit=10)
    a2, s2 = SOLVERS["bt_full"](p, time_limit=10)
    assert a1 == a2 and s1["nodes"] == s2["nodes"]
