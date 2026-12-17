from datetime import date
from typing import Literal
from pydantic import BaseModel, Field

class StudyTaskCreate(BaseModel):
    subject_id: int = Field(gt=0)
    title: str = Field(min_length=2, max_length=180)
    scheduled_date: date
    duration_minutes: int = Field(ge=1, le=720)
    priority: int = Field(default=0, ge=0, le=10)

class StudyTaskStatusUpdate(BaseModel):
    status: Literal["planned", "completed", "missed"]

class StudyTaskRescheduleRequest(BaseModel):
    daily_capacity_minutes: int = Field(default=120, ge=1, le=720)
