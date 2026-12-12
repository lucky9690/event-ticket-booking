from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.errors import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.schemas import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.security import create_access_token, hash_password, verify_password


def register_user(db: Database, data: UserCreate) -> UserResponse:
    """Create a new user account and return their public details."""
    if _email_exists(db, data.email):
        raise EmailAlreadyRegisteredError()

    user_id = _insert_user(db, data)
    return UserResponse(id=user_id, name=data.name, email=data.email)


def login_user(db: Database, data: LoginRequest) -> TokenResponse:
    """Log a user in and return an access token."""
    user = db.users.find_one({"email": data.email})
    if not verify_password(data.password, user["password_hash"]):
        raise InvalidCredentialsError()
    return TokenResponse(access_token=create_access_token(str(user["_id"])))


def _email_exists(db: Database, email: str) -> bool:
    """Quick friendly check. The unique index is the final guard."""
    return db.users.find_one({"email": email}) is not None


def _insert_user(db: Database, data: UserCreate) -> str:
    """Save the user with a hashed password and return the new id."""
    try:
        result = db.users.insert_one(
            {
                "name": data.name,
                "email": data.email,
                "password_hash": hash_password(data.password),
            }
        )
    except DuplicateKeyError as error:
        # Another request saved the same email after our quick check.
        raise EmailAlreadyRegisteredError() from error
    return str(result.inserted_id)