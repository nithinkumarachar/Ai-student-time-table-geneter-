from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from app.database import Base


class Student(Base):
    __tablename__ = "students"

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

    semester_id = Column(
        Integer,
        ForeignKey("semesters.id"),
        nullable=False,
        index=True
    )

    usn = Column(String(50), unique=True, nullable=False)

    admission_year = Column(Integer, nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)
