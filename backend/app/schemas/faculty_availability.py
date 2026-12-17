from datetime import time
from pydantic import BaseModel, Field, model_validator


class FacultyAvailabilityCreate(BaseModel):
    faculty_id: int
    day_of_week: str = Field(
        pattern="^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)$"
    )
    start_time: time
    end_time: time
    is_available: bool = True

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.start_time >= self.end_time:
            raise ValueError("End time must be later than start time")
        return self


class FacultyAvailabilityResponse(BaseModel):
    id: int
    faculty_id: int
    day_of_week: str
    start_time: time
    end_time: time
    is_available: bool

    class Config:
        from_attributes = True
