from sqlalchemy import Column, Integer, ForeignKey, String, Boolean
from app.database import Base


class Faculty(Base):
    __tablename__ = "faculty"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        unique=True
    )

    department_id = Column(
        Integer,
        ForeignKey("departments.id"),
        nullable=False,
        index=True
    )

    employee_id = Column(String(50), unique=True, nullable=False)

    designation = Column(String(100), nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)
