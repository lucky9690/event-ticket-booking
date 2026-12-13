from datetime import date

from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.schemas import (
    BookingCreate,
    BookingResponse,
    EventCreate,
    EventResponse,
    SeatsAdd,
    UserResponse,
)
from app.services import booking_service, event_service

router = APIRouter(prefix="/api", tags=["events"])


@router.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_event(event: EventCreate, db: Database = Depends(get_db)):
    """Create an event. Admin only."""
    return event_service.create_event(db, event)


@router.get(
    "/events",
    response_model=list[EventResponse],
    dependencies=[Depends(get_current_user)],
)
def list_events(db: Database = Depends(get_db)):
    """List events. Any logged-in user may call this."""
    return event_service.list_events(db)


@router.put(
    "/events/{event_id}",
    response_model=EventResponse,
    dependencies=[Depends(require_admin)],
)
def update_event(
    event_id: str, event: EventCreate, db: Database = Depends(get_db)
):
    """Update an event. Admin only."""
    return event_service.update_event(db, event_id, event)


@router.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_event(event_id: str, db: Database = Depends(get_db)):
    """Delete an event. Admin only."""
    event_service.delete_event(db, event_id)


@router.get(
    "/events/search",
    response_model=list[EventResponse],
    dependencies=[Depends(get_current_user)],
)
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Database = Depends(get_db),
):
    """Search events. Any logged-in user may call this."""
    return event_service.search_events(
        db,
        name=name,
        venue=venue,
        category=category,
        min_price=min_price,
        max_price=max_price,
        date_from=date_from,
        date_to=date_to,
    )


@router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event(
    event_id: str,
    booking: BookingCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    """Book tickets for an event. Any logged-in user may call this."""
    return booking_service.book_tickets(db, event_id, current_user, booking.tickets)


@router.post(
    "/events/{event_id}/add-seats",
    response_model=EventResponse,
    dependencies=[Depends(require_admin)],
)
def add_seats(event_id: str, body: SeatsAdd, db: Database = Depends(get_db)):
    """Add seats to an event. Admin only."""
    return event_service.add_seats(db, event_id, body.seats)