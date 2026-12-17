from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.department import Department
from app.models.college import College
from app.models.user import User
from app.schemas.department import DepartmentCreate, DepartmentResponse
from app.auth.dependencies import get_current_user
from app.utils.roles import UserRole

router = APIRouter(
    prefix="/departments",
    tags=["Department Management"]
)


@router.post("/", response_model=DepartmentResponse, status_code=201)
def create_department(
    data: DepartmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [
        UserRole.SUPER_ADMIN.value,
        UserRole.COLLEGE_ADMIN.value
    ]:
        raise HTTPException(status_code=403, detail="Permission denied")

    if current_user.role == UserRole.COLLEGE_ADMIN.value:
        if current_user.college_id != data.college_id:
            raise HTTPException(status_code=403, detail="Wrong college")

    college = db.query(College).filter(
        College.id == data.college_id,
        College.is_active == True
    ).first()

    if not college:
        raise HTTPException(status_code=404, detail="College not found")

    existing = db.query(Department).filter(
        Department.college_id == data.college_id,
        Department.code == data.code
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Department code already exists in this college"
        )

    department = Department(
        name=data.name,
        code=data.code,
        college_id=data.college_id,
        hod_user_id=data.hod_user_id
    )

    db.add(department)
    db.commit()
    db.refresh(department)

    return department


@router.get("/", response_model=list[DepartmentResponse])
def list_departments(
    college_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.SUPER_ADMIN.value:
        if current_user.college_id != college_id:
            raise HTTPException(status_code=403, detail="Wrong college")

    return db.query(Department).filter(
        Department.college_id == college_id,
        Department.is_active == True
    ).order_by(Department.name).all()
