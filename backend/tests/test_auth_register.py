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