from app.algorithms.subject_scheduler import (
    slots_overlap,
    assign_subjects
)


def test_overlapping_slots():
    assert slots_overlap("09:00", "10:00", "09:30", "10:30")


def test_adjacent_slots_do_not_overlap():
    assert not slots_overlap("09:00", "10:00", "10:00", "11:00")


def test_same_faculty_cannot_get_overlapping_lectures():
    subjects = [
        {"name": "Java", "classes_per_week": 1, "faculty_id": 1},
        {"name": "Python", "classes_per_week": 1, "faculty_id": 1}
    ]

    slots = [
        {"day": "Monday", "start": "09:00", "end": "10:00"},
        {"day": "Monday", "start": "09:30", "end": "10:30"}
    ]

    availability = {
        1: [{
            "day_of_week": "Monday",
            "start_time": "09:00",
            "end_time": "11:00",
            "is_available": True
        }]
    }

    schedule, message = assign_subjects(
        subjects,
        slots,
        availability
    )

    assert len(schedule) == 1
    assert message == "Not enough suitable slots for Python"


def test_different_faculty_can_teach_simultaneously():
    subjects = [
        {"name": "Java", "classes_per_week": 1, "faculty_id": 1},
        {"name": "Python", "classes_per_week": 1, "faculty_id": 2}
    ]

    slots = [
        {"day": "Monday", "start": "09:00", "end": "10:00"},
        {"day": "Monday", "start": "09:30", "end": "10:30"}
    ]

    availability = {
        1: [{
            "day_of_week": "Monday",
            "start_time": "09:00",
            "end_time": "11:00",
            "is_available": True
        }],
        2: [{
            "day_of_week": "Monday",
            "start_time": "09:00",
            "end_time": "11:00",
            "is_available": True
        }]
    }

    schedule, message = assign_subjects(
        subjects,
        slots,
        availability
    )

    assert len(schedule) == 2
    assert message == "Subjects distributed successfully"


def test_unavailable_faculty_is_not_assigned():
    subjects = [
        {"name": "Java", "classes_per_week": 1, "faculty_id": 1}
    ]

    slots = [
        {"day": "Monday", "start": "09:00", "end": "10:00"}
    ]

    availability = {
        1: [{
            "day_of_week": "Monday",
            "start_time": "09:00",
            "end_time": "11:00",
            "is_available": False
        }]
    }

    schedule, message = assign_subjects(
        subjects,
        slots,
        availability
    )

    assert len(schedule) == 0
    assert message == "Not enough suitable slots for Java"


def test_lecture_outside_faculty_availability_is_rejected():
    subjects = [
        {"name": "Java", "classes_per_week": 1, "faculty_id": 1}
    ]

    slots = [
        {"day": "Monday", "start": "10:00", "end": "11:00"}
    ]

    availability = {
        1: [{
            "day_of_week": "Monday",
            "start_time": "09:00",
            "end_time": "10:00",
            "is_available": True
        }]
    }

    schedule, message = assign_subjects(
        subjects,
        slots,
        availability
    )

    assert len(schedule) == 0
    assert message == "Not enough suitable slots for Java"


def test_same_faculty_can_teach_consecutive_lectures():
    subjects = [
        {"name": "Java", "classes_per_week": 1, "faculty_id": 1},
        {"name": "Python", "classes_per_week": 1, "faculty_id": 1}
    ]

    slots = [
        {"day": "Monday", "start": "09:00", "end": "10:00"},
        {"day": "Monday", "start": "10:00", "end": "11:00"}
    ]

    availability = {
        1: [{
            "day_of_week": "Monday",
            "start_time": "09:00",
            "end_time": "11:00",
            "is_available": True
        }]
    }

    schedule, message = assign_subjects(
        subjects,
        slots,
        availability
    )

    assert len(schedule) == 2
    assert message == "Subjects distributed successfully"


