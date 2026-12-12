import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient

from app.config import settings
from app.database import get_db
from app.main import app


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