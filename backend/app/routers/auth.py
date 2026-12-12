from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.dependencies import get_current_user
from app.schemas import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.services import user_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(user: UserCreate, db: Database = Depends(get_db)):
    """Create a new user account."""
    return user_service.register_user(db, user)


@router.post("/login", response_model=TokenResponse)
def login(credentials: LoginRequest, db: Database = Depends(get_db)):
    """Log in with email and password and receive an access token."""
    return user_service.login_user(db, credentials)


@router.get("/me", response_model=UserResponse)
def me(current_user=Depends(get_current_user)):
    """Return the details of the logged-in user."""
    return current_user