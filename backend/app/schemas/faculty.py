from pydantic import BaseModel, Field


class FacultyCreate(BaseModel):
    user_id: int
    department_id: int
    employee_id: str = Field(min_length=2, max_length=50)
    designation: str | None = None


class FacultyResponse(BaseModel):
    id: int
    user_id: int
    department_id: int
    employee_id: str
    designation: str | None
    is_active: bool

    class Config:
        from_attributes = True
