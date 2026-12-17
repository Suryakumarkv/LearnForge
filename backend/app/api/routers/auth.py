"""Authentication endpoints."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.auth import (
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Register a new LearnForge account with default profile preferences."""
    return AuthService(db).register(payload)


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Authenticate with email and password to receive a JWT access token."""
    return AuthService(db).login(payload)


@router.post("/guest", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def guest_access(db: Session = Depends(get_db)) -> TokenResponse:
    """Create an instant isolated guest workspace so anyone can access all domains immediately."""
    return AuthService(db).create_guest_session()


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)) -> UserResponse:
    """Return the currently authenticated user profile and preferences."""
    return AuthService.to_user_response(current_user)
