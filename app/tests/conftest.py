import os
import sys

os.environ["TESTING"] = "1"

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app              
from db.base import Base, get_db   

from models.user import User    


from routers.user_router import hash_password  


TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


@pytest.fixture()
def db_session():
    """
    Clean in-memory SQLite DB for every test.
    drop_all + create_all resets all tables before each test.
    Your original DB (PostgreSQL/SQLite) is NEVER touched.
    """
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client(db_session):
    """
    FastAPI TestClient using in-memory test DB.
    Overrides get_db so every route uses db_session.
    """
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture()
def create_user(db_session):
    """
    Inserts a user directly into the test DB.
    Matches your User model fields: name, username, email, password, role.
    """
    def _create_user(
        username="testuser",
        email="test@example.com",
        role="user",
        password="Test@1234"
    ):
        user = User(
            name="Test User",
            username=username,
            email=email,
            password=hash_password(password),
            role=role
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return user

    return _create_user


@pytest.fixture()
def login_token(client):
    """
    Logs in via /api/users/login and returns the JWT access_token.
    """
    def _login_token(username, password="Test@1234"):
        response = client.post(
            "/api/users/login",
            data={
                "username": username,
                "password": password
            }
        )
        assert response.status_code == 200, (
            f"Login failed for '{username}': {response.json()}"
        )
        return response.json()["access_token"]

    return _login_token
