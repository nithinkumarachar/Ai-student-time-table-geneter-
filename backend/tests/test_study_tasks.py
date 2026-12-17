from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.algorithms.student_intelligence import analyze_student_performance
from app.models.user import User
from app.models.personal_subject import PersonalSubject
from app.models.personal_study_task import PersonalStudyTask
from app.schemas.personal_subject import PersonalSubjectCreate
from app.schemas.personal_study_task import (
    StudyTaskCreate,
    StudyTaskStatusUpdate,
    StudyTaskRescheduleRequest,
)
from app.routes.personal_subjects import create_subject
from app.routes.study_tasks import (
    create_task,
    list_tasks,
    update_task_status,
    reschedule_task,
    study_analytics,
    student_intelligence,
)


@pytest.fixture
def setup_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSession()

    student_a = User(
        full_name="Student A",
        email="a@example.com",
        hashed_password="test",
    )
    student_b = User(
        full_name="Student B",
        email="b@example.com",
        hashed_password="test",
    )

    db.add_all([student_a, student_b])
    db.commit()
    db.refresh(student_a)
    db.refresh(student_b)

    yield db, student_a, student_b

    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def make_subject(db, student):
    return create_subject(
        PersonalSubjectCreate(name="Mathematics"),
        db,
        student,
    )


def make_task(db, student, subject_id, scheduled_date=None):
    return create_task(
        StudyTaskCreate(
            subject_id=subject_id,
            title="Study algebra",
            scheduled_date=scheduled_date or date.today(),
            duration_minutes=60,
        ),
        db,
        student,
    )


def test_student_can_create_study_task(setup_db):
    db, student_a, _ = setup_db
    subject = make_subject(db, student_a)

    result = make_task(db, student_a, subject["id"])

    assert result["task_id"] is not None
    assert len(list_tasks(db, student_a)) == 1


def test_student_cannot_create_task_for_another_students_subject(setup_db):
    db, student_a, student_b = setup_db
    subject = make_subject(db, student_a)

    with pytest.raises(HTTPException) as error:
        make_task(db, student_b, subject["id"])

    assert error.value.status_code == 404


def test_students_only_see_own_tasks(setup_db):
    db, student_a, student_b = setup_db
    subject = make_subject(db, student_a)
    make_task(db, student_a, subject["id"])

    assert len(list_tasks(db, student_a)) == 1
    assert list_tasks(db, student_b) == []


def test_student_cannot_update_another_students_task(setup_db):
    db, student_a, student_b = setup_db
    subject = make_subject(db, student_a)
    result = make_task(db, student_a, subject["id"])

    with pytest.raises(HTTPException) as error:
        update_task_status(
            result["task_id"],
            StudyTaskStatusUpdate(status="completed"),
            db,
            student_b,
        )

    assert error.value.status_code == 404


def test_student_can_mark_task_completed(setup_db):
    db, student_a, _ = setup_db
    subject = make_subject(db, student_a)
    result = make_task(db, student_a, subject["id"])

    response = update_task_status(
        result["task_id"],
        StudyTaskStatusUpdate(status="completed"),
        db,
        student_a,
    )

    assert response["status"] == "completed"

    task = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.id == result["task_id"]
    ).first()

    assert task.completed_at is not None


def test_missed_task_reschedules_with_daily_capacity(setup_db):
    db, student_a, _ = setup_db
    subject = make_subject(db, student_a)

    result = make_task(db, student_a, subject["id"])

    update_task_status(
        result["task_id"],
        StudyTaskStatusUpdate(status="missed"),
        db,
        student_a,
    )

    tomorrow = date.today() + timedelta(days=1)

    blocker = PersonalStudyTask(
        user_id=student_a.id,
        subject_id=subject["id"],
        title="Existing study task",
        scheduled_date=tomorrow,
        duration_minutes=60,
        status="planned",
    )
    db.add(blocker)
    db.commit()

    response = reschedule_task(
        result["task_id"],
        StudyTaskRescheduleRequest(daily_capacity_minutes=60),
        db,
        student_a,
    )

    assert response["new_date"] == tomorrow + timedelta(days=1)

    task = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.id == result["task_id"]
    ).first()

    assert task.status == "planned"

from app.schemas.study_plan import StudyPlanRequest

from app.routes.study_plans import generate_and_save_personal_plan


