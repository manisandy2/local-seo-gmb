import pytest

from app.core.errors import AppException
from app.models.user import User
from app.schemas.user import UserLogin
from app.services.auth_service import authenticate_user
from app.services.user_service import register_user


def test_authenticate_user_success(db_session):
    from app.schemas.user import UserRegister

    payload = UserRegister(
        email="login@example.com",
        password="SecurePassword123!",
        full_name="Login User",
    )

    register_user(db_session, payload)

    login_payload = UserLogin(
        email="login@example.com",
        password="SecurePassword123!",
    )

    user = authenticate_user(db_session, login_payload)

    assert isinstance(user, User)
    assert user.email == "login@example.com"


def test_authenticate_user_wrong_password(db_session):
    from app.schemas.user import UserRegister

    register_user(
        db_session,
        UserRegister(
            email="wrong@example.com",
            password="SecurePassword123!",
        ),
    )

    with pytest.raises(AppException) as exc:
        authenticate_user(
            db_session,
            UserLogin(
                email="wrong@example.com",
                password="WrongPassword123!",
            ),
        )

    assert exc.value.status_code == 401
    assert exc.value.code == "invalid_credentials"


def test_authenticate_user_unknown_email(db_session):
    with pytest.raises(AppException) as exc:
        authenticate_user(
            db_session,
            UserLogin(
                email="unknown@example.com",
                password="SecurePassword123!",
            ),
        )

    assert exc.value.status_code == 401
    assert exc.value.code == "invalid_credentials"


def test_authenticate_inactive_user(db_session):
    from app.schemas.user import UserRegister

    user = register_user(
        db_session,
        UserRegister(
            email="inactive@example.com",
            password="SecurePassword123!",
        ),
    )

    user.is_active = False
    db_session.commit()

    with pytest.raises(AppException) as exc:
        authenticate_user(
            db_session,
            UserLogin(
                email="inactive@example.com",
                password="SecurePassword123!",
            ),
        )

    assert exc.value.status_code == 401
    assert exc.value.code == "invalid_credentials"