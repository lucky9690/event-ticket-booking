from pymongo import ASCENDING, MongoClient
from pymongo.database import Database

from app.config import settings

client = MongoClient(settings.mongodb_url)


def get_db() -> Database:
    """Return the application database. Used as a FastAPI dependency."""
    return client[settings.database_name]


def ensure_indexes(db: Database) -> None:
    """Create the rules the database must enforce itself. Safe to run many times."""
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.events.create_index([("code", ASCENDING)], unique=True)