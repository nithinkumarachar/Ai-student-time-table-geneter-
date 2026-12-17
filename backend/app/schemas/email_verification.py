from pydantic import BaseModel, EmailStr, Field


class VerifyEmailRequest(BaseModel):
    token: str = Field(min_length=20)


class ResendVerificationRequest(BaseModel):
    email: EmailStr