def test_generated_study_plan_is_saved_to_database(setup_db):
    db, student_a, _ = setup_db
    subject = create_subject(
        PersonalSubjectCreate(
            name="Mathematics",
            weekly_target_minutes=120,
        ),
        db,
        student_a,
    )

    response = generate_and_save_personal_plan(
        StudyPlanRequest(days=7, daily_minutes=120),
        db,
        student_a,
    )

    saved_tasks = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.user_id == student_a.id
    ).all()

    assert response["sessions_saved"] > 0
    assert len(saved_tasks) == response["sessions_saved"]
    assert all(task.subject_id == subject["id"] for task in saved_tasks)
    assert all(task.status == "planned" for task in saved_tasks)


def test_student_cannot_generate_tasks_from_another_students_subjects(setup_db):
    db, student_a, student_b = setup_db
    make_subject(db, student_a)

    response = generate_and_save_personal_plan(
        StudyPlanRequest(days=7, daily_minutes=120),
        db,
        student_b,
    )

    assert response["sessions_saved"] == 0
    assert db.query(PersonalStudyTask).filter(
        PersonalStudyTask.user_id == student_b.id
    ).count() == 0


def test_missed_task_is_not_rescheduled_after_exam_date(setup_db):
    db, student_a, _ = setup_db
    exam_date = date.today() + timedelta(days=1)

    subject = create_subject(
        PersonalSubjectCreate(
            name="Mathematics",
            exam_date=exam_date,
        ),
        db,
        student_a,
    )

    result = make_task(db, student_a, subject["id"])

    update_task_status(
        result["task_id"],
        StudyTaskStatusUpdate(status="missed"),
        db,
        student_a,
    )

    with pytest.raises(HTTPException) as error:
        reschedule_task(
            result["task_id"],
            StudyTaskRescheduleRequest(daily_capacity_minutes=120),
            db,
            student_a,
        )

    assert error.value.status_code == 409

    task = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.id == result["task_id"]
    ).first()

    assert task.status == "missed"


def test_study_analytics_calculates_real_performance(setup_db):
    db, student_a, _ = setup_db
    subject = create_subject(
        PersonalSubjectCreate(
            name="Mathematics",
            total_chapters=4,
            completed_chapters=2,
        ),
        db,
        student_a,
    )

    first = make_task(db, student_a, subject["id"])
    second = make_task(db, student_a, subject["id"])

    update_task_status(
        first["task_id"],
        StudyTaskStatusUpdate(status="completed"),
        db,
        student_a,
    )
    update_task_status(
        second["task_id"],
        StudyTaskStatusUpdate(status="missed"),
        db,
        student_a,
    )

    result = study_analytics(db, student_a)

    assert result["total_tasks"] == 2
    assert result["completed_tasks"] == 1
    assert result["missed_tasks"] == 1
    assert result["planned_tasks"] == 0
    assert result["completion_rate"] == 50.0
    assert result["completed_study_minutes"] == 60
    assert result["subjects"][0]["syllabus_progress"] == 50.0


def test_study_analytics_only_shows_own_data(setup_db):
    db, student_a, student_b = setup_db
    subject = make_subject(db, student_a)
    task = make_task(db, student_a, subject["id"])

    update_task_status(
        task["task_id"],
        StudyTaskStatusUpdate(status="completed"),
        db,
        student_a,
    )

    result = study_analytics(db, student_b)

    assert result["total_tasks"] == 0
    assert result["completed_tasks"] == 0
    assert result["subjects"] == []


def test_study_analytics_handles_empty_data(setup_db):
    db, student_a, _ = setup_db

    result = study_analytics(db, student_a)

    assert result["total_tasks"] == 0
    assert result["completion_rate"] == 0
    assert result["completed_study_minutes"] == 0
    assert result["subjects"] == []

def test_intelligence_handles_empty_data():
    result = analyze_student_performance([], [])

    assert result["total_tasks"] == 0
    assert result["completion_rate"] == 0
    assert result["recommendation_count"] == 1
    assert result["recommendations"][0]["type"] == "getting_started"


def test_intelligence_detects_low_completion_and_missed_sessions(setup_db):
    db, student_a, student_b = setup_db
    subject = PersonalSubject(
        user_id=student_a.id,
        name="Mathematics",
        difficulty=4,
        total_chapters=10,
        completed_chapters=2,
    )
    db.add(subject)
    db.commit()
    db.refresh(subject)

    for index, status in enumerate(
        ["completed", "missed", "missed", "missed"]
    ):
        db.add(PersonalStudyTask(
            user_id=student_a.id,
            subject_id=subject.id,
            title=f"Study session {index}",
            scheduled_date=date.today(),
            duration_minutes=30,
            status=status,
        ))
    db.commit()

    result = student_intelligence(db, student_a)
    types = {item["type"] for item in result["recommendations"]}

    assert result["completion_rate"] == 25
    assert result["missed_tasks"] == 3
    assert "workload" in types
    assert "consistency" in types
    assert "subject_consistency" in types


