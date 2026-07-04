from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Level = Literal["Higher", "Ordinary"]


# ---- Auth ----
class LoginRequest(BaseModel):
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---- Topics ----
class TopicCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)


class TopicUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=200)


class TopicOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subject_id: int
    name: str


# ---- Subjects ----
class SubjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    level: Level
    description: str = ""
    exam_structure: str = ""


class SubjectUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    level: Level
    description: str = ""
    exam_structure: str = ""


class SubjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    level: str
    description: str
    exam_structure: str


class SubjectWithTopicsOut(SubjectOut):
    topics: list[TopicOut] = []


# ---- Practice / Questions ----
class QuestionOut(BaseModel):
    """A question as sent to the frontend during practice — the solution and
    correct answer are deliberately withheld until explicitly requested."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    topic_id: int
    source: str
    difficulty: str
    question_text: str


class SolutionOut(BaseModel):
    """Revealed only when the 'Solution' button is clicked."""

    question_id: int
    correct_answer: str
    solution_steps: list[str]


class PracticeRequest(BaseModel):
    difficulty: Literal["easy", "medium", "hard"] = "medium"


class AttemptCreate(BaseModel):
    question_id: int
    submitted_answer: str


class AttemptOut(BaseModel):
    id: int
    question_id: int
    is_correct: bool
    correct_answer: str


# ---- Dashboard ----
class DashboardTopic(BaseModel):
    id: int
    name: str
    # None means "not started" — no history yet.
    readiness: float | None
    attempts: int


class DashboardOut(BaseModel):
    id: int
    name: str
    level: str
    description: str
    exam_structure: str
    topics: list[DashboardTopic]


# ---- Exam ----
class ExamStartOut(BaseModel):
    """The exam as presented — questions only, no answers."""

    session_id: int
    subject_id: int
    total: int
    questions: list[QuestionOut]


class ExamAnswer(BaseModel):
    question_id: int
    submitted_answer: str = ""


class ExamSubmitRequest(BaseModel):
    answers: list[ExamAnswer]


class ExamResultQuestion(BaseModel):
    question_id: int
    question_text: str
    submitted_answer: str
    correct_answer: str
    is_correct: bool
    solution_steps: list[str]


class ExamResultOut(BaseModel):
    session_id: int
    score: int
    total: int
    questions: list[ExamResultQuestion]
