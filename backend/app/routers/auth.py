import bcrypt
from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.schemas import UserCreate, UserResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(user: UserCreate, db: Database = Depends(get_db)):
    """Create a new user account."""
    password_hash = bcrypt.hashpw(user.password.encode(), bcrypt.gensalt()).decode()
    result = db.users.insert_one(
        {"name": user.name, "email": user.email, "password_hash": password_hash}
    )
    return UserResponse(id=str(result.inserted_id), name=user.name, email=user.email)