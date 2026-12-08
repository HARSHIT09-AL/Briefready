
from datetime import datetime, timedelta, timezone

import jwt

from backend.auth import SECRET_KEY, ALGORITHM


def test_invalid_token_is_rejected(client):
    response = client.get(
        "/api/me",
        headers={
            "Authorization": "Bearer invalid.token.value"
        }
    )

    assert response.status_code == 401


def test_expired_token_is_rejected(client):
    expired_payload = {
        "sub": "1",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=5)
    }

    expired_token = jwt.encode(
        expired_payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = client.get(
        "/api/me",
        headers={
            "Authorization": f"Bearer {expired_token}"
        }
    )

    assert response.status_code == 401


def test_missing_token_is_rejected(client):
    response = client.get("/api/me")

    assert response.status_code == 401
