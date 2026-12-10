from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import AppException
from app.core.security import hash_password
from app.models.user import User
from app.schemas.user import UserRegister


def register_user(
    db: Session,
    payload: UserRegister,
) -> User:
    normalized_email = str(payload.email).strip().lower()

    existing_user = db.scalar(
        select(User).where(
            User.email == normalized_email
        )
    )

    if existing_user:
        raise AppException(
            status_code=409,
            code="user_email_conflict",
            message="An account with this email already exists",
        )

    user = User(
        email=normalized_email,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name,
    )

    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise AppException(
            status_code=409,
            code="user_email_conflict",
            message="An account with this email already exists",
        ) from None
    except Exception:
        db.rollback()
        raise

    return user
