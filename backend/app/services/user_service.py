from pymongo.database import Database

from app.errors import EmailAlreadyRegisteredError
from app.schemas import UserCreate, UserResponse
from app.security import hash_password


def register_user(db: Database, data: UserCreate) -> UserResponse:
    """Save a new user with a hashed password and return their public details."""
    if db.users.find_one({"email": data.email}):
        raise EmailAlreadyRegisteredError()

    result = db.users.insert_one(
        {
            "name": data.name,
            "email": data.email,
            "password_hash": hash_password(data.password),
        }
    )
    return UserResponse(id=str(result.inserted_id), name=data.name, email=data.email)