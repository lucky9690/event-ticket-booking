from datetime import datetime, timezone

from bson import ObjectId
from pymongo import DESCENDING, ReturnDocument
from pymongo.database import Database

from app.database import to_object_id
from app.errors import (
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    EventAlreadyStartedError,
    EventNotFoundError,
    NotEnoughSeatsError,
)
from app.schemas import BookingResponse, UserResponse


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

    _reserve_seats(db, event["_id"], tickets)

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


def list_user_bookings(db: Database, user: UserResponse) -> list[BookingResponse]:
    """Return the bookings made by this user, most recent first."""
    bookings = list(
        db.bookings.find({"user_id": ObjectId(user.id)}).sort("booked_at", DESCENDING)
    )
    # One query for all the events, instead of one query per booking.
    event_ids = list({booking["event_id"] for booking in bookings})
    events = {event["_id"]: event for event in db.events.find({"_id": {"$in": event_ids}})}
    return [
        to_booking_response(booking, events.get(booking["event_id"]))
        for booking in bookings
    ]



def cancel_booking(
    db: Database, booking_id: str, user: UserResponse
) -> BookingResponse:
    """Cancel one of the user's bookings and give its tickets back to the event."""
    owned = {
        "_id": to_object_id(booking_id, BookingNotFoundError),
        "user_id": ObjectId(user.id),
    }

    booking = db.bookings.find_one(owned)
    if booking is None:
        raise BookingNotFoundError()
    if booking["status"] == "cancelled":
        raise BookingAlreadyCancelledError()

    # Checked before anything is changed, so a refused cancel changes nothing.
    event = db.events.find_one({"_id": booking["event_id"]})
    if event is None:
        raise EventNotFoundError()
    if event["starts_at"] <= datetime.now(timezone.utc):
        raise EventAlreadyStartedError()

    # Only a booking that is still confirmed matches, and MongoDB changes its
    # status in one step, so the seats can only be returned once.
    cancelled = db.bookings.find_one_and_update(
        {**owned, "status": "confirmed"},
        {"$set": {"status": "cancelled"}},
        return_document=ReturnDocument.AFTER,
    )
    if cancelled is None:
        # Someone cancelled it between our look and our update.
        raise BookingAlreadyCancelledError()

    db.events.update_one(
        {"_id": booking["event_id"]},
        {"$inc": {"seats_available": cancelled["tickets"]}},
    )
    return to_booking_response(cancelled)



def to_booking_response(booking: dict, event: dict | None = None) -> BookingResponse:
    """Turn a stored booking document into the details we send out."""
    return BookingResponse(
        id=str(booking["_id"]),
        event_id=str(booking["event_id"]),
        user_id=str(booking["user_id"]),
        tickets=booking["tickets"],
        total_price=booking["total_price"],
        status=booking["status"],
        booked_at=booking["booked_at"],
        event_name=event["name"] if event else None,
        event_starts_at=event["starts_at"] if event else None,
    )



def _reserve_seats(db: Database, event_id: ObjectId, tickets: int) -> None:
    """Take the seats, or raise if they ran out. This is the real guard."""
    # The seats are only subtracted if enough are still there, and MongoDB
    # does the check and the subtraction as one step.
    reserved = db.events.update_one(
        {"_id": event_id, "seats_available": {"$gte": tickets}},
        {"$inc": {"seats_available": -tickets}},
    )
    if reserved.matched_count == 0:
        raise NotEnoughSeatsError()