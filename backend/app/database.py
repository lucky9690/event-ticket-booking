from pymongo import ASCENDING, MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.config import settings

client = MongoClient(settings.mongodb_url)


def get_db() -> Database:
    """Return the application database. Used as a FastAPI dependency."""
    return client[settings.database_name]


def ensure_indexes(db: Database) -> None:
    """Create the rules the database must enforce itself. Safe to run many times."""
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.events.create_index([("code", ASCENDING)], unique=True)


def insert_unique(
    collection: Collection, document: dict, error_class: type[Exception]
) -> None:
    """Insert a document. If a unique index refuses it, raise the given error instead."""
    try:
        collection.insert_one(document)  # MongoDB adds the "_id" to this dict.
    except DuplicateKeyError as duplicate:
        raise error_class() from duplicate