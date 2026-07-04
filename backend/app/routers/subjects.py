from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import require_auth
from app.database import get_db
from app.models import Subject, Topic
from app.schemas import (
    SubjectCreate,
    SubjectOut,
    SubjectUpdate,
    SubjectWithTopicsOut,
    TopicCreate,
    TopicOut,
)

router = APIRouter(
    prefix="/subjects", tags=["subjects"], dependencies=[Depends(require_auth)]
)


def _get_subject(subject_id: int, db: Session) -> Subject:
    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found"
        )
    return subject


@router.get("", response_model=list[SubjectWithTopicsOut])
def list_subjects(db: Session = Depends(get_db)):
    return db.query(Subject).order_by(Subject.name).all()


@router.post("", response_model=SubjectOut, status_code=status.HTTP_201_CREATED)
def create_subject(body: SubjectCreate, db: Session = Depends(get_db)):
    subject = Subject(**body.model_dump())
    db.add(subject)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A subject named '{body.name}' already exists.",
        )
    db.refresh(subject)
    return subject


@router.put("/{subject_id}", response_model=SubjectOut)
def update_subject(
    subject_id: int, body: SubjectUpdate, db: Session = Depends(get_db)
):
    subject = _get_subject(subject_id, db)
    for field, value in body.model_dump().items():
        setattr(subject, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A subject named '{body.name}' already exists.",
        )
    db.refresh(subject)
    return subject


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(subject_id: int, db: Session = Depends(get_db)):
    subject = _get_subject(subject_id, db)
    db.delete(subject)
    try:
        db.commit()
    except IntegrityError:
        # Blocked by ON DELETE RESTRICT — topics or exam history still exist.
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "This subject can't be deleted because it still has topics or "
                "exam history. Remove those first."
            ),
        )


# ---- Topics nested under a subject ----
@router.post(
    "/{subject_id}/topics",
    response_model=TopicOut,
    status_code=status.HTTP_201_CREATED,
)
def create_topic(
    subject_id: int, body: TopicCreate, db: Session = Depends(get_db)
):
    _get_subject(subject_id, db)
    topic = Topic(subject_id=subject_id, name=body.name)
    db.add(topic)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"This subject already has a topic named '{body.name}'.",
        )
    db.refresh(topic)
    return topic
