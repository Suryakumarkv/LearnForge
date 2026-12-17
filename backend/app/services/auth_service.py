"""Authentication business logic."""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenResponse, UserLoginRequest, UserRegisterRequest, UserResponse
from app.seeds.seed_runner import seed_user_workspace


class AuthService:
    """Handles user registration, login, and token issuance."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = UserRepository(db)

    def register(self, payload: UserRegisterRequest) -> TokenResponse:
        existing = self.repo.get_by_email(payload.email)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists.",
            )
        user = self.repo.create_user(
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=hash_password(payload.password),
        )
        seed_user_workspace(self.db, user.id)
        token = create_access_token(subject=str(user.id))
        return TokenResponse(
            access_token=token,
            user=UserResponse.model_validate(user),
        )

    def login(self, payload: UserLoginRequest) -> TokenResponse:
        user = self.repo.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is inactive.",
            )
        token = create_access_token(subject=str(user.id))
        return TokenResponse(
            access_token=token,
            user=UserResponse.model_validate(user),
        )

    def create_guest_session(self) -> TokenResponse:
        """Create an isolated guest workspace pre-seeded with all 12 engineering domains."""
        guest_id = uuid.uuid4().hex[:10]
        user = self.repo.create_user(
            email=f"guest-{guest_id}@learnforge.dev",
            full_name="Guest Learner",
            hashed_password=hash_password(uuid.uuid4().hex),
            onboarding_completed=True,
        )
        seed_user_workspace(self.db, user.id)
        token = create_access_token(subject=str(user.id))
        return TokenResponse(
            access_token=token,
            user=UserResponse.model_validate(user),
        )

    @staticmethod
    def to_user_response(user: User) -> UserResponse:
        return UserResponse.model_validate(user)
