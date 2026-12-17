from pydantic import BaseModel, Field


class SubjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    code: str = Field(min_length=2, max_length=50)
    department_id: int
    semester_id: int
    credits: int = Field(default=3, ge=1, le=10)


class SubjectResponse(BaseModel):
    id: int
    name: str
    code: str
    department_id: int
    semester_id: int
    credits: int
    is_active: bool

    class Config:
        from_attributes = True
