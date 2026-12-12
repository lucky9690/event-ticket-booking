from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import ensure_indexes, get_db
from app.error_handlers import register_error_handlers
from app.routers import auth, bookings, events, health


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Run setup once when the server starts."""
    ensure_indexes(get_db())
    yield


def create_app() -> FastAPI:
    """Build the FastAPI application and register all routers."""
    application = FastAPI(title="Event Ticket Booking API", lifespan=lifespan)
    register_error_handlers(application)
    application.include_router(health.router)
    application.include_router(auth.router)
    application.include_router(events.router)
    application.include_router(bookings.router)
    return application


app = create_app()