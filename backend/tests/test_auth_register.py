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