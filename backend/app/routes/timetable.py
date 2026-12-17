from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from app.database import get_db
from app.models.timetable import Timetable
from app.models.department import Department
from app.models.academic import Semester
from app.models.subject import Subject
from app.models.faculty import Faculty
from app.models.user import User
from app.schemas.timetable import TimetableCreate, TimetableResponse
from app.auth.dependencies import get_current_user
from app.utils.roles import UserRole


router = APIRouter(
    prefix="/timetable",
    tags=["Timetable Management"]
)


@router.post(
    "/",
    response_model=TimetableResponse,
    status_code=201
)
def create_timetable(
    data: TimetableCreate,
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

    department = db.query(Department).filter(
        Department.id == data.department_id,
        Department.college_id == data.college_id,
        Department.is_active == True
    ).first()

    if not department:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    if current_user.role != UserRole.SUPER_ADMIN.value:
        if current_user.college_id != data.college_id:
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

    semester = db.query(Semester).filter(
        Semester.id == data.semester_id,
        Semester.department_id == data.department_id
    ).first()

    subject = db.query(Subject).filter(
        Subject.id == data.subject_id,
        Subject.department_id == data.department_id,
        Subject.semester_id == data.semester_id
    ).first()

    faculty = db.query(Faculty).filter(
        Faculty.id == data.faculty_id,
        Faculty.department_id == data.department_id,
        Faculty.is_active == True
    ).first()

    if not semester or not subject or not faculty:
        raise HTTPException(
            status_code=400,
            detail="Invalid semester, subject or faculty selection"
        )

    if data.start_time >= data.end_time:
        raise HTTPException(
            status_code=400,
            detail="End time must be after start time"
        )

    conflict_conditions = [
        Timetable.faculty_id == data.faculty_id,
        and_(
            Timetable.department_id == data.department_id,
            Timetable.semester_id == data.semester_id
        )
    ]

    if data.room_number:
        conflict_conditions.append(
            and_(
                Timetable.college_id == data.college_id,
                Timetable.room_number == data.room_number
            )
        )

    conflict = db.query(Timetable).filter(
        Timetable.is_active == True,
        Timetable.day_of_week == data.day_of_week,
        Timetable.start_time < data.end_time,
        Timetable.end_time > data.start_time,
        or_(*conflict_conditions)
    ).first()

    if conflict:
        raise HTTPException(
            status_code=409,
            detail="Faculty, classroom or semester timetable conflict"
        )

    entry = Timetable(**data.model_dump())

    try:
        db.add(entry)
        db.commit()
        db.refresh(entry)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save timetable"
        )

    return entry


@router.get(
    "/",
    response_model=list[TimetableResponse]
)
def list_timetable(
    department_id: int,
    semester_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    department = db.query(Department).filter(
        Department.id == department_id,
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

    semester = db.query(Semester).filter(
        Semester.id == semester_id,
        Semester.department_id == department_id
    ).first()

    if not semester:
        raise HTTPException(
            status_code=404,
            detail="Semester not found in this department"
        )

    return db.query(Timetable).filter(
        Timetable.department_id == department_id,
        Timetable.semester_id == semester_id,
        Timetable.is_active == True
    ).order_by(
        Timetable.day_of_week,
        Timetable.start_time
    ).all()
