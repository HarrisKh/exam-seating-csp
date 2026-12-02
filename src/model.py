import json


class Problem:
    def __init__(self, students, rooms, courses, diagonal=False):
        self.students = students
        self.rooms = rooms
        self.courses = courses
        self.diagonal = diagonal
        self.course_of = {s["id"]: s["course"] for s in students}
        self.room_by_id = {r["id"]: r for r in rooms}
        self.seats = [(r["id"], i, j) for r in rooms
                      for i in range(r["rows"]) for j in range(r["cols"])]
        self.seat_set = set(self.seats)
        self._nbr_cache = {}

    @classmethod
    def from_dict(cls, data):
        return cls(data["students"], data["rooms"], data["courses"],
                   data.get("diagonal", False))

    @classmethod
    def load(cls, path):
        with open(path) as f:
            return cls.from_dict(json.load(f))

    def neighbors(self, seat):
        if seat in self._nbr_cache:
            return self._nbr_cache[seat]
        room, r, c = seat
        info = self.room_by_id[room]
        steps = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        if self.diagonal:
            steps += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        result = []
        for dr, dc in steps:
            nr, nc = r + dr, c + dc
            if 0 <= nr < info["rows"] and 0 <= nc < info["cols"]:
                result.append((room, nr, nc))
        self._nbr_cache[seat] = result
        return result

    def conflicts(self, student_id, seat, seat_map):
        mine = self.course_of[student_id]
        count = 0
        for nb in self.neighbors(seat):
            if nb in seat_map and self.course_of[seat_map[nb]] == mine:
                count += 1
        return count