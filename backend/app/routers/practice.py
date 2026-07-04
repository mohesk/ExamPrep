from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.ai import client as ai_client
from app.auth import require_auth
from app.database import get_db
from app.grading import is_answer_correct
from app.models import Attempt, Question, Subject, Topic
from app.schemas import (
    AttemptCreate,
    AttemptOut,
    PracticeRequest,
    QuestionOut,
    SolutionOut,
)

router = APIRouter(tags=["practice"], dependencies=[Depends(require_auth)])


@router.post(
    "/subjects/{subject_id}/topics/{topic_id}/practice",
    response_model=QuestionOut,
    status_code=status.HTTP_201_CREATED,
)
def generate_practice_question(
    subject_id: int,
    topic_id: int,
    body: PracticeRequest,
    db: Session = Depends(get_db),
):
    subject = db.get(Subject, subject_id)
    topic = db.get(Topic, topic_id)
    if subject is None or topic is None or topic.subject_id != subject_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject or topic not found",
        )

    try:
        generated = ai_client.generate_question(
            subject=subject.name,
            topic=topic.name,
            difficulty=body.difficulty,
            level=subject.level,
            exam_structure=subject.exam_structure,
        )
    except Exception as exc:  # noqa: BLE001 — surface any AI failure as 502
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Question generation failed: {exc}",
        )

    # Persist immediately — content is never regenerated on reload.
    question = Question(
        topic_id=topic_id,
        source="practice",
        difficulty=body.difficulty,
        question_text=generated.question_text,
        solution_steps=generated.solution_steps,
        correct_answer=generated.correct_answer,
    )
    db.add(question)
    db.commit()
    db.refresh(question)
    # QuestionOut omits solution_steps/correct_answer — withheld by design.
    return question


@router.get("/questions/{question_id}/solution", response_model=SolutionOut)
def get_solution(question_id: int, db: Session = Depends(get_db)):
    question = db.get(Question, question_id)
    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Question not found"
        )
    return SolutionOut(
        question_id=question.id,
        correct_answer=question.correct_answer,
        solution_steps=question.solution_steps,
    )


@router.post(
    "/attempts", response_model=AttemptOut, status_code=status.HTTP_201_CREATED
)
def submit_attempt(body: AttemptCreate, db: Session = Depends(get_db)):
    question = db.get(Question, body.question_id)
    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Question not found"
        )

    correct = is_answer_correct(body.submitted_answer, question.correct_answer)
    attempt = Attempt(
        question_id=question.id,
        submitted_answer=body.submitted_answer,
        is_correct=correct,
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return AttemptOut(
        id=attempt.id,
        question_id=question.id,
        is_correct=correct,
        correct_answer=question.correct_answer,
    )
