from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.errors import AppException
from app.core.refresh_tokens import (
    generate_refresh_token,
    generate_token_family_id,
    get_refresh_token_expiry,
    hash_refresh_token,
)
from app.models.refresh_token import RefreshToken
from app.models.user import User


def _invalid_refresh_token() -> AppException:
    return AppException(
        status_code=401,
        code="invalid_refresh_token",
        message="Invalid or expired refresh token",
    )


def issue_refresh_token(
    db: Session,
    user_id: int,
    family_id: str | None = None,
) -> str:
    """Create a refresh token and store only its hash."""

    raw_token = generate_refresh_token()

    refresh_token = RefreshToken(
        user_id=user_id,
        token_hash=hash_refresh_token(raw_token),
        family_id=family_id or generate_token_family_id(),
        expires_at=get_refresh_token_expiry(),
    )

    db.add(refresh_token)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return raw_token


def rotate_refresh_token(
    db: Session,
    raw_token: str,
) -> tuple[str, User]:
    """Validate a refresh token and atomically replace it."""

    token_hash = hash_refresh_token(raw_token)

    stored_token = db.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .with_for_update()
    )

    if stored_token is None:
        raise _invalid_refresh_token()

    if stored_token.revoked_at is not None:
        # Reuse detected: revoke every token in this family.
        db.execute(
            update(RefreshToken)
            .where(RefreshToken.family_id == stored_token.family_id)
            .values(revoked_at=datetime.now(timezone.utc))
        )
        db.commit()
        raise _invalid_refresh_token()

    now = datetime.now(timezone.utc)

    expires_at = stored_token.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= now:
        stored_token.revoked_at = now
        db.commit()
        raise _invalid_refresh_token()

    user = db.get(User, stored_token.user_id)

    if user is None or not user.is_active:
        db.execute(
            update(RefreshToken)
            .where(RefreshToken.family_id == stored_token.family_id)
            .values(revoked_at=now)
        )
        db.commit()
        raise _invalid_refresh_token()

    new_raw_token = generate_refresh_token()

    stored_token.revoked_at = now

    replacement = RefreshToken(
        user_id=stored_token.user_id,
        token_hash=hash_refresh_token(new_raw_token),
        family_id=stored_token.family_id,
        expires_at=get_refresh_token_expiry(),
    )

    db.add(replacement)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return new_raw_token, user


def revoke_refresh_token(
    db: Session,
    raw_token: str,
) -> bool:
    """Revoke a refresh token. Safe to call repeatedly."""

    token_hash = hash_refresh_token(raw_token)

    stored_token = db.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .with_for_update()
    )

    if stored_token is None or stored_token.revoked_at is not None:
        return False

    stored_token.revoked_at = datetime.now(timezone.utc)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return True
