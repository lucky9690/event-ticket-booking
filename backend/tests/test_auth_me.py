from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.config import settings

def test_me_requires_a_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"
    
    

def test_me_returns_the_logged_in_user(client, registered_user, credentials):
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]

    response = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == credentials["email"]
    assert body["name"] == "Asha"
    assert "id" in body
    assert "password" not in body
    assert "password_hash" not in body
    


def test_me_rejects_a_garbage_token(client):
    response = client.get(
        "/api/auth/me", headers={"Authorization": "Bearer not-a-real-token"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"
    
    
def make_token(secret: str, expires_in: timedelta) -> str:
    """Build a token for tests, with any signing secret and expiry we choose."""
    claims = {
        "sub": "a" * 24,
        "exp": datetime.now(timezone.utc) + expires_in,
    }
    return jwt.encode(claims, secret, algorithm=settings.jwt_algorithm)


@pytest.mark.parametrize(
    "secret, expires_in",
    [
        (settings.jwt_secret_key, timedelta(minutes=-1)),  # expired
        ("x" * 32, timedelta(hours=1)),  # signed with a different secret
    ],
    ids=["expired", "wrong-signature"],
)
def test_me_rejects_expired_or_forged_tokens(client, secret, expires_in):
    token = make_token(secret, expires_in)

    response = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"
    

def test_me_rejects_token_of_a_deleted_user(
    client, db, registered_user, credentials
):
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    db.users.delete_many({})

    response = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"
    
        