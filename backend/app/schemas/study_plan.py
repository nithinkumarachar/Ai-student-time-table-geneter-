from datetime import date
from pydantic import BaseModel, Field


class StudyPlanRequest(BaseModel):
    days: int = Field(default=7, ge=1, le=31)
    daily_minutes: int = Field(default=120, ge=1, le=720)


class StudyPlanSession(BaseModel):
    date: date
    subject_id: int = Field(gt=0)
    duration_minutes: int = Field(ge=1, le=720)


class StudyPlanSaveRequest(StudyPlanRequest):
    plan: list[StudyPlanSession] = Field(max_length=1000)
