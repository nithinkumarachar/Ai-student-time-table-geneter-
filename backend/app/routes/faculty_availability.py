from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.faculty_availability import FacultyAvailability
from app.models.faculty import Faculty
from app.models.department import Department
from app.models.user import User
from app.schemas.faculty_availability import (
    FacultyAvailabilityCreate,
    FacultyAvailabilityResponse
)
from app.auth.dependencies import get_current_user
from app.utils.roles import UserRole


router = APIRouter(
    prefix="/faculty-availability",
    tags=["Faculty Availability"]
)


@router.post(
    "/",
    response_model=FacultyAvailabilityResponse,
    status_code=201
)
def create_availability(
    data: FacultyAvailabilityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    allowed_roles = [
        UserRole.SUPER_ADMIN.value,
        UserRole.COLLEGE_ADMIN.value,
        UserRole.HOD.value
    ]

    if current_user.role not in allowed_roles:
        raise HTTPException(
            status_code=403,
            detail="Permission denied"
        )

    faculty = db.query(Faculty).filter(
        Faculty.id == data.faculty_id,
        Faculty.is_active == True
    ).first()

    if not faculty:
        raise HTTPException(
            status_code=404,
            detail="Faculty not found"
        )

    department = db.query(Department).filter(
        Department.id == faculty.department_id,
        Department.is_active == True
    ).first()

    if not department:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    if current_user.role != UserRole.SUPER_ADMIN.value:
        if current_user.college_id != department.college_id:
            raise HTTPException(
                status_code=403,
                detail="Wrong college"
            )

    if current_user.role == UserRole.HOD.value:
        if department.hod_user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="Not your department"
            )

    existing = db.query(FacultyAvailability).filter(
        FacultyAvailability.faculty_id == data.faculty_id,
        FacultyAvailability.day_of_week == data.day_of_week,
        FacultyAvailability.is_available == True,
        FacultyAvailability.start_time < data.end_time,
        FacultyAvailability.end_time > data.start_time
    ).first()

    if data.is_available and existing:
        raise HTTPException(
            status_code=409,
            detail="Overlapping availability already exists"
        )

    entry = FacultyAvailability(**data.model_dump())

    try:
        db.add(entry)
        db.commit()
        db.refresh(entry)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save faculty availability"
        )

    return entry


@router.get(
    "/",
    response_model=list[FacultyAvailabilityResponse]
)
def list_availability(
    faculty_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    faculty = db.query(Faculty).filter(
        Faculty.id == faculty_id,
        Faculty.is_active == True
    ).first()

    if not faculty:
        raise HTTPException(
            status_code=404,
            detail="Faculty not found"
        )

    department = db.query(Department).filter(
        Department.id == faculty.department_id
    ).first()

    if not department:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    if current_user.role != UserRole.SUPER_ADMIN.value:
        if current_user.college_id != department.college_id:
            raise HTTPException(
                status_code=403,
                detail="Wrong college"
            )

    if current_user.role == UserRole.HOD.value:
        if department.hod_user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="Not your department"
            )

    if current_user.role == UserRole.FACULTY.value:
        own_faculty = db.query(Faculty).filter(
            Faculty.user_id == current_user.id,
            Faculty.id == faculty_id
        ).first()

        if not own_faculty:
            raise HTTPException(
                status_code=403,
                detail="You can only view your own availability"
            )

    return db.query(FacultyAvailability).filter(
        FacultyAvailability.faculty_id == faculty_id
    ).order_by(
        FacultyAvailability.day_of_week,
        FacultyAvailability.start_time
    ).all()
