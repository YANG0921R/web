pytest_plugins = ["pytest_asyncio"]

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest
from fastapi.testclient import TestClient
import tempfile
import os

from app.database import Base, get_db
from app.main import app
from app.repositories.question_repository import QuestionRepository
from app.services.question_service import QuestionService


@pytest.fixture(scope="function")
def db_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
def client(db_session, monkeypatch):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    monkeypatch.setattr("app.main.init_db", lambda: None)

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def repository(db_session):
    return QuestionRepository(db_session)


@pytest.fixture(scope="function")
def service(repository, monkeypatch):
    test_streak = os.path.join(tempfile.gettempdir(), "test_streak.json")
    monkeypatch.setattr("app.services.question_service.STREAK_FILE", test_streak)
    return QuestionService(repository)