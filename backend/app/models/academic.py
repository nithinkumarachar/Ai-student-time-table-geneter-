from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from app.database import Base


class AcademicYear(Base):
    __tablename__ = "academic_years"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(50), nullable=False)

    college_id = Column(
        Integer,
        ForeignKey("colleges.id"),
        nullable=False,
        index=True
    )

    is_active = Column(Boolean, default=True, nullable=False)


class Semester(Base):
    __tablename__ = "semesters"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(50), nullable=False)

    number = Column(Integer, nullable=False)

    department_id = Column(
        Integer,
        ForeignKey("departments.id"),
        nullable=False,
        index=True
    )

    is_active = Column(Boolean, default=True, nullable=False)
