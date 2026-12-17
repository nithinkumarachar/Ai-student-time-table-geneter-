from app.algorithms.slot_generator import generate_time_slots

DEFAULT_WORKING_DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday"
]


def generate_weekly_slots(
    start_time="09:00",
    end_time="17:00",
    duration_minutes=60,
    break_minutes=10,
    working_days=None
):
    days = working_days or DEFAULT_WORKING_DAYS

    if not days:
        raise ValueError("At least one working day is required")

    if len(days) != len(set(days)):
        raise ValueError("Duplicate working days are not allowed")

    valid_days = set(DEFAULT_WORKING_DAYS + ["Sunday"])

    if any(day not in valid_days for day in days):
        raise ValueError("Invalid working day")

    daily_slots = generate_time_slots(
        start_time,
        end_time,
        duration_minutes,
        break_minutes
    )

    return {
        day: [slot.copy() for slot in daily_slots]
        for day in days
    }
