import pytest

from app.ai import client as ai_client
from app.ai.schema import GeneratedQuestion
from app.models import Question


@pytest.fixture
def fake_ai(monkeypatch):
    def _fake(**kwargs):
        return GeneratedQuestion(
            question_text=f"Q on {kwargs['topic']}",
            correct_answer="42",
            solution_steps=["think", "42"],
        )

    monkeypatch.setattr(ai_client, "generate_question", _fake)


def _subject_with_topics(client, n_topics=3):
    sid = client.post(
        "/subjects",
        json={"name": "Maths", "level": "Higher", "description": "d", "exam_structure": ""},
    ).json()["id"]
    for i in range(n_topics):
        client.post(f"/subjects/{sid}/topics", json={"name": f"Topic{i}"})
    return sid


def test_exam_requires_topics(client):
    sid = client.post(
        "/subjects",
        json={"name": "Empty", "level": "Higher", "description": "", "exam_structure": ""},
    ).json()["id"]
    r = client.post(f"/subjects/{sid}/exam")
    assert r.status_code == 400


def test_start_exam_generates_ten_without_answers(client, fake_ai, db):
    sid = _subject_with_topics(client, n_topics=3)
    r = client.post(f"/subjects/{sid}/exam")
    assert r.status_code == 201
    body = r.json()
    assert body["total"] == 10
    assert len(body["questions"]) == 10
    for q in body["questions"]:
        assert "correct_answer" not in q
        assert "solution_steps" not in q

    # 10 exam questions persisted, distributed round-robin across 3 topics.
    exam_qs = db.query(Question).filter(Question.source == "exam").all()
    assert len(exam_qs) == 10
    counts = {}
    for q in exam_qs:
        counts[q.topic_id] = counts.get(q.topic_id, 0) + 1
    # Round-robin over 3 topics across 10 → 4/3/3.
    assert sorted(counts.values()) == [3, 3, 4]


def test_submit_scores_and_reveals(client, fake_ai):
    sid = _subject_with_topics(client)
    start = client.post(f"/subjects/{sid}/exam").json()
    qids = [q["id"] for q in start["questions"]]

    # Answer 7 correct ("42"), 3 wrong.
    answers = [
        {"question_id": qid, "submitted_answer": "42" if i < 7 else "0"}
        for i, qid in enumerate(qids)
    ]
    r = client.post(
        f"/exam/{start['session_id']}/submit", json={"answers": answers}
    )
    assert r.status_code == 200
    body = r.json()
    assert body["score"] == 7
    assert body["total"] == 10
    # Correct answers and solutions are revealed on the result.
    assert all(q["correct_answer"] == "42" for q in body["questions"])
    assert all(q["solution_steps"] for q in body["questions"])


def test_submit_twice_conflicts(client, fake_ai):
    sid = _subject_with_topics(client)
    start = client.post(f"/subjects/{sid}/exam").json()
    answers = [
        {"question_id": q["id"], "submitted_answer": "42"}
        for q in start["questions"]
    ]
    sess = start["session_id"]
    assert client.post(f"/exam/{sess}/submit", json={"answers": answers}).status_code == 200
    r = client.post(f"/exam/{sess}/submit", json={"answers": answers})
    assert r.status_code == 409


def test_submit_missing_session_404(client):
    assert client.post("/exam/999/submit", json={"answers": []}).status_code == 404


def test_exam_results_feed_dashboard_readiness(client, fake_ai):
    sid = _subject_with_topics(client, n_topics=1)
    start = client.post(f"/subjects/{sid}/exam").json()
    # All correct.
    answers = [
        {"question_id": q["id"], "submitted_answer": "42"}
        for q in start["questions"]
    ]
    client.post(f"/exam/{start['session_id']}/submit", json={"answers": answers})

    dash = client.get(f"/subjects/{sid}/dashboard").json()
    topic = dash["topics"][0]
    assert topic["attempts"] == 10  # all 10 exam questions on the one topic
    assert topic["readiness"] == 100.0
