import pytest

from src.checker import check
from src.local_search import SOLVERS, solve
from src.model import Problem
from src.visualize import plot_seating


def tiny_problem():
    students = [
        {"id": 0, "roll": "s0", "course": "A"},
        {"id": 1, "roll": "s1", "course": "A"},
        {"id": 2, "roll": "s2", "course": "B"},
        {"id": 3, "roll": "s3", "course": "B"},
    ]
    rooms = [{"id": "R1", "rows": 2, "cols": 2}]
    return Problem(students, rooms, ["A", "B"])


def impossible_problem():
    students = [{"id": i, "roll": f"s{i}", "course": "A"} for i in range(3)]
    rooms = [{"id": "R1", "rows": 2, "cols": 2}]
    return Problem(students, rooms, ["A"])


@pytest.mark.parametrize("name", SOLVERS)
def test_solves_tiny_full_room(name):
    p = tiny_problem()
    assignment, stats = SOLVERS[name](p, time_limit=5)
    report = check(p, assignment)
    assert report["valid"]
    assert stats["nodes"] >= 1
    assert stats["timed_out"] is False


@pytest.mark.parametrize("name", SOLVERS)
def test_solves_base_dataset(name):
    p = Problem.load("data/base_150.json")
    assignment, stats = SOLVERS[name](p, time_limit=10)
    assert check(p, assignment)["valid"]
    assert stats["timed_out"] is False
    assert stats["nodes"] >= 1


def test_default_solve_interface():
    p = Problem.load("data/base_150.json")
    assignment, stats = solve(p, time_limit=10)
    assert check(p, assignment)["valid"]
    assert isinstance(stats["nodes"], int) and stats["nodes"] >= 1
    assert isinstance(stats["timed_out"], bool)


@pytest.mark.parametrize("name", SOLVERS)
def test_impossible_problem_respects_timeout_and_returns_best(name):
    p = impossible_problem()
    assignment, stats = SOLVERS[name](p, time_limit=0.15)
    report = check(p, assignment)
    assert not report["valid"]
    assert report["double_booked"] == 0
    assert report["invalid_seats"] == 0
    assert report["unassigned"] == 0
    assert report["clashes"] == 2
    assert stats["timed_out"] is True
    assert stats["nodes"] >= 1


@pytest.mark.parametrize("name", SOLVERS)
def test_empty_problem_handled_cleanly(name):
    p = Problem([], [{"id": "R1", "rows": 2, "cols": 2}], [])
    assignment, stats = SOLVERS[name](p, time_limit=2)
    assert assignment == {}
    assert stats == {"nodes": 0, "timed_out": False}


def test_visualizer_creates_png(tmp_path):
    p = tiny_problem()
    hand_plan = {0: ("R1", 0, 0), 1: ("R1", 1, 1), 2: ("R1", 0, 1), 3: ("R1", 1, 0)}
    out_png = tmp_path / "tiny_seating.png"
    report = plot_seating(p, hand_plan, title="Tiny Hand Plan", out_path=str(out_png))
    assert report["valid"]
    assert out_png.exists() and out_png.stat().st_size > 0
