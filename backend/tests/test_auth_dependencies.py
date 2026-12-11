from datetime import timedelta
from uuid import uuid4

import pytest
from fastapi.security import HTTPAuthorizationCredentials

from app.api.dependencies import get_current_user
from app.core.errors import AppException
from app.core.tokens import create_access_token
from app.models.user import User


def create_test_user(db_session, is_active=True):
    user = User(
        email=f"dependency-{uuid4().hex}@example.com",
        hashed_password="test-hash",
        full_name="Dependency Test",
        is_active=is_active,
    )

    db_session.add(user)
    db_session.flush()

    return user


def create_credentials(token):
    return HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )


def test_missing_credentials_rejected(db_session):
    with pytest.raises(AppException) as exc:
        get_current_user(
            credentials=None,
            db=db_session,
        )

    assert exc.value.status_code == 401
    assert exc.value.code == "invalid_access_token"


def test_invalid_token_rejected(db_session):
    credentials = create_credentials("invalid.jwt.token")

    with pytest.raises(AppException) as exc:
        get_current_user(
            credentials=credentials,
            db=db_session,
        )

    assert exc.value.status_code == 401
    assert exc.value.code == "invalid_access_token"


def test_expired_token_rejected(db_session):
    user = create_test_user(db_session)

    token = create_access_token(
        subject=str(user.id),
        expires_delta=timedelta(seconds=-1),
    )

    credentials = create_credentials(token)

    with pytest.raises(AppException) as exc:
        get_current_user(
            credentials=credentials,
            db=db_session,
        )

    assert exc.value.status_code == 401
    assert exc.value.code == "invalid_access_token"


def test_valid_active_user_returned(db_session):
    user = create_test_user(db_session)

    token = create_access_token(
        subject=str(user.id),
    )

    credentials = create_credentials(token)

    current_user = get_current_user(
        credentials=credentials,
        db=db_session,
    )

    assert current_user.id == user.id
    assert current_user.email == user.email
    assert current_user.is_active is True


def test_inactive_user_rejected(db_session):
    user = create_test_user(
        db_session,
        is_active=False,
    )

    token = create_access_token(
        subject=str(user.id),
    )

    credentials = create_credentials(token)

    with pytest.raises(AppException) as exc:
        get_current_user(
            credentials=credentials,
            db=db_session,
        )

    assert exc.value.status_code == 403
    assert exc.value.code == "inactive_user"
