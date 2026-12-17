from app.algorithms.validator import validate_timetable_entry


def test_valid_timetable_entry():
    entry = {
        "day": "Monday",
        "start": "09:00",
        "end": "10:00",
        "faculty_id": None,
        "room": None
    }

    valid, message = validate_timetable_entry(entry)

    assert valid is True


def test_invalid_day():
    entry = {
        "day": "Funday",
        "start": "09:00",
        "end": "10:00",
        "faculty_id": None,
        "room": None
    }

    valid, message = validate_timetable_entry(entry)

    assert valid is False


def test_invalid_time_format():
    entry = {
        "day": "Monday",
        "start": "9 AM",
        "end": "10 AM",
        "faculty_id": None,
        "room": None
    }

    valid, message = validate_timetable_entry(entry)

    assert valid is False
