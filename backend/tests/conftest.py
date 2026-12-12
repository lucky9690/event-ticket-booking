import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient

from app.config import settings
from app.database import get_db
from app.main import app
from datetime import datetime, timedelta, timezone


@pytest.fixture
def db():
    """Give each test a clean, separate test database."""
    # Safety check: never wipe the real application database.
    assert settings.test_database_name != settings.database_name

    mongo_client = MongoClient(settings.mongodb_url)
    mongo_client.drop_database(settings.test_database_name)
    yield mongo_client[settings.test_database_name]
    mongo_client.drop_database(settings.test_database_name)
    mongo_client.close()


@pytest.fixture
def client(db):
    """A test client whose app uses the test database instead of the real one."""
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()
    
    
@pytest.fixture
def credentials():
    """Email and password of a user that registers in the tests."""
    return {"email": "asha@example.com", "password": "Secret123"}


@pytest.fixture
def registered_user(client, credentials):
    """Create a user through the real API so login has someone to find."""
    response = client.post(
        "/api/auth/register", json={"name": "Asha", **credentials}
    )
    assert response.status_code == 201
    
    
    
@pytest.fixture
def user_headers(client, registered_user, credentials):
    """Authorization header for a logged-in normal user."""
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def event_payload():
    """A valid request body for creating an event, 30 days from now."""
    return {
        "code": "EVT001",
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "ticket_price": 499.0,
        "seats_available": 100,
    }
    
    
@pytest.fixture
def admin_headers(client, db):
    """Authorization header for a logged-in admin."""
    admin = {"email": "admin@example.com", "password": "AdminPass123"}
    client.post("/api/auth/register", json={"name": "Admin", **admin})
    db.users.update_one({"email": admin["email"]}, {"$set": {"role": "admin"}})
    token = client.post("/api/auth/login", json=admin).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}    