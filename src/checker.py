def check(problem, assignment):
    seat_map = {}
    double_booked = 0
    invalid_seats = 0
    for sid, seat in assignment.items():
        seat = tuple(seat)
        if seat not in problem.seat_set:
            invalid_seats += 1
            continue
        if seat in seat_map:
            double_booked += 1
        else:
            seat_map[seat] = sid

    unassigned = sum(1 for s in problem.students if s["id"] not in assignment)

    clashes = 0
    for seat, sid in seat_map.items():
        for nb in problem.neighbors(seat):
            if seat < nb and nb in seat_map:
                if problem.course_of[sid] == problem.course_of[seat_map[nb]]:
                    clashes += 1

    violations = unassigned + double_booked + invalid_seats + clashes
    return {
        "valid": violations == 0,
        "violations": violations,
        "clashes": clashes,
        "double_booked": double_booked,
        "invalid_seats": invalid_seats,
        "unassigned": unassigned,
    }