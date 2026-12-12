import re
from datetime import datetime, timezone

from pymongo import ASCENDING
from pymongo.database import Database

from app.database import insert_unique
from app.errors import EventCodeAlreadyExistsError
from app.schemas import EventCreate, EventResponse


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
    return _find_events(db, upcoming)


def search_events(
    db: Database,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
) -> list[EventResponse]:
    """Return events matching the search, soonest first."""
    query: dict = {}
    if name:
        query["name"] = _contains_text(name)
    if venue:
        query["venue"] = _contains_text(venue)
    if category:
        query["category"] = _equals_text(category)
    if min_price is not None:
        query.setdefault("ticket_price", {})["$gte"] = min_price
    if max_price is not None:
        query.setdefault("ticket_price", {})["$lte"] = max_price
    return _find_events(db, query)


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


def _contains_text(text: str) -> dict:
    """Filter for 'contains this text', ignoring capital letters."""
    # re.escape makes the text match literally, so characters like "." or "("
    # typed by a user can't change the meaning of the search.
    return {"$regex": re.escape(text), "$options": "i"}


def _equals_text(text: str) -> dict:
    """Filter for 'is exactly this text', ignoring capital letters."""
    # The anchors ^ and $ make the whole value match, not just a part of it.
    return {"$regex": f"^{re.escape(text)}$", "$options": "i"}


def _find_events(db: Database, query: dict) -> list[EventResponse]:
    """Run a query on events and return the matches, soonest first."""
    cursor = db.events.find(query).sort("starts_at", ASCENDING)
    return [to_event_response(event) for event in cursor]