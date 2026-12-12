import pytest


@pytest.fixture
def credentials():
    """Email and password of a user that registers in the tests below."""
    return {"email": "asha@example.com", "password": "Secret123"}


@pytest.fixture
def registered_user(client, credentials):
    """Create a user through the real API so login has someone to find."""
    response = client.post(
        "/api/auth/register", json={"name": "Asha", **credentials}
    )
    assert response.status_code == 201


def test_login_returns_access_token(client, registered_user, credentials):
    response = client.post("/api/auth/login", json=credentials)

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    

def test_login_rejects_wrong_password(client, registered_user, credentials):
    response = client.post(
        "/api/auth/login", json={**credentials, "password": "WrongPass999"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
    assert "access_token" not in response.json() 
    


def test_login_rejects_unknown_email(client, registered_user, credentials):
    response = client.post(
        "/api/auth/login", json={**credentials, "email": "nobody@example.com"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
    assert "access_token" not in response.json()   