from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from sqlalchemy import select

from app.core.errors import AppException
from app.core.refresh_tokens import hash_refresh_token
from app.models.refresh_token import RefreshToken
from app.schemas.user import UserRegister
from app.services.refresh_token_service import (
    issue_refresh_token,
    revoke_refresh_token,
    rotate_refresh_token,
)
from app.services.user_service import register_user


def create_test_user(db_session, active=True):
    user = register_user(
        db_session,
        UserRegister(
            email=f"refresh-{uuid4().hex}@example.com",
            password="SecurePassword123!",
            full_name="Refresh Test User",
        ),
    )

    user.is_active = active
    db_session.commit()

    return user


def test_issue_refresh_token_stores_only_hash(db_session):
    user = create_test_user(db_session)

    raw_token = issue_refresh_token(db_session, user.id)

    stored = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == hash_refresh_token(raw_token)
        )
    )

    assert stored is not None
    assert stored.user_id == user.id
    assert stored.token_hash != raw_token
    assert len(stored.token_hash) == 64
    assert stored.revoked_at is None
    assert stored.expires_at > datetime.now(timezone.utc)


def test_rotate_refresh_token_success(db_session):
    user = create_test_user(db_session)

    old_token = issue_refresh_token(db_session, user.id)

    old_record = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == hash_refresh_token(old_token)
        )
    )
    family_id = old_record.family_id

    new_token, returned_user = rotate_refresh_token(
        db_session,
        old_token,
    )

    assert new_token != old_token
    assert returned_user.id == user.id

    old_record = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == hash_refresh_token(old_token)
        )
    )

    new_record = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == hash_refresh_token(new_token)
        )
    )

    assert old_record.revoked_at is not None
    assert new_record is not None
    assert new_record.revoked_at is None
    assert new_record.family_id == family_id


def test_reuse_revokes_entire_token_family(db_session):
    user = create_test_user(db_session)

    original_token = issue_refresh_token(db_session, user.id)

    replacement_token, _ = rotate_refresh_token(
        db_session,
        original_token,
    )

    with pytest.raises(AppException) as exc:
        rotate_refresh_token(db_session, original_token)

    assert exc.value.status_code == 401
    assert exc.value.code == "invalid_refresh_token"

    family_records = db_session.scalars(
        select(RefreshToken).where(
            RefreshToken.family_id
            == db_session.scalar(
                select(RefreshToken.family_id).where(
                    RefreshToken.token_hash
                    == hash_refresh_token(original_token)
                )
            )
        )
    ).all()

    assert len(family_records) == 2
    assert all(record.revoked_at is not None for record in family_records)


def test_expired_refresh_token_rejected(db_session):
    user = create_test_user(db_session)

    raw_token = issue_refresh_token(db_session, user.id)

    stored = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == hash_refresh_token(raw_token)
        )
    )

    stored.expires_at = datetime.now(timezone.utc) - timedelta(days=1)
    db_session.commit()

    with pytest.raises(AppException) as exc:
        rotate_refresh_token(db_session, raw_token)

    assert exc.value.status_code == 401
    assert stored.revoked_at is not None


def test_inactive_user_refresh_token_rejected(db_session):
    user = create_test_user(db_session, active=False)

    raw_token = issue_refresh_token(db_session, user.id)

    with pytest.raises(AppException) as exc:
        rotate_refresh_token(db_session, raw_token)

    assert exc.value.status_code == 401

    stored = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == hash_refresh_token(raw_token)
        )
    )

    assert stored.revoked_at is not None


def test_revoke_refresh_token_success(db_session):
    user = create_test_user(db_session)

    raw_token = issue_refresh_token(db_session, user.id)

    result = revoke_refresh_token(db_session, raw_token)

    assert result is True

    stored = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == hash_refresh_token(raw_token)
        )
    )

    assert stored.revoked_at is not None


def test_revoke_refresh_token_repeatedly(db_session):
    user = create_test_user(db_session)

    raw_token = issue_refresh_token(db_session, user.id)

    assert revoke_refresh_token(db_session, raw_token) is True
    assert revoke_refresh_token(db_session, raw_token) is False


def test_invalid_refresh_token_rejected(db_session):
    with pytest.raises(AppException) as exc:
        rotate_refresh_token(db_session, "invalid-refresh-token")

    assert exc.value.status_code == 401
    assert exc.value.code == "invalid_refresh_token"
