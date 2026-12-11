import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.core.config import settings


def generate_refresh_token() -> str:
    """Generate a cryptographically secure opaque refresh token."""
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:
    """Return the SHA-256 hash of a refresh token."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_token_family_id() -> str:
    """Generate a unique ID shared by tokens in one rotation family."""
    return str(uuid4())


def get_refresh_token_expiry() -> datetime:
    """Calculate the refresh-token expiration timestamp."""
    return datetime.now(timezone.utc) + timedelta(
        days=settings.refresh_token_expire_days
    )
