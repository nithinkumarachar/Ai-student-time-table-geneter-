from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.personal_subject import PersonalSubject
from app.models.personal_chapter import PersonalChapter
from app.models.user import User
from app.auth.dependencies import get_current_user
from app.schemas.personal_subject import (
    PersonalSubjectCreate,
    PersonalSubjectUpdate
)
from app.schemas.personal_chapter import PersonalChapterCreate, PersonalChapterUpdate

router = APIRouter(prefix="/personal-subjects", tags=["Personal Study Subjects"])


def subject_data(subject):
    total = subject.total_chapters
    completed = subject.completed_chapters

    progress = round((completed / total) * 100, 1) if total > 0 else 0

    if total > 0 and completed >= total:
        progress_status = "Completed"
    elif completed > 0:
        progress_status = "In progress"
    else:
        progress_status = "Not started"

    return {
        "id": subject.id,
        "name": subject.name,
        "difficulty": subject.difficulty,
        "exam_date": subject.exam_date,
        "total_chapters": total,
        "completed_chapters": completed,
        "remaining_chapters": total - completed,
        "progress_percentage": progress,
        "progress_status": progress_status,
        "weekly_target_minutes": subject.weekly_target_minutes,
        "created_at": subject.created_at
    }

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_subject(
    data: PersonalSubjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if data.completed_chapters > data.total_chapters:
        raise HTTPException(400, "Completed chapters cannot exceed total chapters")

    subject = PersonalSubject(user_id=current_user.id, **data.model_dump())
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return subject_data(subject)


@router.get("/")
def list_subjects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subjects = db.query(PersonalSubject).filter(
        PersonalSubject.user_id == current_user.id
    ).order_by(PersonalSubject.name).all()

    return [subject_data(subject) for subject in subjects]


@router.patch("/{subject_id}")
def update_subject(
    subject_id: int,
    data: PersonalSubjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = db.query(PersonalSubject).filter(
        PersonalSubject.id == subject_id,
        PersonalSubject.user_id == current_user.id
    ).first()

    if not subject:
        raise HTTPException(404, "Subject not found")

    changes = data.model_dump(exclude_unset=True)
    total = changes.get("total_chapters", subject.total_chapters)
    completed = changes.get("completed_chapters", subject.completed_chapters)

    if completed > total:
        raise HTTPException(400, "Completed chapters cannot exceed total chapters")

    for key, value in changes.items():
        setattr(subject, key, value)

    db.commit()
    db.refresh(subject)
    return subject_data(subject)


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = db.query(PersonalSubject).filter(
        PersonalSubject.id == subject_id,
        PersonalSubject.user_id == current_user.id
    ).first()

    if not subject:
        raise HTTPException(404, "Subject not found")

    db.delete(subject)
    db.commit()
    return None


@router.get("/{subject_id}/chapters")
def list_chapters(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = db.query(PersonalSubject).filter(
        PersonalSubject.id == subject_id,
        PersonalSubject.user_id == current_user.id
    ).first()

    if not subject:
        raise HTTPException(404, "Subject not found")

    chapters = db.query(PersonalChapter).filter(
        PersonalChapter.subject_id == subject_id
    ).order_by(PersonalChapter.id).all()

    return [
        {
            "id": chapter.id,
            "subject_id": chapter.subject_id,
            "title": chapter.title,
            "is_completed": chapter.is_completed,
            "created_at": chapter.created_at
        }
        for chapter in chapters
    ]


@router.post("/{subject_id}/chapters", status_code=status.HTTP_201_CREATED)
def create_chapter(
    subject_id: int,
    data: PersonalChapterCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = db.query(PersonalSubject).filter(
        PersonalSubject.id == subject_id,
        PersonalSubject.user_id == current_user.id
    ).first()

    if not subject:
        raise HTTPException(404, "Subject not found")

    chapter = PersonalChapter(
        subject_id=subject_id,
        title=data.title.strip()
    )

    if not chapter.title:
        raise HTTPException(400, "Chapter title cannot be empty")

    db.add(chapter)
    subject.total_chapters += 1
    db.commit()
    db.refresh(chapter)

    return {
        "id": chapter.id,
        "subject_id": chapter.subject_id,
        "title": chapter.title,
        "is_completed": chapter.is_completed,
        "created_at": chapter.created_at
    }


@router.patch("/{subject_id}/chapters/{chapter_id}")
def update_chapter(
    subject_id: int,
    chapter_id: int,
    data: PersonalChapterUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = db.query(PersonalSubject).filter(
        PersonalSubject.id == subject_id,
        PersonalSubject.user_id == current_user.id
    ).first()

    if not subject:
        raise HTTPException(404, "Subject not found")

    chapter = db.query(PersonalChapter).filter(
        PersonalChapter.id == chapter_id,
        PersonalChapter.subject_id == subject_id
    ).first()

    if not chapter:
        raise HTTPException(404, "Chapter not found")

    changes = data.model_dump(exclude_unset=True)

    if "title" in changes:
        title = changes["title"].strip() if changes["title"] else ""
        if not title:
            raise HTTPException(400, "Chapter title cannot be empty")
        chapter.title = title

    if "is_completed" in changes:
        new_status = changes["is_completed"]
        if new_status is not None and new_status != chapter.is_completed:
            subject.completed_chapters += 1 if new_status else -1
            chapter.is_completed = new_status

    db.commit()
    db.refresh(chapter)

    return {
        "id": chapter.id,
        "subject_id": chapter.subject_id,
        "title": chapter.title,
        "is_completed": chapter.is_completed,
        "created_at": chapter.created_at
    }


@router.delete("/{subject_id}/chapters/{chapter_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_chapter(
    subject_id: int,
    chapter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = db.query(PersonalSubject).filter(
        PersonalSubject.id == subject_id,
        PersonalSubject.user_id == current_user.id
    ).first()

    if not subject:
        raise HTTPException(404, "Subject not found")

    chapter = db.query(PersonalChapter).filter(
        PersonalChapter.id == chapter_id,
        PersonalChapter.subject_id == subject_id
    ).first()

    if not chapter:
        raise HTTPException(404, "Chapter not found")

    subject.total_chapters = max(0, subject.total_chapters - 1)

    if chapter.is_completed:
        subject.completed_chapters = max(0, subject.completed_chapters - 1)

    db.delete(chapter)
    db.commit()
    return None
