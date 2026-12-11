from datetime import datetime, timedelta, timezone

from app.core.refresh_tokens import (
    generate_refresh_token,
    generate_token_family_id,
    get_refresh_token_expiry,
    hash_refresh_token,
)


def test_generate_refresh_token():
    token = generate_refresh_token()

    assert isinstance(token, str)
    assert len(token) >= 64


def test_refresh_tokens_are_unique():
    first = generate_refresh_token()
    second = generate_refresh_token()

    assert first != second


def test_hash_refresh_token():
    token = generate_refresh_token()

    hashed = hash_refresh_token(token)

    assert len(hashed) == 64
    assert hashed != token
    assert hash_refresh_token(token) == hashed


def test_token_family_ids_are_unique():
    first = generate_token_family_id()
    second = generate_token_family_id()

    assert first != second
    assert len(first) == 36


def test_refresh_token_expiry():
    expiry = get_refresh_token_expiry()
    now = datetime.now(timezone.utc)

    assert expiry.tzinfo is not None
    assert expiry > now
    assert expiry <= now + timedelta(days=7, seconds=5)
