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