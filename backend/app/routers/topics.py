from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import require_auth
from app.database import get_db
from app.models import Topic
from app.schemas import TopicOut, TopicUpdate

router = APIRouter(
    prefix="/topics", tags=["topics"], dependencies=[Depends(require_auth)]
)


def _get_topic(topic_id: int, db: Session) -> Topic:
    topic = db.get(Topic, topic_id)
    if topic is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found"
        )
    return topic


@router.put("/{topic_id}", response_model=TopicOut)
def update_topic(topic_id: int, body: TopicUpdate, db: Session = Depends(get_db)):
    topic = _get_topic(topic_id, db)
    topic.name = body.name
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


@router.delete("/{topic_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_topic(topic_id: int, db: Session = Depends(get_db)):
    topic = _get_topic(topic_id, db)
    db.delete(topic)
    try:
        db.commit()
    except IntegrityError:
        # Blocked by ON DELETE RESTRICT — questions/attempts/exam history exist.
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "This topic can't be deleted because it still has questions or "
                "practice/exam history. Remove those first."
            ),
        )
