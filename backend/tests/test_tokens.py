from datetime import timedelta

import pytest

from app.core.tokens import (
    create_access_token,
    decode_access_token,
)


def test_create_and_decode_access_token():
    token = create_access_token(subject="123")

    payload = decode_access_token(token)

    assert payload["sub"] == "123"
    assert payload["type"] == "access"
    assert "iat" in payload
    assert "exp" in payload


def test_access_token_expiration():
    token = create_access_token(
        subject="123",
        expires_delta=timedelta(seconds=-1),
    )

    with pytest.raises(ValueError, match="Invalid or expired"):
        decode_access_token(token)


def test_invalid_access_token():
    with pytest.raises(ValueError, match="Invalid or expired"):
        decode_access_token("invalid.token.value")


def test_tampered_access_token():
    token = create_access_token(subject="123")
    tampered_token = token[:-5] + "abcde"

    with pytest.raises(ValueError, match="Invalid or expired"):
        decode_access_token(tampered_token)


def test_wrong_token_type():
    import jwt
    from datetime import datetime, timezone

    from app.core.config import settings

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": "123",
            "iat": now,
            "exp": now + timedelta(minutes=5),
            "type": "refresh",
        },
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(ValueError, match="Invalid or expired"):
        decode_access_token(token)
