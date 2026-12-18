from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI

from app.config import settings
from app.database import Base, engine
from sqlalchemy import inspect, text

from app.models.user import User
from app.models.password_reset import PasswordResetToken
from app.models.email_verification import EmailVerificationToken
from app.models.college import College
from app.models.department import Department
from app.models.academic import AcademicYear, Semester
from app.models.subject import Subject
from app.models.faculty import Faculty
from app.models.student import Student
from app.models.timetable import Timetable
from app.models.faculty_availability import FacultyAvailability
from app.models.personal_subject import PersonalSubject
from app.models.personal_chapter import PersonalChapter
from app.models.personal_study_task import PersonalStudyTask

from app.routes.auth import router as auth_router
from app.routes.users import router as users_router
from app.routes.password_reset import router as password_reset_router
from app.routes.email_verification import router as email_verification_router
from app.routes.roles import router as roles_router
from app.routes.colleges import router as colleges_router
from app.routes.departments import router as departments_router
from app.routes.subjects import router as subjects_router
from app.routes.faculty import router as faculty_router
from app.routes.faculty_availability import router as faculty_availability_router
from app.routes.students import router as students_router
from app.routes.timetable import router as timetable_router
from app.routes.timetable_generation import router as timetable_generation_router
from app.routes.personal_subjects import router as personal_subjects_router
from app.routes.study_plans import router as study_plans_router
from app.routes.study_tasks import router as study_tasks_router

Base.metadata.create_all(bind=engine)

with engine.begin() as connection:
    columns = inspect(connection).get_columns("personal_study_tasks")
    if "origin" not in [column["name"] for column in columns]:
        connection.execute(text(
            "ALTER TABLE personal_study_tasks "
            "ADD COLUMN origin VARCHAR(20) NOT NULL DEFAULT 'manual'"
        ))


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="AI-powered smart timetable and student management platform"
)

app.include_router(auth_router, prefix=settings.API_PREFIX)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False, allow_methods=["*"], allow_headers=["*"])
app.include_router(users_router, prefix=settings.API_PREFIX)
app.include_router(password_reset_router, prefix=settings.API_PREFIX)
app.include_router(email_verification_router, prefix=settings.API_PREFIX)
app.include_router(roles_router, prefix=settings.API_PREFIX)
app.include_router(colleges_router, prefix=settings.API_PREFIX)
app.include_router(departments_router, prefix=settings.API_PREFIX)
app.include_router(subjects_router, prefix=settings.API_PREFIX)
app.include_router(faculty_router, prefix=settings.API_PREFIX)
app.include_router(faculty_availability_router, prefix=settings.API_PREFIX)
app.include_router(students_router, prefix=settings.API_PREFIX)
app.include_router(timetable_router, prefix=settings.API_PREFIX)
app.include_router(timetable_generation_router, prefix=settings.API_PREFIX)
app.include_router(personal_subjects_router, prefix=settings.API_PREFIX)
app.include_router(study_plans_router, prefix=settings.API_PREFIX)
app.include_router(study_tasks_router, prefix=settings.API_PREFIX)


@app.get("/")
def home():
    return {
        "message": "Welcome to SmartStudy AI Pro!",
        "status": "running",
        "version": settings.VERSION
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
