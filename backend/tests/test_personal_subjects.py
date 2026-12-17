import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models.user import User
from app.models.personal_subject import PersonalSubject
from app.schemas.personal_subject import PersonalSubjectCreate
from app.routes.personal_subjects import (
    create_subject,
    list_subjects,
    update_subject,
    delete_subject,
)


@pytest.fixture
def setup_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSession()

    student_a = User(
        full_name="Student A",
        email="a@example.com",
        hashed_password="test",
    )
    student_b = User(
        full_name="Student B",
        email="b@example.com",
        hashed_password="test",
    )

    db.add_all([student_a, student_b])
    db.commit()
    db.refresh(student_a)
    db.refresh(student_b)

    yield db, student_a, student_b

    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_student_can_create_subject(setup_db):
    db, student_a, _ = setup_db

    result = create_subject(
        PersonalSubjectCreate(name="Mathematics"),
        db,
        student_a,
    )

    assert result["name"] == "Mathematics"


def test_students_only_see_own_subjects(setup_db):
    db, student_a, student_b = setup_db

    create_subject(
        PersonalSubjectCreate(name="Mathematics"),
        db,
        student_a,
    )

    assert len(list_subjects(db, student_a)) == 1
    assert list_subjects(db, student_b) == []


def test_student_cannot_update_another_students_subject(setup_db):
    db, student_a, student_b = setup_db

    subject = create_subject(
        PersonalSubjectCreate(name="Mathematics"),
        db,
        student_a,
    )

    with pytest.raises(HTTPException) as error:
        update_subject(
            subject["id"],
            {"name": "Physics"},
            db,
            student_b,
        )

    assert error.value.status_code == 404


def test_student_cannot_delete_another_students_subject(setup_db):
    db, student_a, student_b = setup_db

    subject = create_subject(
        PersonalSubjectCreate(name="Mathematics"),
        db,
        student_a,
    )

    with pytest.raises(HTTPException) as error:
        delete_subject(subject["id"], db, student_b)

    assert error.value.status_code == 404
    assert db.query(PersonalSubject).filter(
        PersonalSubject.id == subject["id"]
    ).first() is not None
