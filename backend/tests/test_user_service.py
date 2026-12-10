from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.core.errors import AppException
from app.core.security import verify_password
from app.db.session import engine
from app.models.user import User
from app.schemas.user import UserRegister
from app.services.user_service import register_user


@pytest.fixture
def db_session():
    connection = engine.connect()
    transaction = connection.begin()

    TestingSessionLocal = sessionmaker(
        bind=connection,
        autoflush=False,
        autocommit=False,
        join_transaction_mode="create_savepoint",
    )

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        transaction.rollback()
        connection.close()


def test_register_user_success(db_session):
    email = f"user-{uuid4().hex}@Example.com"
    password = "SecurePassword123!"

    payload = UserRegister(
        email=email,
        password=password,
        full_name="Test User",
    )

    user = register_user(db_session, payload)

    assert user.id is not None
    assert user.email == email.lower()
    assert user.full_name == "Test User"
    assert user.is_active is True
    assert user.is_verified is False

    assert user.hashed_password != password
    assert verify_password(password, user.hashed_password)


def test_register_user_duplicate_email(db_session):
    email = f"duplicate-{uuid4().hex}@example.com"

    payload = UserRegister(
        email=email,
        password="SecurePassword123!",
        full_name="First User",
    )

    register_user(db_session, payload)

    with pytest.raises(AppException) as exc_info:
        register_user(db_session, payload)

    assert exc_info.value.status_code == 409
    assert exc_info.value.code == "user_email_conflict"


def test_registered_user_persisted(db_session):
    email = f"persist-{uuid4().hex}@example.com"

    payload = UserRegister(
        email=email,
        password="SecurePassword123!",
    )

    register_user(db_session, payload)

    user = db_session.scalar(
        select(User).where(User.email == email)
    )

    assert user is not None
    assert user.email == email
    assert user.full_name is None
