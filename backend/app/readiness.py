"""Per-topic readiness: a recency-weighted correctness ratio.

Recent attempts count more than old ones, via exponential time-decay with a
14-day half-life. Both practice attempts and answered exam questions feed in.
"""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models import Attempt, ExamSession, ExamSessionQuestion, Question, Topic

HALF_LIFE_DAYS = 14.0


def _weight(ts: datetime, now: datetime) -> float:
    age_days = (now - ts).total_seconds() / 86400.0
    return 0.5 ** (age_days / HALF_LIFE_DAYS)


def _collect(db: Session, topic_id: int) -> list[tuple[datetime, bool]]:
    """All graded results for a topic as (timestamp, is_correct) pairs."""
    events: list[tuple[datetime, bool]] = []

    attempts = (
        db.query(Attempt.submitted_at, Attempt.is_correct)
        .join(Question, Attempt.question_id == Question.id)
        .filter(Question.topic_id == topic_id)
        .all()
    )
    events.extend((ts, correct) for ts, correct in attempts)

    exam_rows = (
        db.query(ExamSession.submitted_at, ExamSessionQuestion.is_correct)
        .join(
            ExamSessionQuestion,
            ExamSessionQuestion.exam_session_id == ExamSession.id,
        )
        .join(Question, ExamSessionQuestion.question_id == Question.id)
        .filter(
            Question.topic_id == topic_id,
            ExamSessionQuestion.is_correct.isnot(None),
            ExamSession.submitted_at.isnot(None),
        )
        .all()
    )
    events.extend((ts, correct) for ts, correct in exam_rows)
    return events


def topic_readiness(db: Session, topic_id: int) -> tuple[float | None, int]:
    """Return (readiness_percent, num_events). readiness is None when the
    topic has no history yet ('not started')."""
    events = _collect(db, topic_id)
    if not events:
        return None, 0

    now = datetime.now(timezone.utc)
    weighted_correct = 0.0
    total_weight = 0.0
    for ts, is_correct in events:
        w = _weight(ts, now)
        total_weight += w
        if is_correct:
            weighted_correct += w

    percent = round(100.0 * weighted_correct / total_weight, 1)
    return percent, len(events)


def subject_topic_readiness(db: Session, subject_id: int):
    """Yield (topic, readiness_percent, num_events) for each topic in a
    subject, ordered by topic name."""
    topics = (
        db.query(Topic)
        .filter(Topic.subject_id == subject_id)
        .order_by(Topic.name)
        .all()
    )
    for topic in topics:
        percent, n = topic_readiness(db, topic.id)
        yield topic, percent, n
