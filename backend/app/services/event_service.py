from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.errors import EventCodeAlreadyExistsError
from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if db.events.find_one({"code": data.code}):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    try:
        db.events.insert_one(document)  # MongoDB adds the "_id" to this dict.
    except DuplicateKeyError as error:
        # Another request saved the same code after our quick check.
        raise EventCodeAlreadyExistsError() from error
    return to_event_response(document)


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