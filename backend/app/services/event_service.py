from pymongo.database import Database
from datetime import datetime, timezone
from app.database import insert_unique
from app.errors import EventCodeAlreadyExistsError
from app.schemas import EventCreate, EventResponse
from pymongo import ASCENDING
import re

def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if db.events.find_one({"code": data.code}):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    insert_unique(db.events, document, EventCodeAlreadyExistsError)
    return to_event_response(document)


def list_events(db: Database) -> list[EventResponse]:
    """Return the events that have not started yet, soonest first."""
    upcoming = {"starts_at": {"$gt": datetime.now(timezone.utc)}}
    cursor = db.events.find(upcoming).sort("starts_at", ASCENDING)
    return [to_event_response(event) for event in cursor]


def search_events(db: Database, name: str | None = None) -> list[EventResponse]:
    """Return events matching the search, soonest first."""
    query: dict = {}
    if name:
        # re.escape makes the text match literally, so characters like "." or "("
        # typed by a user can't change the meaning of the search.
        query["name"] = {"$regex": re.escape(name), "$options": "i"}
    cursor = db.events.find(query).sort("starts_at", ASCENDING)
    return [to_event_response(event) for event in cursor]


def to_event_response(event: dict) -> EventResponse:
    """Turn a stored event document into the details we send out."""
    return EventResponse(
        id=str(event["_id"]),
        code=event["code"],
        name=event["name"],
        venue=event["venue"],
        category=event["category"],
        starts_at=event["starts_at"],
        ticket_price=event["ticket_price"],
        seats_available=event["seats_available"],
    )