def test_intelligence_detects_upcoming_exam(setup_db):
    db, student_a, student_b = setup_db
    subject = PersonalSubject(
        user_id=student_a.id,
        name="Physics",
        difficulty=5,
        exam_date=date.today() + timedelta(days=5),
        total_chapters=10,
        completed_chapters=2,
    )
    db.add(subject)
    db.commit()

    result = student_intelligence(db, student_a)
    exam_recommendations = [
        item for item in result["recommendations"]
        if item["type"] == "exam_readiness"
    ]

    assert len(exam_recommendations) == 1
    assert exam_recommendations[0]["severity"] == "high"


def test_intelligence_only_analyzes_current_student_data(setup_db):
    db, student_a, student_b = setup_db

    subject_a = PersonalSubject(
        user_id=student_a.id,
        name="Student A Subject",
        total_chapters=5,
        completed_chapters=1,
    )
    subject_b = PersonalSubject(
        user_id=student_b.id,
        name="Student B Subject",
        total_chapters=5,
        completed_chapters=4,
    )
    db.add_all([subject_a, subject_b])
    db.commit()

    result = student_intelligence(db, student_b)

    assert len(result["subjects"]) == 1
    assert result["subjects"][0]["subject"] == "Student B Subject"



def test_missed_task_uses_least_loaded_available_day(setup_db):
    db, student_a, _ = setup_db
    subject = make_subject(db, student_a)
    result = make_task(db, student_a, subject["id"])

    update_task_status(
        result["task_id"],
        StudyTaskStatusUpdate(status="missed"),
        db,
        student_a,
    )

    tomorrow = date.today() + timedelta(days=1)
    day_after = tomorrow + timedelta(days=1)
    subject_obj = db.query(PersonalSubject).filter(PersonalSubject.id == subject['id']).first()
    subject_obj.exam_date = day_after + timedelta(days=1)

    db.add_all([
        PersonalStudyTask(
            user_id=student_a.id,
            subject_id=subject["id"],
            title="Busy day task",
            scheduled_date=tomorrow,
            duration_minutes=90,
            status="planned",
        ),
        PersonalStudyTask(
            user_id=student_a.id,
            subject_id=subject["id"],
            title="Lighter day task",
            scheduled_date=day_after,
            duration_minutes=30,
            status="planned",
        ),
    ])
    db.commit()

    response = reschedule_task(
        result["task_id"],
        StudyTaskRescheduleRequest(daily_capacity_minutes=180),
        db,
        student_a,
    )

    assert response["new_date"] == day_after

def test_saved_planned_task_priority_updates_after_difficulty_change(setup_db):
    db, student_a, _ = setup_db
    subject_data = create_subject(
        PersonalSubjectCreate(name="Mathematics", weekly_target_minutes=120),
        db,
        student_a,
    )
    subject = db.query(PersonalSubject).filter(
        PersonalSubject.id == subject_data["id"]
    ).first()

    result = make_task(db, student_a, subject.id, date.today())
    task = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.id == result["task_id"]
    ).first()

    task.priority = 1
    subject.difficulty = 5
    db.commit()

    generate_and_save_personal_plan(
        StudyPlanRequest(days=7, daily_minutes=120),
        db,
        student_a,
    )

    db.refresh(task)
    from app.algorithms.study_planner import calculate_priority
    assert task.priority == calculate_priority(subject)
    assert task.priority > 1


def test_regeneration_replaces_generated_tasks_and_preserves_manual_tasks(setup_db):
    db, student_a, _ = setup_db
    subject = create_subject(
        PersonalSubjectCreate(
            name="Mathematics",
            weekly_target_minutes=240,
        ),
        db,
        student_a,
    )

    manual_result = make_task(db, student_a, subject["id"], date.today())
    manual_id = manual_result["task_id"]

    first = generate_and_save_personal_plan(
        StudyPlanRequest(days=7, daily_minutes=120),
        db,
        student_a,
    )

    first_generated_ids = {
        task.id for task in db.query(PersonalStudyTask).filter(
            PersonalStudyTask.user_id == student_a.id,
            PersonalStudyTask.origin == "generated",
            PersonalStudyTask.status == "planned",
        ).all()
    }

    second = generate_and_save_personal_plan(
        StudyPlanRequest(days=7, daily_minutes=120),
        db,
        student_a,
    )

    manual_task = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.id == manual_id
    ).first()

    generated_tasks = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.user_id == student_a.id,
        PersonalStudyTask.origin == "generated",
        PersonalStudyTask.status == "planned",
    ).all()

    assert manual_task is not None
    assert manual_task.origin == "manual"
    assert second["sessions_saved"] == len(generated_tasks)
    assert len(generated_tasks) == first["sessions_saved"]
    assert not first_generated_ids.intersection(
        {task.id for task in generated_tasks}
    )


