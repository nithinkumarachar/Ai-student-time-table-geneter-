from app.algorithms.conflict_checker import check_conflicts


def test_no_conflict_when_resources_unassigned():
    entries = [
        {
            "day": "Monday",
            "start": "09:00",
            "end": "10:00",
            "faculty_id": None,
            "room": None
        },
        {
            "day": "Monday",
            "start": "09:30",
            "end": "10:30",
            "faculty_id": None,
            "room": None
        }
    ]

    assert check_conflicts(entries) == []


def test_detect_same_faculty_and_room_conflict():
    entries = [
        {
            "day": "Monday",
            "start": "09:00",
            "end": "10:00",
            "faculty_id": 1,
            "room": "A101"
        },
        {
            "day": "Monday",
            "start": "09:30",
            "end": "10:30",
            "faculty_id": 1,
            "room": "A101"
        }
    ]

    conflicts = check_conflicts(entries)

    assert len(conflicts) == 1
    assert "Faculty conflict" in conflicts[0]["reasons"]
    assert "Room conflict" in conflicts[0]["reasons"]
