from datetime import datetime, timedelta, timezone

import pytest

from app.ai import client as ai_client
from app.ai.schema import GeneratedQuestion
from app.grading import is_answer_correct
from app.models import Attempt, Question
from app.readiness import topic_readiness


@pytest.fixture
def subject_and_topic(client):
    sid = client.post(
        "/subjects",
        json={"name": "Maths", "level": "Higher", "description": "d", "exam_structure": ""},
    ).json()["id"]
    tid = client.post(f"/subjects/{sid}/topics", json={"name": "Algebra"}).json()["id"]
    return sid, tid


@pytest.fixture
def fake_ai(monkeypatch):
    def _fake(**kwargs):
        return GeneratedQuestion(
            question_text=f"Solve x for {kwargs['topic']}",
            correct_answer="x = 4",
            solution_steps=["Move terms", "Divide", "x = 4"],
        )

    monkeypatch.setattr(ai_client, "generate_question", _fake)


def test_generate_practice_withholds_solution(client, subject_and_topic, fake_ai):
    sid, tid = subject_and_topic
    r = client.post(
        f"/subjects/{sid}/topics/{tid}/practice", json={"difficulty": "medium"}
    )
    assert r.status_code == 201
    body = r.json()
    assert body["question_text"].startswith("Solve x")
    assert body["difficulty"] == "medium"
    # Solution and answer must NOT be present in the practice payload.
    assert "solution_steps" not in body
    assert "correct_answer" not in body


def test_solution_endpoint_reveals(client, subject_and_topic, fake_ai):
    sid, tid = subject_and_topic
    qid = client.post(
        f"/subjects/{sid}/topics/{tid}/practice", json={"difficulty": "easy"}
    ).json()["id"]

    r = client.get(f"/questions/{qid}/solution")
    assert r.status_code == 200
    assert r.json()["correct_answer"] == "x = 4"
    assert r.json()["solution_steps"] == ["Move terms", "Divide", "x = 4"]


def test_attempt_grading(client, subject_and_topic, fake_ai):
    sid, tid = subject_and_topic
    qid = client.post(
        f"/subjects/{sid}/topics/{tid}/practice", json={"difficulty": "easy"}
    ).json()["id"]

    # Correct (with sloppy formatting — normalisation should still match).
    r = client.post("/attempts", json={"question_id": qid, "submitted_answer": "X = 4 "})
    assert r.status_code == 201
    assert r.json()["is_correct"] is True
    assert r.json()["correct_answer"] == "x = 4"

    # Incorrect
    r = client.post("/attempts", json={"question_id": qid, "submitted_answer": "x = 9"})
    assert r.json()["is_correct"] is False


def test_practice_missing_topic_404(client, subject_and_topic, fake_ai):
    sid, _ = subject_and_topic
    r = client.post(f"/subjects/{sid}/topics/999/practice", json={"difficulty": "easy"})
    assert r.status_code == 404


def test_dashboard_reflects_attempts(client, subject_and_topic, fake_ai):
    sid, tid = subject_and_topic

    # No history yet → readiness None.
    r = client.get(f"/subjects/{sid}/dashboard")
    assert r.status_code == 200
    topic = r.json()["topics"][0]
    assert topic["readiness"] is None
    assert topic["attempts"] == 0

    qid = client.post(
        f"/subjects/{sid}/topics/{tid}/practice", json={"difficulty": "easy"}
    ).json()["id"]
    client.post("/attempts", json={"question_id": qid, "submitted_answer": "x = 4"})

    r = client.get(f"/subjects/{sid}/dashboard")
    topic = r.json()["topics"][0]
    assert topic["attempts"] == 1
    assert topic["readiness"] == 100.0


def test_grading_normalisation():
    assert is_answer_correct("  X = 4. ", "x = 4")
    assert not is_answer_correct("5", "4")


def test_readiness_weights_recent_more(db):
    """A recent wrong answer should drag readiness below 50% even though an
    equal number of old answers were correct."""
    from app.models import Subject, Topic

    subject = Subject(name="S", level="Higher", description="", exam_structure="")
    db.add(subject)
    db.flush()
    topic = Topic(subject_id=subject.id, name="T")
    db.add(topic)
    db.flush()
    q = Question(
        topic_id=topic.id,
        source="practice",
        difficulty="easy",
        question_text="q",
        solution_steps=["s"],
        correct_answer="a",
    )
    db.add(q)
    db.flush()

    now = datetime.now(timezone.utc)
    # Old correct (60 days ago), recent wrong (today).
    db.add(Attempt(question_id=q.id, submitted_answer="a", is_correct=True,
                   submitted_at=now - timedelta(days=60)))
    db.add(Attempt(question_id=q.id, submitted_answer="b", is_correct=False,
                   submitted_at=now))
    db.commit()

    percent, n = topic_readiness(db, topic.id)
    assert n == 2
    assert percent < 50.0  # recent wrong answer dominates
