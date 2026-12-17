from pydantic import (
    BaseModel,
    Field,
    field_validator,
    model_validator
)


VALID_DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]


class SubjectRequirement(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    classes_per_week: int = Field(ge=1, le=30)
    faculty_id: int | None = Field(default=None, gt=0)


class TimetableGenerationRequest(BaseModel):
    subjects: list[SubjectRequirement] = Field(min_length=1)

    working_days: list[str] = Field(
        default_factory=lambda: [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday"
        ],
        min_length=1
    )

    start_time: str = Field(
        default="09:00",
        pattern=r"^([01]\d|2[0-3]):[0-5]\d$"
    )

    end_time: str = Field(
        default="17:00",
        pattern=r"^([01]\d|2[0-3]):[0-5]\d$"
    )

    duration_minutes: int = Field(default=60, ge=1, le=240)
    break_minutes: int = Field(default=10, ge=0, le=60)

    @field_validator("working_days")
    @classmethod
    def validate_working_days(cls, days):
        if len(days) != len(set(days)):
            raise ValueError("Duplicate working days are not allowed")

        if any(day not in VALID_DAYS for day in days):
            raise ValueError("Invalid working day")

        return days

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.start_time >= self.end_time:
            raise ValueError("End time must be later than start time")

        return self
