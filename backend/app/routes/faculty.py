from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.faculty import Faculty
from app.models.department import Department
from app.models.user import User
from app.schemas.faculty import FacultyCreate, FacultyResponse
from app.auth.dependencies import get_current_user
from app.utils.roles import UserRole

router = APIRouter(prefix="/faculty", tags=["Faculty Management"])


@router.post("/", response_model=FacultyResponse, status_code=201)
def create_faculty(
    data: FacultyCreate,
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

    user = db.query(User).filter(User.id == data.user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.role != UserRole.FACULTY.value:
        raise HTTPException(status_code=400, detail="User must have faculty role")

    if user.college_id != department.college_id:
        raise HTTPException(status_code=400, detail="Faculty belongs to another college")

    existing = db.query(Faculty).filter(
        (Faculty.user_id == data.user_id) |
        (Faculty.employee_id == data.employee_id)
    ).first()

    if existing:
        raise HTTPException(status_code=409, detail="Faculty already registered")

    faculty = Faculty(
        user_id=data.user_id,
        department_id=data.department_id,
        employee_id=data.employee_id,
        designation=data.designation
    )

    db.add(faculty)
    db.commit()
    db.refresh(faculty)

    return faculty


@router.get("/", response_model=list[FacultyResponse])
def list_faculty(
    department_id: int,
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

    return db.query(Faculty).filter(
        Faculty.department_id == department_id,
        Faculty.is_active == True
    ).order_by(Faculty.employee_id).all()
