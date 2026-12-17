from datetime import date

import pytest

from app.algorithms.study_planner import (
    calculate_priority,
    generate_study_plan,
)


def test_exam_urgency_increases_priority():
    today = date(2026, 12, 15)

    urgent = {
        "name": "Mathematics",
        "difficulty": 3,
        "exam_date": today + __import__("datetime").timedelta(days=2),
        "total_chapters": 10,
        "completed_chapters": 2,
        "weekly_target_minutes": 300,
    }

    distant = dict(urgent, exam_date=today + __import__("datetime").timedelta(days=60))

    assert calculate_priority(urgent, today) > calculate_priority(distant, today)


def test_plan_respects_daily_capacity():
    subjects = [
        {"name": "Maths", "weekly_target_minutes": 300},
        {"name": "Physics", "weekly_target_minutes": 300},
    ]

    plan = generate_study_plan(
        subjects,
        start_date=date(2026, 12, 15),
        days=7,
        daily_minutes=90,
    )

    for day in {item["date"] for item in plan}:
        total = sum(
            item["duration_minutes"]
            for item in plan
            if item["date"] == day
        )
        assert total <= 90


def test_plan_uses_only_requested_subjects():
    subjects = [
        {"name": "Maths", "weekly_target_minutes": 120},
        {"name": "Physics", "weekly_target_minutes": 120},
    ]

    plan = generate_study_plan(subjects, date(2026, 12, 15))

    assert plan
    assert {item["subject"] for item in plan} <= {"Maths", "Physics"}


def test_invalid_chapter_progress_is_rejected():
    with pytest.raises(ValueError):
        generate_study_plan([
            {
                "name": "Maths",
                "total_chapters": 5,
                "completed_chapters": 8,
            }
        ])


def test_empty_subjects_return_empty_plan():
    assert generate_study_plan([]) == []


def test_existing_planned_tasks_reduce_subject_target():
    start = date(2026, 12, 15)
    subjects = [
        {"id": 1, "name": "Maths", "weekly_target_minutes": 120}
    ]
    existing = [
        {
            "subject_id": 1,
            "scheduled_date": start,
            "duration_minutes": 60,
            "status": "planned",
        }
    ]

    plan = generate_study_plan(
        subjects, start_date=start, days=7,
        daily_minutes=120, existing_tasks=existing,
    )

    assert sum(task["duration_minutes"] for task in plan) == 60


def test_existing_planned_tasks_reduce_daily_capacity():
    start = date(2026, 12, 15)
    subjects = [
        {"id": 1, "name": "Physics", "weekly_target_minutes": 180}
    ]
    existing = [
        {
            "subject_id": 1,
            "scheduled_date": start,
            "duration_minutes": 90,
            "status": "planned",
        }
    ]

    plan = generate_study_plan(
        subjects, start_date=start, days=3,
        daily_minutes=120, existing_tasks=existing,
    )

    first_day_total = sum(
        task["duration_minutes"]
        for task in plan
        if task["date"] == start.isoformat()
    )
    assert first_day_total <= 30


def test_completed_and_missed_tasks_do_not_reduce_new_plan():
    start = date(2026, 12, 15)
    subjects = [
        {"id": 1, "name": "Chemistry", "weekly_target_minutes": 120}
    ]
    existing = [
        {
            "subject_id": 1,
            "scheduled_date": start,
            "duration_minutes": 120,
            "status": "completed",
        },
        {
            "subject_id": 1,
            "scheduled_date": start,
            "duration_minutes": 120,
            "status": "missed",
        },
    ]

    plan = generate_study_plan(
        subjects, start_date=start, days=1,
        daily_minutes=120, existing_tasks=existing,
    )

    assert sum(task["duration_minutes"] for task in plan) == 120


def test_missed_sessions_increase_subject_priority():
    start = date(2026, 12, 15)
    subjects = [
        {"id": 1, "name": "Maths", "weekly_target_minutes": 60},
        {"id": 2, "name": "Physics", "weekly_target_minutes": 60},
    ]
    missed_tasks = [
        {"subject_id": 1, "status": "missed", "duration_minutes": 30},
        {"subject_id": 1, "status": "missed", "duration_minutes": 30},
    ]

    plan = generate_study_plan(
        subjects,
        start_date=start,
        days=1,
        daily_minutes=60,
        existing_tasks=missed_tasks,
    )

    assert plan[0]["subject"] == "Maths"
    assert plan[0]["priority"] > calculate_priority(subjects[0], start)


def test_balanced_blocks_give_multiple_subjects_daily_attention():
    subjects = [
        {"id": 1, "name": "Maths", "weekly_target_minutes": 120},
        {"id": 2, "name": "Physics", "weekly_target_minutes": 120},
        {"id": 3, "name": "Chemistry", "weekly_target_minutes": 120},
    ]

    plan = generate_study_plan(
        subjects,
        start_date=date(2026, 12, 15),
        days=1,
        daily_minutes=120,
    )

    assert {task["subject"] for task in plan} == {
        "Maths", "Physics", "Chemistry"
    }
    assert all(task["duration_minutes"] <= 30 for task in plan)
    assert sum(task["duration_minutes"] for task in plan) <= 120


def test_low_recent_completion_reduces_daily_workload():
    subjects = [{"id": 1, "name": "Maths", "weekly_target_minutes": 300}]
    history = [{"status": "completed"}] + [{"status": "missed"}] * 3
    plan = generate_study_plan(subjects, start_date=date(2026, 12, 15), days=1, daily_minutes=120, performance_history=history)
    assert sum(task["duration_minutes"] for task in plan) <= 90


def test_plan_never_schedules_subject_on_or_after_exam_date():
    start = date(2026, 12, 15)
    exam = date(2026, 12, 17)
    subjects = [
        {
            "id": 1,
            "name": "Mathematics",
            "exam_date": exam,
            "weekly_target_minutes": 300,
        }
    ]

    plan = generate_study_plan(
        subjects, start_date=start, days=5, daily_minutes=120
    )

    assert plan
    assert all(
        date.fromisoformat(task["date"]) < exam
        for task in plan
    )


def test_other_subjects_remain_scheduled_after_an_exam():
    start = date(2026, 12, 15)
    exam = date(2026, 12, 17)
    subjects = [
        {
            "id": 1,
            "name": "Mathematics",
            "exam_date": exam,
            "weekly_target_minutes": 300,
        },
        {
            "id": 2,
            "name": "Physics",
            "weekly_target_minutes": 300,
        },
    ]

    plan = generate_study_plan(
        subjects, start_date=start, days=5, daily_minutes=120
    )

    assert any(
        task["subject"] == "Physics"
        and date.fromisoformat(task["date"]) >= exam
        for task in plan
    )
    assert not any(
        task["subject"] == "Mathematics"
        and date.fromisoformat(task["date"]) >= exam
        for task in plan
    )
