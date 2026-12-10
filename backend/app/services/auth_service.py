from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AppException
from app.core.security import verify_password
from app.models.user import User
from app.schemas.user import UserLogin


def authenticate_user(
    db: Session,
    payload: UserLogin,
) -> User:
    normalized_email = str(payload.email).strip().lower()

    user = db.scalar(
        select(User).where(
            User.email == normalized_email
        )
    )

    invalid_credentials = AppException(
        status_code=401,
        code="invalid_credentials",
        message="Invalid email or password",
    )

    if user is None:
        raise invalid_credentials

    if not verify_password(
        payload.password,
        user.hashed_password,
    ):
        raise invalid_credentials

    if not user.is_active:
        raise invalid_credentials

    return user
