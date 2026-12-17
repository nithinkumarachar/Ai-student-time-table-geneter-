from datetime import date
from pydantic import BaseModel, Field


class PersonalSubjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    difficulty: int = Field(default=3, ge=1, le=5)
    exam_date: date | None = None
    total_chapters: int = Field(default=0, ge=0)
    completed_chapters: int = Field(default=0, ge=0)
    weekly_target_minutes: int = Field(default=300, ge=30, le=3000)


class PersonalSubjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    difficulty: int | None = Field(default=None, ge=1, le=5)
    exam_date: date | None = None
    total_chapters: int | None = Field(default=None, ge=0)
    completed_chapters: int | None = Field(default=None, ge=0)
    weekly_target_minutes: int | None = Field(default=None, ge=30, le=3000)
