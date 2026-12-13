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
    ticket_price: float = Field(ge=0)
    seats_available: int = Field(ge=0)


class EventResponse(EventCreate):
    """An event as we send it back: everything an admin sent, plus its unique id."""

    id: str
    
    
class BookingCreate(BaseModel):
    """Data a user sends to book tickets."""

    tickets: int = Field(ge=1)



class BookingResponse(BaseModel):
    """A booking as we send it back."""

    id: str
    event_id: str
    user_id: str
    tickets: int
    total_price: float
    status: str
    booked_at: datetime
    event_name: str | None = None
    event_starts_at: datetime | None = None    
    
    
class SeatsAdd(BaseModel):
    """Data an admin sends to add seats to an event."""

    seats: int = Field(ge=1)    