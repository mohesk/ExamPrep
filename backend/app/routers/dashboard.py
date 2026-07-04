from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import require_auth
from app.database import get_db
from app.models import Subject
from app.readiness import subject_topic_readiness
from app.schemas import DashboardOut, DashboardTopic

router = APIRouter(tags=["dashboard"], dependencies=[Depends(require_auth)])


@router.get("/subjects/{subject_id}/dashboard", response_model=DashboardOut)
def get_dashboard(subject_id: int, db: Session = Depends(get_db)):
    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found"
        )

    topics = [
        DashboardTopic(id=topic.id, name=topic.name, readiness=percent, attempts=n)
        for topic, percent, n in subject_topic_readiness(db, subject_id)
    ]
    return DashboardOut(
        id=subject.id,
        name=subject.name,
        level=subject.level,
        description=subject.description,
        exam_structure=subject.exam_structure,
        topics=topics,
    )
