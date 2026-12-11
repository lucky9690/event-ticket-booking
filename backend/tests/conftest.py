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