from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.student import Student
from app.models.department import Department
from app.models.academic import Semester
from app.models.user import User
from app.schemas.student import StudentCreate, StudentResponse
from app.auth.dependencies import get_current_user
from app.utils.roles import UserRole

router = APIRouter(prefix="/students", tags=["Student Management"])


@router.post("/", response_model=StudentResponse, status_code=201)
def create_student(
    data: StudentCreate,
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

    user = db.query(User).filter(User.id == data.user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.role != UserRole.STUDENT.value:
        raise HTTPException(status_code=400, detail="User must have student role")

    if user.college_id != department.college_id:
        raise HTTPException(status_code=400, detail="Student belongs to another college")

    existing = db.query(Student).filter(
        (Student.user_id == data.user_id) |
        (Student.usn == data.usn)
    ).first()

    if existing:
        raise HTTPException(status_code=409, detail="Student already registered")

    student = Student(
        user_id=data.user_id,
        department_id=data.department_id,
        semester_id=data.semester_id,
        usn=data.usn,
        admission_year=data.admission_year
    )

    db.add(student)
    db.commit()
    db.refresh(student)

    return student


@router.get("/", response_model=list[StudentResponse])
def list_students(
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

    return db.query(Student).filter(
        Student.department_id == department_id,
        Student.semester_id == semester_id,
        Student.is_active == True
    ).order_by(Student.usn).all()
