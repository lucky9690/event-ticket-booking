from unittest.mock import patch

from fastapi.testclient import TestClient

from app.database import ensure_indexes
from app.main import app

def test_register_creates_user_and_returns_201(client):
    payload = {
        "name": "Asha",
        "email": "asha@example.com",
        "password": "Secret123",
    }

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "asha@example.com"
    assert "id" in body
    assert "password" not in body
    

def test_register_rejects_duplicate_email(client, db):
    payload = {
        "name": "Asha",
        "email": "asha@example.com",
        "password": "Secret123",
    }

    first = client.post("/api/auth/register", json=payload)
    second = client.post("/api/auth/register", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["detail"] == "Email already registered"
    assert db.users.count_documents({"email": "asha@example.com"}) == 1
    
    
    
def test_register_returns_409_when_duplicate_slips_past_the_email_check(client, db):
    ensure_indexes(db)
    db.users.insert_one(
        {"name": "Asha", "email": "asha@example.com", "password_hash": "x"}
    )
    payload = {
        "name": "Asha",
        "email": "asha@example.com",
        "password": "Secret123",
    }
    # Return real HTTP responses instead of raising crashes inside the test.
    lenient_client = TestClient(app, raise_server_exceptions=False)

    # Simulate the race: the "does this email exist?" check finds nothing.
    with patch("pymongo.collection.Collection.find_one", return_value=None):
        response = lenient_client.post("/api/auth/register", json=payload)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"
    assert db.users.count_documents({"email": "asha@example.com"}) == 1