from pymongo.database import Database

from app.database import insert_unique
from app.errors import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.schemas import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.security import create_access_token, hash_password, verify_password


def register_user(db: Database, data: UserCreate) -> UserResponse:
    """Create a new user account and return their public details."""
    if _find_user_by_email(db, data.email):
        raise EmailAlreadyRegisteredError()

    return to_user_response(_insert_user(db, data))


def login_user(db: Database, data: LoginRequest) -> TokenResponse:
    """Log a user in and return an access token."""
    user = _find_user_by_email(db, data.email)
    if user is None or not verify_password(data.password, user["password_hash"]):
        raise InvalidCredentialsError()
    return TokenResponse(access_token=create_access_token(str(user["_id"])))


def promote_to_admin(db: Database, email: str) -> bool:
    """Make the user with this email an admin. Returns False if there is no such user."""
    result = db.users.update_one({"email": email}, {"$set": {"role": "admin"}})
    return result.matched_count == 1



def to_user_response(user: dict) -> UserResponse:
    """Turn a stored user document into the public details we may send out."""
    return UserResponse(
        id=str(user["_id"]),
        name=user["name"],
        email=user["email"],
        role=user["role"],
    )


def _find_user_by_email(db: Database, email: str) -> dict | None:
    """Return the stored user with this email, or None if there is no such user."""
    return db.users.find_one({"email": email})


def _insert_user(db: Database, data: UserCreate) -> dict:
    """Save the user with a hashed password and return the saved document."""
    document = {
        "name": data.name,
        "email": data.email,
        "password_hash": hash_password(data.password),
        "role": "user",
    }
    # If another request saved the same email after our quick check, the
    # unique index refuses the insert and we raise a clean business error.
    insert_unique(db.users, document, EmailAlreadyRegisteredError)
    return document