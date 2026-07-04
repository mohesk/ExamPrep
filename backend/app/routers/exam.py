from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.ai import client as ai_client
from app.auth import require_auth
from app.database import get_db
from app.grading import is_answer_correct
from app.models import (
    ExamSession,
    ExamSessionQuestion,
    Question,
    Subject,
    Topic,
)
from app.schemas import (
    ExamResultOut,
    ExamResultQuestion,
    ExamStartOut,
    ExamSubmitRequest,
    QuestionOut,
)

router = APIRouter(tags=["exam"], dependencies=[Depends(require_auth)])

EXAM_SIZE = 10


@router.post(
    "/subjects/{subject_id}/exam",
    response_model=ExamStartOut,
    status_code=status.HTTP_201_CREATED,
)
def start_exam(subject_id: int, db: Session = Depends(get_db)):
    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found"
        )

    topics = (
        db.query(Topic).filter(Topic.subject_id == subject_id).order_by(Topic.id).all()
    )
    if not topics:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Add at least one topic before taking an exam.",
        )

    session = ExamSession(subject_id=subject_id, total=EXAM_SIZE)
    db.add(session)
    db.flush()  # assign session.id

    # Generate one question at a time, distributing topics round-robin.
    questions: list[Question] = []
    try:
        for i in range(EXAM_SIZE):
            topic = topics[i % len(topics)]
            generated = ai_client.generate_question(
                subject=subject.name,
                topic=topic.name,
                difficulty="medium",
                level=subject.level,
                exam_structure=subject.exam_structure,
            )
            question = Question(
                topic_id=topic.id,
                source="exam",
                difficulty="medium",
                question_text=generated.question_text,
                solution_steps=generated.solution_steps,
                correct_answer=generated.correct_answer,
            )
            db.add(question)
            db.flush()
            db.add(
                ExamSessionQuestion(
                    exam_session_id=session.id, question_id=question.id
                )
            )
            questions.append(question)
    except Exception as exc:  # noqa: BLE001 — roll back the whole exam on failure
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Exam generation failed: {exc}",
        )

    db.commit()
    return ExamStartOut(
        session_id=session.id,
        subject_id=subject_id,
        total=EXAM_SIZE,
        questions=[QuestionOut.model_validate(q) for q in questions],
    )


@router.post("/exam/{session_id}/submit", response_model=ExamResultOut)
def submit_exam(
    session_id: int, body: ExamSubmitRequest, db: Session = Depends(get_db)
):
    session = db.get(ExamSession, session_id)
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Exam session not found"
        )
    if session.submitted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This exam has already been submitted.",
        )

    answers = {a.question_id: a.submitted_answer for a in body.answers}

    esqs = (
        db.query(ExamSessionQuestion)
        .filter(ExamSessionQuestion.exam_session_id == session_id)
        .all()
    )

    score = 0
    results: list[ExamResultQuestion] = []
    for esq in esqs:
        question = db.get(Question, esq.question_id)
        submitted = answers.get(esq.question_id, "")
        correct = is_answer_correct(submitted, question.correct_answer)
        esq.submitted_answer = submitted
        esq.is_correct = correct
        if correct:
            score += 1
        results.append(
            ExamResultQuestion(
                question_id=question.id,
                question_text=question.question_text,
                submitted_answer=submitted,
                correct_answer=question.correct_answer,
                is_correct=correct,
                solution_steps=question.solution_steps,
            )
        )

    session.score = score
    session.submitted_at = datetime.now(timezone.utc)
    db.commit()

    return ExamResultOut(
        session_id=session_id,
        score=score,
        total=session.total,
        questions=results,
    )
