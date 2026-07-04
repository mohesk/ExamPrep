from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.auth import require_auth
from app.main import app

client = TestClient(app)


def test_login_rejects_wrong_password():
    r = client.post("/login", json={"password": "nope"})
    assert r.status_code == 401


def test_login_returns_token():
    r = client.post("/login", json={"password": "dev-password"})
    assert r.status_code == 200
    body = r.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def _protected_app() -> TestClient:
    """A tiny app that mounts a route behind require_auth for testing."""
    test_app = FastAPI()

    @test_app.get("/secret")
    def secret(_: str = Depends(require_auth)):
        return {"ok": True}

    return TestClient(test_app)


def test_protected_route_requires_token():
    assert _protected_app().get("/secret").status_code == 401


def test_protected_route_slides_expiry():
    token = client.post("/login", json={"password": "dev-password"}).json()[
        "access_token"
    ]
    r = _protected_app().get(
        "/secret", headers={"Authorization": f"Bearer {token}"}
    )
    assert r.status_code == 200
    # Every authenticated request must hand back a fresh token.
    assert r.headers.get("X-Refresh-Token")


def test_protected_route_rejects_garbage_token():
    r = _protected_app().get(
        "/secret", headers={"Authorization": "Bearer not-a-jwt"}
    )
    assert r.status_code == 401
