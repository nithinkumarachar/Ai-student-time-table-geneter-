from app.algorithms.timetable_engine import generate_timetable


def test_successful_timetable_generation():
    result = generate_timetable(
        subjects=[
            {"name": "Mathematics", "classes_per_week": 3},
            {"name": "Physics", "classes_per_week": 2},
            {"name": "Chemistry", "classes_per_week": 2}
        ],
        working_days=[
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday"
        ],
        start_time="09:00",
        end_time="16:00",
        duration_minutes=60,
        break_minutes=10
    )

    assert result["success"] is True
    assert result["quality"]["total_classes"] == 7
    assert result["conflicts"] == []


def test_timetable_uses_custom_time():
    result = generate_timetable(
        subjects=[
            {"name": "Mathematics", "classes_per_week": 2}
        ],
        working_days=["Monday", "Wednesday"],
        start_time="08:30",
        end_time="13:30",
        duration_minutes=50,
        break_minutes=10
    )

    assert result["success"] is True
    assert result["schedule"][0]["start"] == "08:30"
    assert result["schedule"][0]["end"] == "09:20"


def test_insufficient_working_days():
    result = generate_timetable(
        subjects=[
            {"name": "Mathematics", "classes_per_week": 3}
        ],
        working_days=["Monday", "Tuesday"],
        start_time="09:00",
        end_time="16:00",
        duration_minutes=60,
        break_minutes=10
    )

    assert result["success"] is False
