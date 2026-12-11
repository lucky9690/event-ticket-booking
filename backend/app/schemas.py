from pydantic import BaseModel


class UserCreate(BaseModel):
    """Data the client sends to register."""

    name: str
    email: str
    password: str


class UserResponse(BaseModel):
    """Data we send back. It deliberately has no password field."""

    id: str
    name: str
    email: str