from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.errors import NotAuthenticatedError

# auto_error=False lets us raise our own error with our own message.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
):
    """Return the logged-in user. Reading tokens is not built yet, so deny everyone."""
    raise NotAuthenticatedError()