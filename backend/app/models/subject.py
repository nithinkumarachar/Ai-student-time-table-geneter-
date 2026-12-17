from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from app.database import Base


class Subject(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)
    code = Column(String(50), nullable=False)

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

    credits = Column(Integer, default=3)
    is_active = Column(Boolean, default=True, nullable=False)
