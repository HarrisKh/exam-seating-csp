import argparse
import json
import math
import os
import random
from collections import Counter


def generate_dataset(n_students=150, n_rooms=10, n_courses=8,
                     utilization=0.4, skew=0.0, seed=42):
    rng = random.Random(seed)

    target_seats = math.ceil(n_students / utilization)
    avg_room = target_seats / n_rooms

    rooms = []
    for k in range(n_rooms):
        rows = rng.randint(4, 8)
        cols = max(3, round(avg_room * rng.uniform(0.8, 1.2) / rows))
        rooms.append({"id": "R" + str(k + 1).zfill(2), "rows": rows, "cols": cols})

    total = sum(r["rows"] * r["cols"] for r in rooms)
    while total < n_students:
        room = rng.choice(rooms)
        room["cols"] += 1
        total = sum(r["rows"] * r["cols"] for r in rooms)

    courses = ["C" + str(i + 1).zfill(2) for i in range(n_courses)]
    weights = [1 / ((i + 1) ** skew) for i in range(n_courses)]
    students = []
    for i in range(n_students):
        students.append({
            "id": i,
            "roll": "STU-" + str(i + 1).zfill(4),
            "course": rng.choices(courses, weights)[0],
        })

    # a course can never use more than half the seats of a grid
    max_independent = sum(math.ceil(r["rows"] * r["cols"] / 2) for r in rooms)
    for course, count in Counter(s["course"] for s in students).items():
        if count > max_independent:
            raise ValueError("Course " + course + " is too large to ever fit. Lower skew.")

    return {
        "meta": {"seed": seed, "utilization_target": utilization, "skew": skew,
                 "total_seats": total},
        "diagonal": False,
        "courses": courses,
        "rooms": rooms,
        "students": students,
    }


def save_dataset(data, path):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--students", type=int, default=150)
    p.add_argument("--rooms", type=int, default=10)
    p.add_argument("--courses", type=int, default=8)
    p.add_argument("--utilization", type=float, default=0.4)
    p.add_argument("--skew", type=float, default=0.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--out", default="data/base_150.json")
    a = p.parse_args()
    data = generate_dataset(a.students, a.rooms, a.courses, a.utilization, a.skew, a.seed)
    save_dataset(data, a.out)
    print("Saved", a.out, "with", len(data["students"]), "students and", data["meta"]["total_seats"], "seats")