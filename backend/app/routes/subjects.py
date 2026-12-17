from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.subject import Subject
from app.models.department import Department
from app.models.academic import Semester
from app.models.user import User
from app.schemas.subject import SubjectCreate, SubjectResponse
from app.auth.dependencies import get_current_user
from app.utils.roles import UserRole

router = APIRouter(prefix="/subjects", tags=["Subject Management"])


@router.post("/", response_model=SubjectResponse, status_code=201)
def create_subject(
    data: SubjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [
        UserRole.SUPER_ADMIN.value,
        UserRole.COLLEGE_ADMIN.value,
        UserRole.HOD.value
    ]:
        raise HTTPException(status_code=403, detail="Permission denied")

    department = db.query(Department).filter(
        Department.id == data.department_id,
        Department.is_active == True
    ).first()

    if not department:
        raise HTTPException(status_code=404, detail="Department not found")

    if current_user.role != UserRole.SUPER_ADMIN.value:
        if current_user.college_id != department.college_id:
            raise HTTPException(status_code=403, detail="Wrong college")

    if current_user.role == UserRole.HOD.value:
        if department.hod_user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not your department")

    semester = db.query(Semester).filter(
        Semester.id == data.semester_id,
        Semester.department_id == data.department_id,
        Semester.is_active == True
    ).first()

    if not semester:
        raise HTTPException(status_code=404, detail="Semester not found")

    existing = db.query(Subject).filter(
        Subject.department_id == data.department_id,
        Subject.semester_id == data.semester_id,
        Subject.code == data.code
    ).first()

    if existing:
        raise HTTPException(status_code=409, detail="Subject code already exists")

    subject = Subject(
        name=data.name,
        code=data.code,
        department_id=data.department_id,
        semester_id=data.semester_id,
        credits=data.credits
    )

    db.add(subject)
    db.commit()
    db.refresh(subject)

    return subject


@router.get("/", response_model=list[SubjectResponse])
def list_subjects(
    department_id: int,
    semester_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    department = db.query(Department).filter(
        Department.id == department_id
    ).first()

    if not department:
        raise HTTPException(status_code=404, detail="Department not found")

    if current_user.role != UserRole.SUPER_ADMIN.value:
        if current_user.college_id != department.college_id:
            raise HTTPException(status_code=403, detail="Wrong college")

    return db.query(Subject).filter(
        Subject.department_id == department_id,
        Subject.semester_id == semester_id,
        Subject.is_active == True
    ).order_by(Subject.name).all()
