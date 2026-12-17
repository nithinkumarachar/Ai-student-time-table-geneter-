from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Time
from app.database import Base


class Timetable(Base):
    __tablename__ = "timetables"

    id = Column(Integer, primary_key=True, index=True)

    college_id = Column(
        Integer,
        ForeignKey("colleges.id"),
        nullable=False,
        index=True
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

    subject_id = Column(
        Integer,
        ForeignKey("subjects.id"),
        nullable=False
    )

    faculty_id = Column(
        Integer,
        ForeignKey("faculty.id"),
        nullable=False
    )

    day_of_week = Column(String(20), nullable=False)

    start_time = Column(Time, nullable=False)

    end_time = Column(Time, nullable=False)

    room_number = Column(String(50), nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)
