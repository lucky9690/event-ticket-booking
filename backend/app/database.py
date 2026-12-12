from contextlib import contextmanager

from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ASCENDING, MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.config import settings


def create_mongo_client() -> MongoClient:
    """Build the MongoDB client. tz_aware makes dates come back labelled as UTC."""
    return MongoClient(settings.mongodb_url, tz_aware=True)


client = create_mongo_client()


def get_db() -> Database:
    """Return the application database. Used as a FastAPI dependency."""
    return client[settings.database_name]


def ensure_indexes(db: Database) -> None:
    """Create the rules the database must enforce itself. Safe to run many times."""
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.events.create_index([("code", ASCENDING)], unique=True)


def to_object_id(value: str, error_class: type[Exception]) -> ObjectId:
    """Turn an id from a URL into a MongoDB id. A malformed id raises the given error."""
    try:
        return ObjectId(value)
    except InvalidId as invalid:
        # No document can have an id like this.
        raise error_class() from invalid


@contextmanager
def unique_violation_as(error_class: type[Exception]):
    """Inside this block, a write refused by a unique index raises the given error."""
    try:
        yield
    except DuplicateKeyError as duplicate:
        raise error_class() from duplicate


def insert_unique(
    collection: Collection, document: dict, error_class: type[Exception]
) -> None:
    """Insert a document. If a unique index refuses it, raise the given error instead."""
    with unique_violation_as(error_class):
        collection.insert_one(document)  # MongoDB adds the "_id" to this dict.