def test_subject_gets_required_classes_per_week():
    subjects = [
        {"name": "Java", "classes_per_week": 3, "faculty_id": 1}
    ]

    slots = [
        {"day": "Monday", "start": "09:00", "end": "10:00"},
        {"day": "Tuesday", "start": "09:00", "end": "10:00"},
        {"day": "Wednesday", "start": "09:00", "end": "10:00"}
    ]

    availability = {
        1: [
            {
                "day_of_week": day,
                "start_time": "09:00",
                "end_time": "10:00",
                "is_available": True
            }
            for day in ["Monday", "Tuesday", "Wednesday"]
        ]
    }

    schedule, message = assign_subjects(
        subjects,
        slots,
        availability
    )

    assert len(schedule) == 3
    assert len({item["day"] for item in schedule}) == 3
    assert message == "Subjects distributed successfully"


def test_insufficient_slots_for_required_weekly_classes():
    subjects = [
        {"name": "Java", "classes_per_week": 3, "faculty_id": 1}
    ]

    slots = [
        {"day": "Monday", "start": "09:00", "end": "10:00"},
        {"day": "Tuesday", "start": "09:00", "end": "10:00"}
    ]

    availability = {
        1: [
            {
                "day_of_week": day,
                "start_time": "09:00",
                "end_time": "10:00",
                "is_available": True
            }
            for day in ["Monday", "Tuesday"]
        ]
    }

    schedule, message = assign_subjects(
        subjects,
        slots,
        availability
    )

    assert len(schedule) == 2
    assert message == "Not enough suitable slots for Java"


def test_subject_with_zero_required_classes():
    subjects = [
        {"name": "Java", "classes_per_week": 0, "faculty_id": 1}
    ]

    slots = [
        {"day": "Monday", "start": "09:00", "end": "10:00"}
    ]

    schedule, message = assign_subjects(subjects, slots)

    assert len(schedule) == 0
    assert message == "Subjects distributed successfully"


def test_negative_required_classes_are_rejected():
    subjects = [
        {"name": "Java", "classes_per_week": -2, "faculty_id": 1}
    ]

    slots = [
        {"day": "Monday", "start": "09:00", "end": "10:00"}
    ]

    schedule, message = assign_subjects(subjects, slots)

    assert len(schedule) == 0
    assert message == "Invalid classes_per_week for Java"


def test_missing_classes_per_week_defaults_to_one():
    subjects = [
        {"name": "Java", "faculty_id": 1}
    ]

    slots = [
        {"day": "Monday", "start": "09:00", "end": "10:00"}
    ]

    schedule, message = assign_subjects(subjects, slots)

    assert len(schedule) == 1
    assert message == "Subjects distributed successfully"


def test_zero_length_lecture_is_rejected():
    subjects = [
        {"name": "Java", "classes_per_week": 1}
    ]

    slots = [
        {"day": "Monday", "start": "09:00", "end": "09:00"}
    ]

    schedule, message = assign_subjects(subjects, slots)

    assert len(schedule) == 0
    assert message == "Not enough suitable slots for Java"


def test_invalid_time_format_is_rejected():
    subjects = [
        {"name": "Java", "classes_per_week": 1}
    ]

    slots = [
        {"day": "Monday", "start": "nine", "end": "10:00"}
    ]

    schedule, message = assign_subjects(subjects, slots)

    assert len(schedule) == 0
    assert message == "Not enough suitable slots for Java"


def test_impossible_clock_time_is_rejected():
    subjects = [
        {"name": "Java", "classes_per_week": 1}
    ]

    slots = [
        {"day": "Monday", "start": "25:90", "end": "26:00"}
    ]

    schedule, message = assign_subjects(subjects, slots)

    assert len(schedule) == 0
    assert message == "Not enough suitable slots for Java"


def test_missing_start_time_is_rejected():
    subjects = [
        {"name": "Java", "classes_per_week": 1}
    ]

    slots = [
        {"day": "Monday", "end": "10:00"}
    ]

    schedule, message = assign_subjects(subjects, slots)

    assert len(schedule) == 0
    assert message == "Not enough suitable slots for Java"
