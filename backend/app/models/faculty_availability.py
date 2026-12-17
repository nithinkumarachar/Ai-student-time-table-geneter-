from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    String,
    Boolean,
    Time
)
from app.database import Base


class FacultyAvailability(Base):
    __tablename__ = "faculty_availability"

    id = Column(Integer, primary_key=True, index=True)

    faculty_id = Column(
        Integer,
        ForeignKey("faculty.id"),
        nullable=False,
        index=True
    )

    day_of_week = Column(
        String(20),
        nullable=False
    )

    start_time = Column(
        Time,
        nullable=False
    )

    end_time = Column(
        Time,
        nullable=False
    )

    is_available = Column(
        Boolean,
        default=True,
        nullable=False
    )
