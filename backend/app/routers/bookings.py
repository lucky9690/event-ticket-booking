from fastapi import APIRouter, Depends
from pymongo.database import Database

from app.database import get_db
from app.dependencies import get_current_user
from app.schemas import BookingResponse, UserResponse
from app.services import booking_service

router = APIRouter(prefix="/api/bookings", tags=["bookings"])


@router.get("/me", response_model=list[BookingResponse])
def my_bookings(
    current_user: UserResponse = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    """List the bookings of the logged-in user."""
    return booking_service.list_user_bookings(db, current_user)




@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: str,
    current_user: UserResponse = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    """Cancel one of the logged-in user's bookings."""
    return booking_service.cancel_booking(db, booking_id, current_user)