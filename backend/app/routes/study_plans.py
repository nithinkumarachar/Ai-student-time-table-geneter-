from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.personal_subject import PersonalSubject
from app.models.personal_study_task import PersonalStudyTask
from app.auth.dependencies import get_current_user
from app.schemas.study_plan import StudyPlanRequest, StudyPlanSaveRequest
from app.algorithms.study_planner import generate_study_plan, calculate_priority

router = APIRouter(prefix="/study-plans", tags=["Personal Study Planner"])

def get_existing_planned_tasks(db, current_user, days):
    from datetime import date, timedelta

    start_date = date.today()
    return db.query(PersonalStudyTask).filter(
        PersonalStudyTask.user_id == current_user.id,
        PersonalStudyTask.status == "planned",
        PersonalStudyTask.scheduled_date >= start_date,
        PersonalStudyTask.scheduled_date < start_date + timedelta(days=days),
    ).all()


def get_recent_performance_history(db, current_user):
    from datetime import date, timedelta

    today = date.today()
    return db.query(PersonalStudyTask).filter(
        PersonalStudyTask.user_id == current_user.id,
        PersonalStudyTask.status.in_(["completed", "missed"]),
        PersonalStudyTask.scheduled_date >= today - timedelta(days=14),
        PersonalStudyTask.scheduled_date < today,
    ).all()



def get_performance_metrics(requested_minutes, history):
    completed = sum(1 for task in history if task.status == "completed")
    missed = sum(1 for task in history if task.status == "missed")
    total = completed + missed
    rate = round(completed / total * 100, 1) if total else None
    adjusted = total >= 3 and completed / total < 0.5
    effective = max(30, int(requested_minutes * 0.75)) if adjusted else requested_minutes
    return {
        "requested_daily_minutes": requested_minutes,
        "effective_daily_minutes": effective,
        "completion_rate": rate,
        "workload_adjusted": adjusted,
    }


@router.post("/generate")
def generate_personal_plan(
    request: StudyPlanRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    subjects = db.query(PersonalSubject).filter(
        PersonalSubject.user_id == current_user.id
    ).all()

    performance_history = get_recent_performance_history(db, current_user)
    metrics = get_performance_metrics(request.daily_minutes, performance_history)

    plan = generate_study_plan(
        subjects=subjects,
        days=request.days,
        daily_minutes=request.daily_minutes,
        existing_tasks=[
            task for task in get_existing_planned_tasks(
                db, current_user, request.days
            )
            if task.origin == "manual"
        ],
        performance_history=performance_history,
    )

    return {
        "days_requested": request.days,
        "daily_capacity_minutes": metrics["effective_daily_minutes"],
        **metrics,
        "sessions_generated": len(plan),
        "total_study_minutes": sum(
            item["duration_minutes"] for item in plan
        ),
        "plan": plan,
    }


@router.post("/generate-and-save")
def generate_and_save_personal_plan(
    request: StudyPlanSaveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from datetime import date, timedelta

    today = date.today()
    end_date = today + timedelta(days=request.days)

    subjects = db.query(PersonalSubject).filter(
        PersonalSubject.user_id == current_user.id
    ).all()
    subject_by_id = {subject.id: subject for subject in subjects}

    existing_tasks = get_existing_planned_tasks(
        db, current_user, request.days
    )
    manual_tasks = [
        task for task in existing_tasks if task.origin == "manual"
    ]
    generated_tasks = [
        task for task in existing_tasks if task.origin == "generated"
    ]

    performance_history = get_recent_performance_history(db, current_user)
    metrics = get_performance_metrics(request.daily_minutes, performance_history)

    daily_totals = {}
    for task in manual_tasks:
        daily_totals[task.scheduled_date] = (
            daily_totals.get(task.scheduled_date, 0)
            + task.duration_minutes
        )

    plan = getattr(request, "plan", None)
    if plan is None:
        plan = generate_study_plan(
            subjects=subjects,
            days=request.days,
            daily_minutes=request.daily_minutes,
            existing_tasks=manual_tasks,
            performance_history=performance_history,
        )

    tasks = []
    for session in plan:
        if isinstance(session, dict):
            session_subject_id = session["subject_id"]
            raw_session_date = session["date"]
            session_date = (
                date.fromisoformat(raw_session_date)
                if isinstance(raw_session_date, str)
                else raw_session_date
            )
            duration_minutes = session["duration_minutes"]
        else:
            session_subject_id = session.subject_id
            session_date = session.date
            duration_minutes = session.duration_minutes

        subject = subject_by_id.get(session_subject_id)
        if subject is None:
            raise HTTPException(
                status_code=400,
                detail="Session has an invalid subject ID",
            )

        if not today <= session_date < end_date:
            raise HTTPException(
                status_code=400,
                detail="Session date is outside the requested range",
            )

        if subject.exam_date and session_date >= subject.exam_date:
            raise HTTPException(
                status_code=400,
                detail="Session cannot be scheduled on or after the exam date",
            )

        daily_totals[session_date] = (
            daily_totals.get(session_date, 0)
            + duration_minutes
        )
        if daily_totals[session_date] > metrics["effective_daily_minutes"]:
            raise HTTPException(
                status_code=400,
                detail="Sessions exceed the effective daily study capacity",
            )

        tasks.append(
            PersonalStudyTask(
                user_id=current_user.id,
                subject_id=subject.id,
                title="Study " + subject.name,
                scheduled_date=session_date,
                duration_minutes=duration_minutes,
                priority=calculate_priority(subject),
                status="planned",
                origin="generated",
            )
        )

    try:
        for task in manual_tasks:
            subject = subject_by_id.get(task.subject_id)
            if subject:
                task.priority = calculate_priority(subject)

        for task in generated_tasks:
            db.delete(task)

        db.add_all(tasks)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {
        "message": "Study plan generated and saved",
        **metrics,
        "sessions_saved": len(tasks),
        "total_study_minutes": sum(
            task.duration_minutes for task in tasks
        ),
        "tasks": [
            {
                "id": task.id,
                "subject_id": task.subject_id,
                "title": task.title,
                "scheduled_date": task.scheduled_date,
                "duration_minutes": task.duration_minutes,
                "status": task.status,
                "origin": task.origin,
            }
            for task in tasks
        ],
    }