def test_regeneration_preserves_completed_and_missed_generated_tasks(setup_db):
    db, student_a, _ = setup_db
    subject = create_subject(
        PersonalSubjectCreate(
            name="Physics",
            weekly_target_minutes=240,
        ),
        db,
        student_a,
    )

    completed = PersonalStudyTask(
        user_id=student_a.id,
        subject_id=subject["id"],
        title="Completed generated session",
        scheduled_date=date.today(),
        duration_minutes=30,
        status="completed",
        origin="generated",
    )
    missed = PersonalStudyTask(
        user_id=student_a.id,
        subject_id=subject["id"],
        title="Missed generated session",
        scheduled_date=date.today(),
        duration_minutes=30,
        status="missed",
        origin="generated",
    )
    db.add_all([completed, missed])
    db.commit()
    completed_id = completed.id
    missed_id = missed.id

    generate_and_save_personal_plan(
        StudyPlanRequest(days=7, daily_minutes=120),
        db,
        student_a,
    )

    db.expire_all()
    completed_after = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.id == completed_id
    ).first()
    missed_after = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.id == missed_id
    ).first()

    assert completed_after is not None
    assert completed_after.status == "completed"
    assert missed_after is not None
    assert missed_after.status == "missed"


def test_regeneration_preserves_generated_tasks_outside_requested_window(setup_db):
    db, student_a, _ = setup_db
    subject = create_subject(
        PersonalSubjectCreate(
            name="Chemistry",
            weekly_target_minutes=240,
        ),
        db,
        student_a,
    )

    future_task = PersonalStudyTask(
        user_id=student_a.id,
        subject_id=subject["id"],
        title="Future generated session",
        scheduled_date=date.today() + timedelta(days=10),
        duration_minutes=45,
        status="planned",
        origin="generated",
    )
    db.add(future_task)
    db.commit()
    future_task_id = future_task.id

    generate_and_save_personal_plan(
        StudyPlanRequest(days=7, daily_minutes=120),
        db,
        student_a,
    )

    db.expire_all()
    preserved = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.id == future_task_id
    ).first()

    assert preserved is not None
    assert preserved.origin == "generated"
    assert preserved.status == "planned"
    assert preserved.scheduled_date == date.today() + timedelta(days=10)


def test_regeneration_preserves_another_students_generated_tasks(setup_db):
    db, student_a, student_b = setup_db
    subject_a = create_subject(
        PersonalSubjectCreate(name="Mathematics", weekly_target_minutes=240),
        db,
        student_a,
    )
    subject_b = create_subject(
        PersonalSubjectCreate(name="Physics", weekly_target_minutes=240),
        db,
        student_b,
    )

    other_task = PersonalStudyTask(
        user_id=student_b.id,
        subject_id=subject_b["id"],
        title="Student B generated session",
        scheduled_date=date.today() + timedelta(days=1),
        duration_minutes=45,
        status="planned",
        origin="generated",
    )
    db.add(other_task)
    db.commit()
    other_task_id = other_task.id

    generate_and_save_personal_plan(
        StudyPlanRequest(days=7, daily_minutes=120),
        db,
        student_a,
    )

    db.expire_all()
    preserved = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.id == other_task_id
    ).first()

    assert preserved is not None
    assert preserved.user_id == student_b.id
    assert preserved.subject_id == subject_b["id"]
    assert preserved.status == "planned"


def test_intelligence_calculates_subject_risk_score():
    today = date.today()
    subject = {
        "id": 101,
        "name": "Physics",
        "total_chapters": 10,
        "completed_chapters": 2,
        "exam_date": today + timedelta(days=5),
    }

    result = analyze_student_performance(
        [subject],
        [],
        today=today,
    )

    insight = result["subjects"][0]
    assert insight["risk_score"] == 72
    assert insight["risk_level"] == "high"


def test_intelligence_recommends_recovery_target_for_low_completion():
    subject = {"id": 201, "name": "Mathematics", "total_chapters": 5, "completed_chapters": 2}
    tasks = [
        {"subject_id": 201, "status": "completed"},
        {"subject_id": 201, "status": "missed"},
        {"subject_id": 201, "status": "missed"},
        {"subject_id": 201, "status": "missed"},
    ]

    result = analyze_student_performance([subject], tasks)
    recovery = [
        item for item in result["recommendations"]
        if item["type"] == "recovery_plan"
    ]

    assert len(recovery) == 1
    assert recovery[0]["action"] == "Start with 25-minute sessions"


