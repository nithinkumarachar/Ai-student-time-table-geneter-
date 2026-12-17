from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.faculty_availability import FacultyAvailability
from app.schemas.timetable_generation import TimetableGenerationRequest
from app.algorithms.timetable_engine import generate_timetable

router = APIRouter(
    prefix="/timetable-generator",
    tags=["AI Timetable Generator"]
)


@router.post("/generate")
def generate(
    data: TimetableGenerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subjects = [
        subject.model_dump()
        for subject in data.subjects
    ]

    faculty_ids = list({
        subject["faculty_id"]
        for subject in subjects
        if subject.get("faculty_id") is not None
    })

    records = []

    if faculty_ids:
        records = db.query(FacultyAvailability).filter(
            FacultyAvailability.faculty_id.in_(faculty_ids)
        ).all()

    faculty_availability = {}

    for record in records:
        faculty_availability.setdefault(
            record.faculty_id, []
        ).append({
            "day_of_week": record.day_of_week,
            "start_time": record.start_time,
            "end_time": record.end_time,
            "is_available": record.is_available
        })

    result = generate_timetable(
        subjects=subjects,
        working_days=data.working_days,
        start_time=data.start_time,
        end_time=data.end_time,
        duration_minutes=data.duration_minutes,
        break_minutes=data.break_minutes,
        faculty_availability=faculty_availability
    )

    return result
