from bson import ObjectId
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pymongo.database import Database

from app.database import get_db
from app.errors import AdminRequiredError, NotAuthenticatedError
from app.schemas import UserResponse
from app.security import decode_access_token
from app.services.user_service import to_user_response

# auto_error=False lets us raise our own error with our own message.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Database = Depends(get_db),
) -> UserResponse:
    """Return the logged-in user, based on the token in the Authorization header."""
    if credentials is None:
        raise NotAuthenticatedError()

    user_id = decode_access_token(credentials.credentials)
    user = db.users.find_one({"_id": ObjectId(user_id)})
    if user is None:
        raise NotAuthenticatedError()
    return to_user_response(user)


def require_admin(
    current_user: UserResponse = Depends(get_current_user),
) -> UserResponse:
    """Allow only admins. Everyone else gets a 403."""
    if current_user.role != "admin":
        raise AdminRequiredError()
    return current_user