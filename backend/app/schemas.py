from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """Data the client sends to register."""

    name: str
    email: EmailStr
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    """Data we send back. It deliberately has no password field."""

    id: str
    name: str
    email: str
    role: str


class LoginRequest(BaseModel):
    """Data the client sends to log in."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """The access token we hand back after a successful login."""

    access_token: str
    token_type: str = "bearer"


class EventCreate(BaseModel):
    """Data an admin sends to create an event."""

    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float
    seats_available: int


class EventResponse(BaseModel):
    """An event as we send it back, including its unique id."""

    id: str
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float
    seats_available: int