def test_missed_task_searches_beyond_30_days_before_exam(setup_db):
    db, student_a, _ = setup_db
    subject = make_subject(db, student_a)
    result = make_task(db, student_a, subject["id"])

    update_task_status(
        result["task_id"],
        StudyTaskStatusUpdate(status="missed"),
        db,
        student_a,
    )

    start = date.today() + timedelta(days=1)
    target = start + timedelta(days=30)

    subject_obj = db.query(PersonalSubject).filter(
        PersonalSubject.id == subject["id"]
    ).first()
    subject_obj.exam_date = target + timedelta(days=1)

    db.add_all([
        PersonalStudyTask(
            user_id=student_a.id,
            subject_id=subject["id"],
            title="Existing full-day workload",
            scheduled_date=start + timedelta(days=offset),
            duration_minutes=120,
            status="planned",
        )
        for offset in range(30)
    ])
    db.commit()

    response = reschedule_task(
        result["task_id"],
        StudyTaskRescheduleRequest(daily_capacity_minutes=120),
        db,
        student_a,
    )

    assert response["new_date"] == target


def test_weekly_study_activity_uses_completion_dates(setup_db):
    db, student_a, _ = setup_db
    subject = make_subject(db, student_a)
    task = make_task(db, student_a, subject["id"])

    completed_at = datetime.now(timezone.utc)
    db_task = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.id == task["task_id"]
    ).first()
    db_task.status = "completed"
    db_task.completed_at = completed_at
    db.commit()

    result = study_analytics(db, student_a)
    activity = result["weekly_study_activity"]

    assert len(activity) == 7
    assert sum(day["minutes"] for day in activity) == 60
    completed_day = completed_at.date().isoformat()
    matching_day = next(day for day in activity if day["date"] == completed_day)
    assert matching_day["minutes"] == 60


def test_weekly_study_activity_excludes_planned_and_missed(setup_db):
    db, student_a, _ = setup_db
    subject = make_subject(db, student_a)

    for status in ["planned", "missed"]:
        db.add(PersonalStudyTask(
            user_id=student_a.id,
            subject_id=subject["id"],
            title=f"{status} session",
            scheduled_date=date.today(),
            duration_minutes=90,
            status=status,
        ))
    db.commit()

    result = study_analytics(db, student_a)

    assert len(result["weekly_study_activity"]) == 7
    assert sum(day["minutes"] for day in result["weekly_study_activity"]) == 0


def test_weekly_study_activity_only_shows_own_data(setup_db):
    db, student_a, student_b = setup_db
    subject_a = make_subject(db, student_a)
    subject_b = make_subject(db, student_b)

    for student, subject in [(student_a, subject_a), (student_b, subject_b)]:
        db.add(PersonalStudyTask(
            user_id=student.id,
            subject_id=subject["id"],
            title="Completed session",
            scheduled_date=date.today(),
            duration_minutes=45,
            status="completed",
            completed_at=datetime.now(timezone.utc),
        ))
    db.commit()

    result_a = study_analytics(db, student_a)
    result_b = study_analytics(db, student_b)

    assert sum(day["minutes"] for day in result_a["weekly_study_activity"]) == 45
    assert sum(day["minutes"] for day in result_b["weekly_study_activity"]) == 45



def test_study_plan_preview_reserves_manual_tasks_only(setup_db, monkeypatch):
    from app.schemas.study_plan import StudyPlanRequest
    from app.routes import study_plans

    db, student, _ = setup_db
    subject = make_subject(db, student)

    manual_task = PersonalStudyTask(
        user_id=student.id,
        subject_id=subject["id"],
        title="Manual session",
        scheduled_date=date.today(),
        duration_minutes=60,
        status="planned",
        origin="manual",
    )
    generated_task = PersonalStudyTask(
        user_id=student.id,
        subject_id=subject["id"],
        title="Old generated session",
        scheduled_date=date.today(),
        duration_minutes=60,
        status="planned",
        origin="generated",
    )
    db.add_all([manual_task, generated_task])
    db.commit()

    captured = {}

    def fake_generate_study_plan(**kwargs):
        captured["existing_tasks"] = kwargs["existing_tasks"]
        return []

    monkeypatch.setattr(
        study_plans,
        "generate_study_plan",
        fake_generate_study_plan,
    )

    study_plans.generate_personal_plan(
        StudyPlanRequest(days=7, daily_minutes=120),
        db,
        student,
    )

    assert [task.id for task in captured["existing_tasks"]] == [
        manual_task.id
    ]
