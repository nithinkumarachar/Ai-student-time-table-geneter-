from pydantic import BaseModel, EmailStr, Field


class CollegeCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    code: str = Field(min_length=2, max_length=50)
    email: EmailStr | None = None
    address: str | None = Field(default=None, max_length=500)


class CollegeResponse(BaseModel):
    id: int
    name: str
    code: str
    email: EmailStr | None
    address: str | None
    is_active: bool

    class Config:
        from_attributes = True
