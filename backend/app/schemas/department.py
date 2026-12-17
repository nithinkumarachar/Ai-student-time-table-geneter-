from pydantic import BaseModel, Field


class DepartmentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    code: str = Field(min_length=2, max_length=50)
    college_id: int
    hod_user_id: int | None = None


class DepartmentResponse(BaseModel):
    id: int
    name: str
    code: str
    college_id: int
    hod_user_id: int | None
    is_active: bool

    class Config:
        from_attributes = True
