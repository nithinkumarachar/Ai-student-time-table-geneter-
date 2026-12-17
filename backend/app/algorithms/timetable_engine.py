from app.algorithms.weekly_generator import generate_weekly_slots
from app.algorithms.subject_scheduler import assign_subjects
from app.algorithms.conflict_checker import check_conflicts
from app.algorithms.schedule_scorer import score_schedule
from app.algorithms.validator import validate_timetable_entry


def generate_timetable(
    subjects,
    working_days=None,
    start_time="09:00",
    end_time="17:00",
    duration_minutes=60,
    break_minutes=10,
    faculty_availability=None
):
    weekly_slots = generate_weekly_slots(
        start_time=start_time,
        end_time=end_time,
        duration_minutes=duration_minutes,
        break_minutes=break_minutes,
        working_days=working_days
    )

    available_slots = []

    for day, slots in weekly_slots.items():
        for slot in slots:
            available_slots.append({
                "day": day,
                "start": slot["start"],
                "end": slot["end"],
                "faculty_id": None,
                "room": None
            })

    schedule, message = assign_subjects(
        subjects,
        available_slots,
        faculty_availability=faculty_availability
    )

    if message != "Subjects distributed successfully":
        return {
            "success": False,
            "message": message,
            "schedule": schedule
        }

    validation_errors = []

    for index, entry in enumerate(schedule):
        entry_to_validate = {
            **entry,
            "faculty_id": entry.get("faculty_id"),
            "room": entry.get("room")
        }

        valid, validation_message = validate_timetable_entry(
            entry_to_validate
        )

        if not valid:
            validation_errors.append({
                "class_index": index,
                "message": validation_message
            })

    if validation_errors:
        return {
            "success": False,
            "message": "Generated timetable failed validation",
            "validation_errors": validation_errors,
            "schedule": schedule
        }

    conflicts = check_conflicts(schedule)
    quality = score_schedule(schedule)

    return {
        "success": True,
        "message": "Timetable generated",
        "schedule": schedule,
        "conflicts": conflicts,
        "quality": quality
    }
