from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.college import College
from app.models.user import User
from app.schemas.college import CollegeCreate, CollegeResponse
from app.auth.permissions import require_roles
from app.utils.roles import UserRole

router = APIRouter(prefix="/colleges", tags=["College Management"])


@router.post("/", response_model=CollegeResponse, status_code=201)
def create_college(
    data: CollegeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.SUPER_ADMIN)
    )
):
    existing = db.query(College).filter(
        (College.code == data.code) |
        (College.email == data.email if data.email else False)
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="College code or email already exists"
        )

    college = College(
        name=data.name,
        code=data.code,
        email=data.email,
        address=data.address
    )

    db.add(college)
    db.commit()
    db.refresh(college)

    return college


@router.get("/", response_model=list[CollegeResponse])
def list_colleges(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.SUPER_ADMIN)
    )
):
    return db.query(College).order_by(College.name).all()
