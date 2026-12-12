from datetime import datetime, timezone
from app.errors import EventAlreadyStartedError, NotEnoughSeatsError
from bson import ObjectId
from pymongo.database import Database
from app.database import to_object_id
from app.schemas import BookingResponse, UserResponse
from app.errors import (
    EventAlreadyStartedError,
    EventNotFoundError,
    NotEnoughSeatsError,
)



def book_tickets(
    db: Database, event_id: str, user: UserResponse, tickets: int
) -> BookingResponse:
    """Book tickets for a user, use up the seats and return the booking."""
    event = db.events.find_one({"_id": to_object_id(event_id, EventNotFoundError)})
    if event is None:
        raise EventNotFoundError()

    now = datetime.now(timezone.utc)

    if event["starts_at"] <= now:
        raise EventAlreadyStartedError()
    if tickets > event["seats_available"]:
        raise NotEnoughSeatsError()

    # The real guard. The seats are only subtracted if enough are still there,
    # and MongoDB does the check and the subtraction as one step.
    reserved = db.events.update_one(
        {"_id": event["_id"], "seats_available": {"$gte": tickets}},
        {"$inc": {"seats_available": -tickets}},
    )
    if reserved.matched_count == 0:
        raise NotEnoughSeatsError()

    booking = {
        "user_id": ObjectId(user.id),
        "event_id": event["_id"],
        "tickets": tickets,
        # The price is saved at booking time, so later price changes don't affect it.
        "total_price": event["ticket_price"] * tickets,
        "status": "confirmed",
        "booked_at": now,
    }
    db.bookings.insert_one(booking)  # MongoDB adds the "_id" to this dict.
    return to_booking_response(booking)



def to_booking_response(booking: dict) -> BookingResponse:
    """Turn a stored booking document into the details we send out."""
    return BookingResponse(
        id=str(booking["_id"]),
        event_id=str(booking["event_id"]),
        user_id=str(booking["user_id"]),
        tickets=booking["tickets"],
        total_price=booking["total_price"],
        status=booking["status"],
        booked_at=booking["booked_at"],
    )