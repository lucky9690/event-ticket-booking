from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from bson import ObjectId
from pymongo.collection import Collection


def make_event(code: str, starts_in: timedelta, **overrides) -> dict:
    """A stored event document that starts the given time from now.

    Pass keyword arguments such as name="Jazz Night" to change any field.
    """
    event = {
        "code": code,
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": datetime.now(timezone.utc) + starts_in,
        "ticket_price": 499.0,
        "seats_available": 100,
    }
    return {**event, **overrides}


def make_booking(user_id: str, event_id: ObjectId, **overrides) -> dict:
    """A stored booking document for the given user and event.

    Pass keyword arguments such as tickets=3 to change any field.
    """
    booking = {
        "user_id": ObjectId(user_id),
        "event_id": event_id,
        "tickets": 2,
        "total_price": 1000.0,
        "status": "confirmed",
        "booked_at": datetime.now(timezone.utc),
    }
    return {**booking, **overrides}


@contextmanager
def event_code_check_blind():
    """Simulate a race: inside this block, looking up an event finds nothing.

    Only the events collection is affected, so logging in still works.
    """
    real_find_one = Collection.find_one

    def find_one_blind_to_events(self, *args, **kwargs):
        if self.name == "events":
            return None
        return real_find_one(self, *args, **kwargs)

    with patch.object(Collection, "find_one", find_one_blind_to_events):
        yield


@contextmanager
def event_read_shows_seats(seats: int):
    """Simulate a race: inside this block, reading an event shows an old seat count.

    Only the events collection is affected, so logging in still works.
    """
    real_find_one = Collection.find_one

    def stale_find_one(self, *args, **kwargs):
        document = real_find_one(self, *args, **kwargs)
        if self.name == "events" and document is not None:
            document = {**document, "seats_available": seats}
        return document

    with patch.object(Collection, "find_one", stale_find_one):
        yield