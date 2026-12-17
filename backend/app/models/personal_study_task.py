from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base

class PersonalStudyTask(Base):
    __tablename__ = "personal_study_tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("personal_subjects.id"), nullable=False, index=True)
    title = Column(String(180), nullable=False)
    scheduled_date = Column(Date, nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False, default="planned")
    origin = Column(String(20), nullable=False, default="manual", server_default="manual")
    priority = Column(Integer, nullable=False, default=0)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
