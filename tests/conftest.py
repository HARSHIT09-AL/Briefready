
import os
import uuid

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SECRET_KEY"] = (
    "briefready-testing-secret-key-2026-"
    "strong-and-long-enough-for-hs256"
)

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.database import Base, engine


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def registered_user(client):
    email = f"{uuid.uuid4().hex}@example.com"
    password = "TestPassword123"

    registration = client.post(
        "/api/register",
        json={
            "email": email,
            "password": password
        }
    )

    assert registration.status_code == 201

    login = client.post(
        "/api/login",
        json={
            "email": email,
            "password": password
        }
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    return {
        "email": email,
        "headers": {
            "Authorization": f"Bearer {token}"
        }
    }
