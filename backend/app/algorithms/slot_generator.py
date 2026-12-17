from datetime import datetime, timedelta


def generate_time_slots(
    start_time="09:00",
    end_time="17:00",
    duration_minutes=60,
    break_minutes=0
):
    start = datetime.strptime(start_time, "%H:%M")
    end = datetime.strptime(end_time, "%H:%M")

    if duration_minutes <= 0 or break_minutes < 0:
        raise ValueError("Invalid duration or break")

    slots = []
    current = start

    while current + timedelta(minutes=duration_minutes) <= end:
        slot_end = current + timedelta(minutes=duration_minutes)

        slots.append({
            "start": current.strftime("%H:%M"),
            "end": slot_end.strftime("%H:%M")
        })

        current = slot_end + timedelta(minutes=break_minutes)

    return slots
