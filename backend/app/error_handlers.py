from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.errors import (
    AdminRequiredError,
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    DomainError,
    EmailAlreadyRegisteredError,
    EventAlreadyStartedError,
    EventCodeAlreadyExistsError,
    EventHasBookingsError,
    EventNotFoundError,
    InvalidCredentialsError,
    NotAuthenticatedError,
    NotEnoughSeatsError,
)

# Which HTTP status each business error should produce.
STATUS_BY_ERROR: dict[type[DomainError], int] = {
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    EventCodeAlreadyExistsError: status.HTTP_409_CONFLICT,
    NotEnoughSeatsError: status.HTTP_409_CONFLICT,
    EventAlreadyStartedError: status.HTTP_409_CONFLICT,
    BookingAlreadyCancelledError: status.HTTP_409_CONFLICT,
    EventHasBookingsError: status.HTTP_409_CONFLICT,
    EventNotFoundError: status.HTTP_404_NOT_FOUND,
    BookingNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    NotAuthenticatedError: status.HTTP_401_UNAUTHORIZED,
    AdminRequiredError: status.HTTP_403_FORBIDDEN,
}


def register_error_handlers(application: FastAPI) -> None:
    """Turn business errors raised anywhere in the app into clean JSON responses."""

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, error: DomainError):
        code = STATUS_BY_ERROR.get(type(error), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=code, content={"detail": error.message})