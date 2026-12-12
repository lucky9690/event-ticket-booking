from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.database import ensure_indexes
from app.main import app


@pytest.fixture
def payload():
    """A valid registration request body, reused by the tests below."""
    return {"name": "Asha", "email": "asha@example.com", "password": "Secret123"}


def test_register_creates_user_and_returns_201(client, payload):
    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == payload["email"]
    assert "id" in body
    assert "password" not in body
    
def test_register_gives_new_users_the_user_role(client, payload):
    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 201
    assert response.json()["role"] == "user"   
    
    
def test_register_ignores_a_role_sent_by_the_client(client, db, payload):
    payload["role"] = "admin"

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 201
    assert response.json()["role"] == "user"
    assert db.users.find_one({"email": payload["email"]})["role"] == "user"     


def test_register_rejects_duplicate_email(client, db, payload):
    first = client.post("/api/auth/register", json=payload)
    second = client.post("/api/auth/register", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["detail"] == "Email already registered"
    assert db.users.count_documents({"email": payload["email"]}) == 1


def test_register_returns_409_when_duplicate_slips_past_the_email_check(
    client, db, payload
):
    # `client` is needed so the app uses the test database.
    ensure_indexes(db)
    db.users.insert_one(
        {"name": "Asha", "email": payload["email"], "password_hash": "x"}
    )
    # Return real HTTP responses instead of raising crashes inside the test.
    lenient_client = TestClient(app, raise_server_exceptions=False)

    # Simulate the race: the "does this email exist?" check finds nothing.
    with patch("pymongo.collection.Collection.find_one", return_value=None):
        response = lenient_client.post("/api/auth/register", json=payload)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"
    assert db.users.count_documents({"email": payload["email"]}) == 1


@pytest.mark.parametrize(
    "field, bad_value",
    [
        ("email", "not-an-email"),
        ("password", "abc"),
    ],
)
def test_register_rejects_invalid_input(client, db, payload, field, bad_value):
    payload[field] = bad_value

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 422
    assert db.users.count_documents({}) == 0