
from uuid import uuid4

from app.core.config import settings
from app.core.tokens import decode_access_token


def register_and_login(client):
    email = f"refresh-{uuid4().hex}@example.com"
    password = "SecurePassword123!"

    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
            "full_name": "Refresh Test",
        },
    )

    assert registration.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert login.status_code == 200

    return registration.json(), login


def test_refresh_without_cookie_returns_401(client):
    response = client.post("/api/v1/auth/refresh")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_refresh_token"


def test_refresh_success_rotates_token(client):
    registration, login = register_and_login(client)

    old_refresh_token = login.cookies.get(
        settings.refresh_cookie_name
    )

    assert old_refresh_token

    response = client.post("/api/v1/auth/refresh")

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["expires_in"] == 1800
    assert data["user"]["email"] == registration["email"]

    assert "refresh_token" not in data

    new_refresh_token = response.cookies.get(
        settings.refresh_cookie_name
    )

    assert new_refresh_token
    assert new_refresh_token != old_refresh_token

    cookie_header = response.headers.get("set-cookie", "").lower()

    assert "httponly" in cookie_header
    assert "samesite=lax" in cookie_header
    assert "path=/api/v1/auth" in cookie_header

    token_payload = decode_access_token(data["access_token"])

    assert token_payload["sub"] == str(registration["id"])
    assert token_payload["type"] == "access"


def test_reusing_old_refresh_token_revokes_family(client):
    _, login = register_and_login(client)

    old_refresh_token = login.cookies.get(
        settings.refresh_cookie_name
    )

    assert old_refresh_token

    first_refresh = client.post(
        "/api/v1/auth/refresh",
        cookies={
            settings.refresh_cookie_name: old_refresh_token,
        },
    )

    assert first_refresh.status_code == 200

    new_refresh_token = first_refresh.cookies.get(
        settings.refresh_cookie_name
    )

    assert new_refresh_token
    assert new_refresh_token != old_refresh_token

    # Reuse the old token. This should revoke the entire token family.
    replay_response = client.post(
        "/api/v1/auth/refresh",
        cookies={
            settings.refresh_cookie_name: old_refresh_token,
        },
    )

    assert replay_response.status_code == 401
    assert (
        replay_response.json()["error"]["code"]
        == "invalid_refresh_token"
    )

    # The replacement token should also be invalid after family revocation.
    family_response = client.post(
        "/api/v1/auth/refresh",
        cookies={
            settings.refresh_cookie_name: new_refresh_token,
        },
    )

    assert family_response.status_code == 401
    assert (
        family_response.json()["error"]["code"]
        == "invalid_refresh_token"
    )
