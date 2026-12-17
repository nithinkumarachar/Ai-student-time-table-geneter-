def time_to_minutes(value):
    if hasattr(value, "hour") and hasattr(value, "minute"):
        return value.hour * 60 + value.minute


    parts = str(value).split(":")

    if len(parts) != 2:
        raise ValueError("Invalid time format")

    hours, minutes = map(int, parts)

    if not (0 <= hours <= 23 and 0 <= minutes <= 59):
        raise ValueError("Invalid clock time")

    return hours * 60 + minutes


def slots_overlap(start1, end1, start2, end2):
    return (
        time_to_minutes(start1) < time_to_minutes(end2)
        and time_to_minutes(start2) < time_to_minutes(end1)
    )


def assign_subjects(
    subjects,
    available_slots,
    faculty_availability=None
):
    schedule = []
    used_slots = set()
    subject_days = {}
    day_counts = {}

    for subject in subjects:
        name = subject["name"]
        required = subject.get("classes_per_week", 1)

        if required < 0:
            return schedule, f"Invalid classes_per_week for {name}"

        if required == 0:
            continue

        faculty_id = subject.get("faculty_id")
        assigned = 0

        subject_days[name] = set()

        candidates = sorted(
            enumerate(available_slots),
            key=lambda item: (
                day_counts.get(item[1]["day"], 0),
                item[0]
            )
        )

        for index, slot in candidates:
            day = slot["day"]

            try:
                start_minutes = time_to_minutes(slot["start"])
                end_minutes = time_to_minutes(slot["end"])
            except (ValueError, TypeError, AttributeError, KeyError):
                continue

            if end_minutes <= start_minutes:
                continue

            if index in used_slots:
                continue

            if day in subject_days[name]:
                continue

            if faculty_id is not None and faculty_availability is not None:
                availability = faculty_availability.get(faculty_id, [])

                allowed = any(
                    item.get("is_available", True)
                    and item["day_of_week"] == day
                    and time_to_minutes(item["start_time"])
                    <= time_to_minutes(slot["start"])
                    and time_to_minutes(item["end_time"])
                    >= time_to_minutes(slot["end"])
                    for item in availability
                )

                if not allowed:
                    continue

            # NEW: Prevent overlapping lectures for the same faculty.
            if faculty_id is not None:
                faculty_conflict = any(
                    entry.get("faculty_id") == faculty_id
                    and entry["day"] == day
                    and slots_overlap(
                        slot["start"],
                        slot["end"],
                        entry["start"],
                        entry["end"]
                    )
                    for entry in schedule
                )

                if faculty_conflict:
                    continue

            entry = {
                "subject": name,
                "day": day,
                "start": slot["start"],
                "end": slot["end"]
            }

            if faculty_id is not None:
                entry["faculty_id"] = faculty_id

            schedule.append(entry)
            used_slots.add(index)
            subject_days[name].add(day)
            day_counts[day] = day_counts.get(day, 0) + 1
            assigned += 1

            if assigned >= required:
                break

        if assigned < required:
            return schedule, f"Not enough suitable slots for {name}"

    return schedule, "Subjects distributed successfully"
