from fastapi import FastAPI

from app.routers import auth, health


def create_app() -> FastAPI:
    """Build the FastAPI application and register all routers."""
    application = FastAPI(title="Event Ticket Booking API")
    application.include_router(health.router)
    application.include_router(auth.router)
    return application


app = create_app()