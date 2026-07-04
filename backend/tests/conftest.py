import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.auth import require_auth
from app.database import Base, get_db
from app.main import app

TEST_DB_URL = "postgresql+psycopg2://examprep:examprep@localhost:5432/examprep_test"

engine = create_engine(TEST_DB_URL)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture(autouse=True)
def _fresh_schema():
    """Drop and recreate all tables around each test for isolation."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client():
    """TestClient with the DB pointed at the test database and auth bypassed.

    Auth itself is covered by test_auth.py; here we exercise CRUD behaviour.
    """

    def _override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[require_auth] = lambda: "owner"
    yield TestClient(app)
    app.dependency_overrides.clear()
