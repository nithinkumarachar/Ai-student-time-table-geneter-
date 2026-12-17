from pydantic import BaseModel, Field


class StudentCreate(BaseModel):
    user_id: int
    department_id: int
    semester_id: int
    usn: str = Field(min_length=3, max_length=50)
    admission_year: int = Field(ge=2000, le=2100)


class StudentResponse(BaseModel):
    id: int
    user_id: int
    department_id: int
    semester_id: int
    usn: str
    admission_year: int
    is_active: bool

    class Config:
        from_attributes = True
