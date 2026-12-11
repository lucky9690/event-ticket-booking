from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.schemas import UserCreate, UserResponse
from app.services import user_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(user: UserCreate, db: Database = Depends(get_db)):
    """Create a new user account."""
    return user_service.register_user(db, user)