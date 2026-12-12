import pytest
from pymongo.errors import DuplicateKeyError

from app.database import ensure_indexes


def test_database_rejects_two_users_with_the_same_email(db):
    ensure_indexes(db)

    db.users.insert_one({"email": "asha@example.com"})

    with pytest.raises(DuplicateKeyError):
        db.users.insert_one({"email": "asha@example.com"})
        
        
def test_database_rejects_two_events_with_the_same_code(db):
    ensure_indexes(db)

    db.events.insert_one({"code": "EVT001"})

    with pytest.raises(DuplicateKeyError):
        db.events.insert_one({"code": "EVT001"})        