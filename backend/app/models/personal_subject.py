from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


class PersonalSubject(Base):
    __tablename__ = "personal_subjects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    difficulty = Column(Integer, nullable=False, default=3)
    exam_date = Column(Date, nullable=True)
    total_chapters = Column(Integer, nullable=False, default=0)
    completed_chapters = Column(Integer, nullable=False, default=0)
    weekly_target_minutes = Column(Integer, nullable=False, default=300)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
