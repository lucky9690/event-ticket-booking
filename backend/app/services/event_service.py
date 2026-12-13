import re
from datetime import date, datetime, time, timedelta, timezone

from bson import ObjectId
from pymongo import ASCENDING, ReturnDocument
from pymongo.database import Database

from app.database import insert_unique, to_object_id, unique_violation_as
from app.errors import EventCodeAlreadyExistsError, EventHasBookingsError, EventNotFoundError
from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if _code_is_taken(db, data.code):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    insert_unique(db.events, document, EventCodeAlreadyExistsError)
    return to_event_response(document)


def update_event(db: Database, event_id: str, data: EventCreate) -> EventResponse:
    """Replace an event's details and return the updated event."""
    object_id = to_object_id(event_id, EventNotFoundError)

    if _code_is_taken(db, data.code, ignoring=object_id):
        raise EventCodeAlreadyExistsError()

    # If another request took this code after our quick check, the unique
    # index refuses the write and we raise a clean business error.
    with unique_violation_as(EventCodeAlreadyExistsError):
        updated = db.events.find_one_and_update(
            {"_id": object_id},
            {"$set": data.model_dump()},
            return_document=ReturnDocument.AFTER,
        )

    if updated is None:
        raise EventNotFoundError()
    return to_event_response(updated)



def delete_event(db: Database, event_id: str) -> None:
    """Delete the event with this id, unless people have booked it."""
    object_id = to_object_id(event_id, EventNotFoundError)

    if db.bookings.find_one({"event_id": object_id}):
        raise EventHasBookingsError()

    result = db.events.delete_one({"_id": object_id})
    if result.deleted_count == 0:
        raise EventNotFoundError()



def add_seats(db: Database, event_id: str, seats: int) -> EventResponse:
    """Add seats to an event and return the updated event."""
    # $inc adds inside the database, so two admins adding at once both count.
    updated = db.events.find_one_and_update(
        {"_id": to_object_id(event_id, EventNotFoundError)},
        {"$inc": {"seats_available": seats}},
        return_document=ReturnDocument.AFTER,
    )
    if updated is None:
        raise EventNotFoundError()
    return to_event_response(updated)



def list_events(db: Database) -> list[EventResponse]:
    """Return the events that have not started yet, soonest first."""
    return _find_upcoming_events(db, {})


def search_events(
    db: Database,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[EventResponse]:
    """Return upcoming events matching the search, soonest first."""
    query: dict = {}
    if name:
        query["name"] = _contains_text(name)
    if venue:
        query["venue"] = _contains_text(venue)
    if category:
        query["category"] = _equals_text(category)

    price = _bounds(min_price, max_price)
    if price:
        query["ticket_price"] = price

    starts = _bounds(
        _start_of_day(date_from) if date_from is not None else None,
        # Everything before the start of the next day, so the last day is included.
        _start_of_day(date_to + timedelta(days=1)) if date_to is not None else None,
        upper_inclusive=False,
    )
    if starts:
        query["starts_at"] = starts

    return _find_upcoming_events(db, query)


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


def _code_is_taken(
    db: Database, code: str, ignoring: ObjectId | None = None
) -> bool:
    """Quick friendly check. The unique index is the final guard."""
    query: dict = {"code": code}
    if ignoring is not None:
        # An event never conflicts with its own code.
        query["_id"] = {"$ne": ignoring}
    return db.events.find_one(query) is not None


def _contains_text(text: str) -> dict:
    """Filter for 'contains this text', ignoring capital letters."""
    # re.escape makes the text match literally, so characters like "." or "("
    # typed by a user can't change the meaning of the search.
    return {"$regex": re.escape(text), "$options": "i"}


def _equals_text(text: str) -> dict:
    """Filter for 'is exactly this text', ignoring capital letters."""
    # The anchors ^ and $ make the whole value match, not just a part of it.
    return {"$regex": f"^{re.escape(text)}$", "$options": "i"}


def _bounds(lower=None, upper=None, upper_inclusive: bool = True) -> dict:
    """Filter for 'from lower to upper'. A missing bound is simply left out."""
    bounds: dict = {}
    if lower is not None:  # "is not None" so a bound of 0 still counts.
        bounds["$gte"] = lower
    if upper is not None:
        bounds["$lte" if upper_inclusive else "$lt"] = upper
    return bounds


def _start_of_day(day: date) -> datetime:
    """The first moment of the given day, in UTC."""
    return datetime.combine(day, time.min, tzinfo=timezone.utc)


def _find_upcoming_events(db: Database, query: dict) -> list[EventResponse]:
    """Run a query, keep only events that have not started, soonest first."""
    # This sits on the same field as any date range in the query, and
    # MongoDB requires every condition on a field to hold.
    starts = {**query.get("starts_at", {}), "$gt": datetime.now(timezone.utc)}
    cursor = db.events.find({**query, "starts_at": starts}).sort(
        "starts_at", ASCENDING
    )
    return [to_event_response(event) for event in cursor]