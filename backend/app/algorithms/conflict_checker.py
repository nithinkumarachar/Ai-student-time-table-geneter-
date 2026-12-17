def has_time_conflict(start1, end1, start2, end2):
    return start1 < end2 and end1 > start2


def check_conflicts(entries):
    conflicts = []

    for i in range(len(entries)):
        for j in range(i + 1, len(entries)):
            first = entries[i]
            second = entries[j]

            if first["day"] != second["day"]:
                continue

            if not has_time_conflict(
                first["start"],
                first["end"],
                second["start"],
                second["end"]
            ):
                continue

            reasons = []

            first_faculty = first.get("faculty_id")
            second_faculty = second.get("faculty_id")

            first_room = first.get("room")
            second_room = second.get("room")

            if (
                first_faculty is not None
                and first_faculty == second_faculty
            ):
                reasons.append("Faculty conflict")

            if (
                first_room is not None
                and first_room == second_room
            ):
                reasons.append("Room conflict")

            if reasons:
                conflicts.append({
                    "first_class": i,
                    "second_class": j,
                    "reasons": reasons
                })

    return conflicts
