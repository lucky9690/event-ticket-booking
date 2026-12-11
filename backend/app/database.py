from pymongo import MongoClient
from pymongo.database import Database

from app.config import settings

client = MongoClient(settings.mongodb_url)


def get_db() -> Database:
    """Return the application database. Used as a FastAPI dependency."""
    return client[settings.database_name]