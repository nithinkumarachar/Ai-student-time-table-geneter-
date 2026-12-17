from datetime import time
from pydantic import BaseModel, Field


class TimetableCreate(BaseModel):
    college_id: int
    department_id: int
    semester_id: int
    subject_id: int
    faculty_id: int
    day_of_week: str = Field(pattern="^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday)$")
    start_time: time
    end_time: time
    room_number: str | None = None


class TimetableResponse(BaseModel):
    id: int
    college_id: int
    department_id: int
    semester_id: int
    subject_id: int
    faculty_id: int
    day_of_week: str
    start_time: time
    end_time: time
    room_number: str | None
    is_active: bool

    class Config:
        from_attributes = True
