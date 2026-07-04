from app.models import Question


def _make_subject(client, name="Maths", level="Higher"):
    return client.post(
        "/subjects",
        json={
            "name": name,
            "level": level,
            "description": "desc",
            "exam_structure": "P1+P2",
        },
    )


def test_subject_crud_roundtrip(client):
    # Create
    r = _make_subject(client)
    assert r.status_code == 201
    sid = r.json()["id"]

    # List
    r = client.get("/subjects")
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["topics"] == []

    # Update
    r = client.put(
        f"/subjects/{sid}",
        json={
            "name": "Mathematics",
            "level": "Ordinary",
            "description": "d2",
            "exam_structure": "P1",
        },
    )
    assert r.status_code == 200
    assert r.json()["name"] == "Mathematics"
    assert r.json()["level"] == "Ordinary"

    # Delete (no dependents) succeeds
    assert client.delete(f"/subjects/{sid}").status_code == 204
    assert client.get("/subjects").json() == []


def test_duplicate_subject_name_409(client):
    assert _make_subject(client).status_code == 201
    r = _make_subject(client)
    assert r.status_code == 409
    assert "already exists" in r.json()["detail"]


def test_invalid_level_rejected(client):
    r = _make_subject(client, level="Foundation")
    assert r.status_code == 422


def test_topic_crud_and_duplicate(client):
    sid = _make_subject(client).json()["id"]

    r = client.post(f"/subjects/{sid}/topics", json={"name": "Algebra"})
    assert r.status_code == 201
    tid = r.json()["id"]

    # Duplicate topic name within same subject
    r = client.post(f"/subjects/{sid}/topics", json={"name": "Algebra"})
    assert r.status_code == 409

    # Rename
    r = client.put(f"/topics/{tid}", json={"name": "Calculus"})
    assert r.status_code == 200
    assert r.json()["name"] == "Calculus"

    # Delete (no dependents) succeeds
    assert client.delete(f"/topics/{tid}").status_code == 204


def test_delete_subject_blocked_by_topic_409(client):
    sid = _make_subject(client).json()["id"]
    client.post(f"/subjects/{sid}/topics", json={"name": "Algebra"})

    r = client.delete(f"/subjects/{sid}")
    assert r.status_code == 409
    assert "topics or exam history" in r.json()["detail"]


def test_delete_topic_blocked_by_question_409(client, db):
    sid = _make_subject(client).json()["id"]
    tid = client.post(f"/subjects/{sid}/topics", json={"name": "Algebra"}).json()[
        "id"
    ]

    # Insert a question directly (no generation endpoint yet).
    db.add(
        Question(
            topic_id=tid,
            source="practice",
            difficulty="easy",
            question_text="2+2?",
            solution_steps=["add them"],
            correct_answer="4",
        )
    )
    db.commit()

    r = client.delete(f"/topics/{tid}")
    assert r.status_code == 409
    assert "questions" in r.json()["detail"]


def test_delete_missing_subject_404(client):
    assert client.delete("/subjects/999").status_code == 404
