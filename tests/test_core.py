from src.model import Problem
from src.checker import check
from src.generator import generate_dataset


def tiny_problem():
    students = [
        {"id": 0, "roll": "s0", "course": "A"},
        {"id": 1, "roll": "s1", "course": "A"},
        {"id": 2, "roll": "s2", "course": "B"},
        {"id": 3, "roll": "s3", "course": "B"},
    ]
    rooms = [{"id": "R1", "rows": 2, "cols": 2}]
    return Problem(students, rooms, ["A", "B"])


def test_checkerboard_is_valid():
    p = tiny_problem()
    plan = {0: ("R1", 0, 0), 1: ("R1", 1, 1), 2: ("R1", 0, 1), 3: ("R1", 1, 0)}
    assert check(p, plan)["valid"]


def test_adjacent_same_course_detected():
    p = tiny_problem()
    plan = {0: ("R1", 0, 0), 1: ("R1", 0, 1), 2: ("R1", 1, 0), 3: ("R1", 1, 1)}
    r = check(p, plan)
    assert r["clashes"] == 2 and not r["valid"]


def test_double_booking_detected():
    p = tiny_problem()
    plan = {0: ("R1", 0, 0), 1: ("R1", 0, 0), 2: ("R1", 0, 1), 3: ("R1", 1, 0)}
    assert check(p, plan)["double_booked"] == 1


def test_unassigned_detected():
    p = tiny_problem()
    assert check(p, {0: ("R1", 0, 0)})["unassigned"] == 3


def test_generator_meets_instructor_minimums():
    d = generate_dataset(n_students=150, n_rooms=10, n_courses=8, seed=1)
    assert len(d["students"]) >= 150
    assert len(d["rooms"]) >= 10
    assert d["meta"]["total_seats"] >= len(d["students"])


def test_generator_is_reproducible():
    assert generate_dataset(seed=5) == generate_dataset(seed=5)
    assert generate_dataset(seed=5) != generate_dataset(seed=6)