"""JWT access/refresh token handling, bcrypt password hashing, and Fernet secret encryption."""

import base64
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import bcrypt
import jwt
from cryptography.fernet import Fernet, InvalidToken

from app.core.config import get_settings

ENCRYPTED_PREFIX = "enc:v1:"


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except ValueError:
        return False


def _get_fernet() -> Fernet:
    settings = get_settings()
    explicit = settings.github_token_encryption_key.strip()
    if explicit:
        try:
            return Fernet(explicit.encode("utf-8"))
        except Exception:
            digest = hashlib.sha256(explicit.encode("utf-8")).digest()
            return Fernet(base64.urlsafe_b64encode(digest))
    digest = hashlib.sha256(settings.secret_key.encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_secret(plaintext: str) -> str:
    """Encrypt an integration token for safe at-rest DB storage."""
    if not plaintext:
        return ""
    if plaintext.startswith(ENCRYPTED_PREFIX):
        return plaintext
    token = _get_fernet().encrypt(plaintext.encode("utf-8")).decode("utf-8")
    return f"{ENCRYPTED_PREFIX}{token}"


def decrypt_secret(stored_value: str) -> str:
    """Decrypt a stored secret; supports legacy unprefixed rows seamlessly."""
    if not stored_value:
        return ""
    if not stored_value.startswith(ENCRYPTED_PREFIX):
        return stored_value
    ciphertext = stored_value[len(ENCRYPTED_PREFIX) :]
    try:
        return _get_fernet().decrypt(ciphertext.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        return ""


def create_access_token(
    subject: str,
    expires_delta: Optional[timedelta] = None,
    extra_claims: Optional[Dict[str, Any]] = None,
) -> str:
    """Create a signed JWT access token."""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.access_token_expire_minutes)
    )
    payload: Dict[str, Any] = {
        "sub": subject,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def create_refresh_token(subject: str) -> str:
    """Create a signed JWT refresh token."""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.refresh_token_expire_minutes)
    payload: Dict[str, Any] = {
        "sub": subject,
        "type": "refresh",
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(
    token: str, expected_type: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """Decode and validate a JWT token; return None if invalid, expired, or wrong type."""
    settings = get_settings()
    try:
        payload = dict(
            jwt.decode(
                token,
                settings.secret_key,
                algorithms=[settings.algorithm],
            )
        )
        if expected_type is not None:
            token_type = payload.get("type", "access")
            if token_type != expected_type:
                return None
        return payload
    except jwt.PyJWTError:
        return None
