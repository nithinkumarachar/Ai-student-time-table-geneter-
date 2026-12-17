from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.personal_subject import PersonalSubject
from app.models.personal_study_task import PersonalStudyTask
from app.algorithms.student_intelligence import analyze_student_performance

from app.schemas.personal_study_task import (
    StudyTaskCreate,
    StudyTaskStatusUpdate,
    StudyTaskRescheduleRequest,
)

router = APIRouter(prefix="/study-tasks", tags=["Personal Study Tasks"])


@router.post("/")
def create_task(
    data: StudyTaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    subject = db.query(PersonalSubject).filter(
        PersonalSubject.id == data.subject_id,
        PersonalSubject.user_id == current_user.id,
    ).first()

    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    task = PersonalStudyTask(
        user_id=current_user.id,
        subject_id=subject.id,
        title=data.title,
        scheduled_date=data.scheduled_date,
        duration_minutes=data.duration_minutes,
        priority=data.priority,
        origin="manual",
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    return {"message": "Study task created", "task_id": task.id}


@router.get("/")
def list_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tasks = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.user_id == current_user.id
    ).order_by(PersonalStudyTask.scheduled_date).all()

    return [
        {
            "id": task.id,
            "subject_id": task.subject_id,
            "title": task.title,
            "scheduled_date": task.scheduled_date,
            "duration_minutes": task.duration_minutes,
            "status": task.status,
            "priority": task.priority,
            "completed_at": task.completed_at,
        }
        for task in tasks
    ]


@router.patch("/{task_id}/status")
def update_task_status(
    task_id: int,
    data: StudyTaskStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.id == task_id,
        PersonalStudyTask.user_id == current_user.id,
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.status = data.status
    task.completed_at = (
        datetime.now(timezone.utc) if data.status == "completed" else None
    )
    db.commit()

    return {"message": "Task status updated", "status": task.status}


@router.post("/{task_id}/reschedule")
def reschedule_task(
    task_id: int,
    data: StudyTaskRescheduleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.id == task_id,
        PersonalStudyTask.user_id == current_user.id,
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if task.status != "missed":
        raise HTTPException(
            status_code=400,
            detail="Only missed tasks can be rescheduled",
        )

    subject = db.query(PersonalSubject).filter(
        PersonalSubject.id == task.subject_id,
        PersonalSubject.user_id == current_user.id,
    ).first()

    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    exam_date = subject.exam_date
    start_date = max(date.today(), task.scheduled_date) + timedelta(days=1)

    available_days = []

    search_days = (
        max(0, (exam_date - start_date).days)
        if exam_date
        else 30
    )

    for offset in range(search_days):
        candidate = start_date + timedelta(days=offset)

        if exam_date and candidate >= exam_date:
            break

        used_minutes = db.query(
            func.coalesce(func.sum(PersonalStudyTask.duration_minutes), 0)
        ).filter(
            PersonalStudyTask.user_id == current_user.id,
            PersonalStudyTask.scheduled_date == candidate,
            PersonalStudyTask.status == "planned",
            PersonalStudyTask.id != task.id,
        ).scalar()

        if used_minutes + task.duration_minutes <= data.daily_capacity_minutes:
            available_days.append((used_minutes, candidate))

    if available_days:
        _, best_date = min(available_days, key=lambda item: (item[0], item[1]))

        task.scheduled_date = best_date
        task.status = "planned"
        task.completed_at = None
        db.commit()

        return {
            "message": "Missed task rescheduled",
            "task_id": task.id,
            "new_date": best_date,
        }

    raise HTTPException(
        status_code=409,
        detail=(
            "No available study capacity before the exam date"
            if exam_date
            else "No available study capacity found in the next 30 days"
        ),
    )


@router.get("/analytics")
def study_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tasks = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.user_id == current_user.id
    ).all()

    subjects = db.query(PersonalSubject).filter(
        PersonalSubject.user_id == current_user.id
    ).all()

    total = len(tasks)
    completed = sum(t.status == "completed" for t in tasks)
    missed = sum(t.status == "missed" for t in tasks)
    planned = sum(t.status == "planned" for t in tasks)

    completed_minutes = sum(
        t.duration_minutes for t in tasks
        if t.status == "completed"
    )

    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    weekly_minutes = {
        week_start + timedelta(days=offset): 0
        for offset in range(7)
    }

    for task in tasks:
        if task.status == "completed" and task.completed_at:
            completed_day = task.completed_at.date()
            if completed_day in weekly_minutes:
                weekly_minutes[completed_day] += task.duration_minutes

    weekly_study_activity = [
        {
            "date": day.isoformat(),
            "day": day.strftime("%a"),
            "minutes": minutes,
            "hours": round(minutes / 60, 2),
        }
        for day, minutes in weekly_minutes.items()
    ]

    subject_analytics = []

    for subject in subjects:
        subject_tasks = [
            t for t in tasks if t.subject_id == subject.id
        ]

        subject_completed = sum(
            t.status == "completed" for t in subject_tasks
        )
        subject_total = len(subject_tasks)

        subject_analytics.append({
            "subject_id": subject.id,
            "subject": subject.name,
            "total_tasks": subject_total,
            "completed_tasks": subject_completed,
            "missed_tasks": sum(
                t.status == "missed" for t in subject_tasks
            ),
            "completion_rate": round(
                subject_completed / subject_total * 100, 1
            ) if subject_total else 0,
            "completed_minutes": sum(
                t.duration_minutes for t in subject_tasks
                if t.status == "completed"
            ),
            "syllabus_progress": round(
                subject.completed_chapters / subject.total_chapters * 100, 1
            ) if subject.total_chapters else 0,
        })

    return {
        "total_tasks": total,
        "completed_tasks": completed,
        "missed_tasks": missed,
        "planned_tasks": planned,
        "completion_rate": round(
            completed / total * 100, 1
        ) if total else 0,
        "completed_study_minutes": completed_minutes,
        "completed_study_hours": round(completed_minutes / 60, 2),
        "weekly_study_activity": weekly_study_activity,
        "subjects": subject_analytics,
    }

@router.get("/intelligence")
def student_intelligence(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    subjects = db.query(PersonalSubject).filter(
        PersonalSubject.user_id == current_user.id
    ).all()

    tasks = db.query(PersonalStudyTask).filter(
        PersonalStudyTask.user_id == current_user.id
    ).all()

    return analyze_student_performance(subjects, tasks)
