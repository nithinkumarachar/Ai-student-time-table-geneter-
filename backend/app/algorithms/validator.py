from datetime import datetime

VALID_DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]


def validate_timetable_entry(entry):
    required_fields = [
        "day",
        "start",
        "end",
        "faculty_id",
        "room"
    ]

    for field in required_fields:
        if field not in entry:
            return False, f"Missing field: {field}"

    if entry["day"] not in VALID_DAYS:
        return False, "Invalid working day"

    try:
        start = datetime.strptime(entry["start"], "%H:%M")
        end = datetime.strptime(entry["end"], "%H:%M")
    except (ValueError, TypeError):
        return False, "Invalid time format"

    if start >= end:
        return False, "Invalid time range"

    return True, "Valid timetable entry"
