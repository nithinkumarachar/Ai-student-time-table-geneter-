from pydantic import BaseModel, Field


class PersonalChapterCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class PersonalChapterUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    is_completed: bool | None = None
